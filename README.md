# Snip: URL shortener with a full CI/CD and monitoring pipeline

A small URL shortener (Flask + PostgreSQL) used as the vehicle for a complete DevOps workflow: every `git push` is tested, built into a Docker image and deployed to an AWS EC2 server by Jenkins, where Prometheus and Grafana monitor it.

## Architecture

```mermaid
flowchart LR
    Dev[Developer] -->|git push| GH[GitHub]
    GH -->|polled every 2 min| J[Jenkins in Docker]
    J -->|1. pytest 2. docker build 3. SSH deploy| EC2
    User[Visitor] -->|port 5000| Web
    subgraph EC2["AWS EC2 (Ubuntu, Docker Compose)"]
        Web[Flask app + Gunicorn]
        DB[(PostgreSQL)]
        Prom[Prometheus]
        Graf[Grafana]
    end
    Web --> DB
    Prom -->|scrapes /metrics| Web
    Graf -->|queries| Prom
```

## Tools and what each one does

| Tool | Role in this project |
|---|---|
| Linux (Ubuntu) | Development machine (WSL) and the EC2 server |
| Git and GitHub | Source control; the single source of truth for code and config |
| Docker and Compose | Packages the app; runs app, database, Prometheus and Grafana together |
| Jenkins | Pipeline: test, build image, deploy over SSH on each push |
| AWS EC2 | Hosts the running system |
| Prometheus | Collects metrics from the app's `/metrics` endpoint |
| Grafana | Dashboard (requests, errors, latency, uptime) provisioned from files |

## The pipeline

1. `pytest` runs the tests.
2. `docker build` builds the image (a failing build stops the pipeline).
3. Jenkins connects to the server over SSH, pulls the latest code and runs `docker compose up -d --build --remove-orphans`.
4. The page footer shows the build number, so each release is visible.

## Monitoring

The dashboard and its Prometheus data source are created from files in `grafana/`, so a fresh server gets the same dashboard automatically. Panels: requests per second, errors per second, slowest 5% of requests, and whether the app is up. Health checks and `/metrics` are excluded from the request counts so the graph shows real traffic.

## Security notes

- Server ports (SSH, app, Grafana) are limited to my own IP in the AWS security group.
- Secrets are not in Git: the Grafana password lives in a `.env` file on the server, and the SSH key is stored as a Jenkins credential.
- Link creation is rate limited to 10 per minute per visitor, and links longer than 2048 characters are rejected.

## Run it locally

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pytest
python app.py          # http://localhost:5000
```

Or with the full stack: `docker compose up --build` (app on 5000, Grafana on 3000).

## Problems I solved (and what I learned)

- **Out of disk space during a deploy.** The 8 GB EC2 volume filled up while pulling the Grafana image. I enlarged the EBS volume and grew the file system (`growpart`, `resize2fs`).
- **Port already allocated.** An old container from an earlier Compose file held port 5000. I removed it and added `--remove-orphans` to the deploy step.
- **Wrong metrics.** Health checks inflated the request graph. I excluded `/health` and `/metrics` in the metrics library.
- **App crashed after a library upgrade.** SQLAlchemy 2.1 expected a different PostgreSQL driver; naming the driver in the database URL fixed it.
- **Layout broke on one very long link.** I fixed the table CSS and added input length validation.
- **Changing server IP.** The EC2 public IP changes on every stop/start, which taught me to keep addresses out of code.

## Kubernetes experiment

I also ran the app on a local Kubernetes cluster (kind): 3 replicas, health probes, self-healing after deleting a pod, rolling updates, and Prometheus scraping all three pods. I then removed it to keep the live deployment simple. It was a local learning exercise, not a production deployment.

## Screenshots

| Live app | Grafana dashboard |
|---|---|
| ![App](docs/screenshots/app.png) | ![Dashboard](docs/screenshots/grafana.png) |

| Jenkins pipeline |
|---|
| ![Pipeline](docs/screenshots/jenkins.png) |

## Limitations and next steps

- Single server and no HTTPS or custom domain yet.
- Jenkins runs on my laptop and polls GitHub (a webhook needs a public Jenkins).
- Database backups are not automated.
- Next: Terraform for the AWS resources, Grafana alerts, HTTPS with a domain.
