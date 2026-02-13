# iDoctor Pro - Central Log Server

Centralized diagnostic server for iDoctor Pro. Receives boot logs from remote instances, scans them for hardware failures, and stores the results.

## 🚀 Quick Start (Local)
1. Install dependencies: `pip install -r requirements.txt`
2. Run server: `python server.py`

## ☁️ Deployment (Render.com)
1. Push this repository to GitHub.
2. Link to Render as a **Web Service**.
3. Build Command: `pip install -r requirements.txt`
4. Start Command: `gunicorn server:app`

## 🔒 Security
- Use the `X-API-KEY` header for all requests.
- Default key: `idoctor_secure_sync_2026`
