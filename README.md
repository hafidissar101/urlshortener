# Snip: URL shortener (DevOps project)

## Run locally (Linux)
    python3 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt
    pytest
    python app.py

Open http://localhost:5000. Health check: /health. Metrics: /metrics.

On Ubuntu, if the venv step fails: `sudo apt install python3-venv`.
