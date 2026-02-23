# Webhook repo

Simple Flask app that stores GitHub webhook events into MongoDB.

Quick start

1. Activate virtualenv (Windows PowerShell):

```powershell
& .\.venv\Scripts\Activate.ps1
```

2. Run the app:

```powershell
python app.py
```

3. In another shell run the test script to POST sample events:

```powershell
python send_test_webhook.py
```

Notes

- The app reads `MONGO_URI` environment variable; defaults to `mongodb://localhost:27017/`.
- `send_test_webhook.py` uses only the Python standard library.
