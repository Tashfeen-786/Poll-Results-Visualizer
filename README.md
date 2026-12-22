
## ☁️ Render deployment (Free)

The dashboard can be hosted as a Python Streamlit web service on Render:

- Runtime: Python
- Python version: `3.12.8` (pinned in `.python-version`)
- Root directory: repository root
- Build command: `pip install -r requirements.txt`
- Start command: `streamlit run app/main.py --server.address 0.0.0.0 --server.port $PORT --server.headless true`
- Plan: Free
- Region: Singapore
- Health check: `/_stcore/health`

The bundled synthetic survey data is included in the repository, so the default dashboard can load without running the data-generation pipeline first. The optional Local Simulated Poll writes submissions to a local CSV file. On Render Free, the filesystem is ephemeral; those simulated submissions can be lost when the service restarts or redeploys. This feature remains a classroom/demo simulation, not a persistent public voting system. Uploaded datasets are held in the active Streamlit session.

Render Free services may spin down after inactivity and take time to start again when visited.
