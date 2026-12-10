# CSC336 Assignment 3 — Report

**Student:** Wasif Ali  
**Email:** washi51214@gmail.com  
**Repository:** https://github.com/WasifAli9/jenkins-lab11  
**Application:** Flask Task Manager with MySQL  

## 1. Selected application

A small **DevOps Task Manager** web app:

- Users can add tasks and mark them complete.
- Data is stored in **MySQL** (separate Docker container).
- Endpoints: `/` (UI), `/add`, `/complete/<id>`, `/health`.

## 2. Repository layout

| Path | Purpose |
|------|---------|
| `app/app.py` | Flask application |
| `app/templates/index.html` | UI |
| `Dockerfile` | Application image |
| `docker-compose.yml` | Local web + db run |
| `tests/` | Selenium tests + test Dockerfile |
| `Jenkinsfile` | Declarative CI/CD pipeline |
| `scripts/ec2-userdata.sh` | EC2 bootstrap for Docker + Jenkins |
| `SETUP_EC2_JENKINS.md` | EC2/Jenkins setup guide |

## 3. Pipeline stages

1. **Code Linting** — `flake8` on `app/`
2. **Code Build** — install Python deps + `compileall`
3. **Containerized Deployment** — MySQL container + app container on shared Docker network, port `5000`
4. **Containerized Selenium Testing** — ≥2 tests, JUnit `reports/report.xml`, archived in Jenkins
5. **Email Notification** — stage present; SMTP skipped for now (enable Email Extension + Gmail app password later)

## 4. Screenshots to capture (for submission)

Replace these placeholders with actual screenshots:

1. GitHub repository showing source files  
2. EC2 instance running (AWS console)  
3. Jenkins dashboard + installed plugins  
4. Successful pipeline run (all stages green)  
5. Lint console output  
6. Docker containers (`docker ps`) during deploy  
7. App UI in browser on port 5000  
8. Selenium / JUnit report in Jenkins artifacts  
9. GitHub webhook configuration  
10. (Optional later) Email with `report.xml` attachment  

## 5. How to run locally (optional)

```bash
docker compose up --build
# open http://localhost:5000
```

## 6. Learning outcomes covered

- Jenkins on EC2 (see setup guide)
- GitHub webhook triggered builds
- Declarative pipeline for lint/build/deploy/test
- App + DB containerization and networking
- Selenium tests in a dedicated container
- Archiving JUnit reports in Jenkins
