# SmartVoiceAttendance

This repo contains a Flask-based speaker verification backend and a simple web front-end for voice-based attendance.

## What is included
- `voice_verifier.py` — Flask API (enroll, verify, mark_attendance, attendance)
- `Dockerfile` — Docker image for deployment
- `requirements.txt` — Python dependencies
- `render.yaml` — Render.com service config example
- `index.html` — Front-end (registration + roll-call + dashboard)
- `manifest.json` & `service-worker.js` — PWA files

## Quick run (local testing)
1. Create a virtualenv and install dependencies:

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

2. Run the server:

```bash
python voice_verifier.py
```

3. Serve the front-end (in another terminal):

```bash
python -m http.server 8000
```

4. Open `http://localhost:8000/index.html` in Chrome and allow microphone.

## Deploy
Follow the `README` section in the canvas or use Render.com to deploy using `Dockerfile`.
Note: The first run may download model weights and require more memory; consider a paid plan if the free plan runs out of memory.
