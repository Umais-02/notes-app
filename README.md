# Notes App – Jenkins CI/CD (CSC336 Assignment 3)

A Flask web app that stores notes in MySQL. Jenkins on AWS EC2 lints, builds, deploys (app + MySQL in separate Docker containers), runs containerized Selenium tests (JUnit XML report) and emails the result.

- `app/` – Flask application
- `Dockerfile` – application image
- `selenium/` – Selenium tests and their Docker image
- `Jenkinsfile` – declarative pipeline

## Pipeline trigger
Pushing to `main` triggers the Jenkins pipeline through a GitHub webhook.
