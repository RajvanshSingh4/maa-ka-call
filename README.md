# Maa ka call 📞

**Track:** Resolution: Stop Procrastinating
**Team:** Rajvansh Singh

## What it does
You tell the app the task you keep putting off. Maa sends you a voice note in your language: a loving roast and one tiny first step you can do in the next five minutes. Press "Baad mein karunga" and the family escalates: Maa calls again with more guilt, then Papa, then the dreaded Sharma ji ka beta comparison. Press "Ho gaya, Maa!" once you've started.

It works in Hinglish, Indian English, Bengali, Tamil, Telugu, Kannada, Malayalam, Marathi, Gujarati and Punjabi.

## Demo
- Video (about 2 minutes): https://drive.google.com/file/d/1pNMLdTgRIuhmBohqJmbeKI0uOLmso1zL/view
- Post on X: https://x.com/RajvanshSingh29/status/2137981786340892808
- Live link: not deployed yet; run it locally with the steps below

## Sarvam products used
| Product | What it does here |
|---|---|
| Sarvam chat model (`sarvam-105b-conversations`) | Writes each family member's voice note and the 5-minute first step |
| Sarvam text-to-speech (Bulbul) | Speaks each note in the chosen language, with a different voice and pace for each family member |

## How it works
Task + language → Sarvam chat model writes the note for the current family member → Sarvam text-to-speech speaks it → the browser plays it. Each "baad mein" moves one step up the family ladder.

## How to run it
1. `git clone https://github.com/RajvanshSingh4/maa-ka-call && cd maa-ka-call`
2. `pip install -r requirements.txt`
3. `cp .env.example .env` and put your Sarvam API key in `.env`
4. `python app.py`, then open http://localhost:5000

## Notes
- No API keys are in this repo. The key is read from `.env`, which is in `.gitignore`.
- Voices can be changed in `.env` (`VOICE_MAA`, `VOICE_PAPA`, `VOICE_SHARMA`).
