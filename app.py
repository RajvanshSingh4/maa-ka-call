"""Maa ka call: a desi family voice note that gets you to start the task you keep putting off.

Uses Sarvam's chat model (sarvam-105b-conversations) to write the nudge
and Sarvam's text-to-speech (Bulbul) to speak it.
"""
import os

import requests
from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request

load_dotenv()
API_KEY = os.environ.get("SARVAM_API_KEY", "")
CHAT_URL = "https://api.sarvam.ai/v1/chat/completions"
TTS_URL = "https://api.sarvam.ai/text-to-speech"
CHAT_MODEL = os.environ.get("SARVAM_CHAT_MODEL", "sarvam-105b-conversations")
TTS_MODEL = os.environ.get("SARVAM_TTS_MODEL", "bulbul:v3")

# Each time you say "baad mein karunga", the next family member steps in.
LEVELS = [
    {
        "who": "Maa",
        "speaker": os.environ.get("VOICE_MAA", "ritu"),
        "pace": 1.0,
        "style": "a loving Indian mom. Warm and caring, a little worried, "
                 "reminds them she made their favourite food, then gently gives the first step.",
    },
    {
        "who": "Maa (second call)",
        "speaker": os.environ.get("VOICE_MAA", "ritu"),
        "pace": 1.1,
        "style": "the same Indian mom, now on her second reminder. Dramatic guilt trip, "
                 "says she has been waiting since morning, then firmly gives the first step.",
    },
    {
        "who": "Papa",
        "speaker": os.environ.get("VOICE_PAPA", "ratan"),
        "pace": 0.95,
        "style": "a strict but kind Indian dad. Few words, very serious, mentions how he "
                 "did things on time in his days, then gives the first step as an order.",
    },
    {
        "who": "Sharma ji ka beta",
        "speaker": os.environ.get("VOICE_SHARMA", "rahul"),
        "pace": 1.15,
        "style": "the parents comparing them to Sharma ji's son, who already finished "
                 "this task, got a promotion and called his parents twice today. "
                 "Over the top and funny, then gives the first step.",
    },
]

LANGS = {
    "hi-IN": "Hinglish (Hindi written in Devanagari, with common English words mixed in)",
    "en-IN": "Indian English",
    "bn-IN": "Bengali", "ta-IN": "Tamil", "te-IN": "Telugu", "kn-IN": "Kannada",
    "ml-IN": "Malayalam", "mr-IN": "Marathi", "gu-IN": "Gujarati", "pa-IN": "Punjabi",
}

app = Flask(__name__)


def write_nudge(task: str, level: dict, lang: str) -> str:
    system = (
        f"You are {level['style']} "
        f"Write a voice note in {LANGS[lang]} for your child who keeps putting off this task. "
        "Rules: under 60 words. Funny and loving, never insulting about looks, weight or anything personal. "
        "End with ONE tiny first step they can do in the next 5 minutes. "
        "Plain spoken words only: no emojis, no lists, no stage directions."
    )
    r = requests.post(
        CHAT_URL,
        headers={"api-subscription-key": API_KEY},
        json={
            "model": CHAT_MODEL,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": f"The task I keep avoiding: {task}"},
            ],
            "temperature": 0.8,
            "max_tokens": 300,
        },
        timeout=60,
    )
    r.raise_for_status()
    text = r.json()["choices"][0]["message"]["content"] or ""
    # Drop any reasoning block a model might add.
    if "</think>" in text:
        text = text.split("</think>")[-1]
    return text.strip()


def speak(text: str, level: dict, lang: str) -> str:
    r = requests.post(
        TTS_URL,
        headers={"api-subscription-key": API_KEY},
        json={
            "text": text[:2500],
            "language_code": lang,
            "model": TTS_MODEL,
            "speaker": level["speaker"],
            "pace": level["pace"],
        },
        timeout=60,
    )
    r.raise_for_status()
    return r.json()["audios"][0]  # base64 WAV


@app.route("/")
def index():
    return render_template("index.html", langs=LANGS)


@app.post("/nudge")
def nudge():
    data = request.get_json(force=True)
    task = (data.get("task") or "").strip()[:300]
    lang = data.get("lang") if data.get("lang") in LANGS else "hi-IN"
    idx = max(0, min(int(data.get("level", 0)), len(LEVELS) - 1))
    if not task:
        return jsonify(error="Tell Maa what you are avoiding first."), 400
    if not API_KEY:
        return jsonify(error="SARVAM_API_KEY is missing. Add it to .env."), 500
    level = LEVELS[idx]
    try:
        text = write_nudge(task, level, lang)
        audio = speak(text, level, lang)
    except requests.HTTPError as e:
        return jsonify(error=f"Sarvam API error: {e.response.status_code} {e.response.text[:300]}"), 502
    return jsonify(who=level["who"], text=text, audio=audio,
                   level=idx, last=idx == len(LEVELS) - 1)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=True)
