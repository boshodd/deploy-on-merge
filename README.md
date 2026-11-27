# Deploy-on-Merge

A small Python API (ticket tracker) with the cloud platform built around it: infrastructure as code,
a CI/CD pipeline, monitoring, and automation on AWS. Merging code to `main` tests, scans and deploys it
with no manual steps.

> Status: **Phase 1 (app) and the CI half of Phase 3 are in place.** See the roadmap below, and
> `docs/ci-guide.md` for how to run the pipeline without needing Docker on your own machine.

## Run it locally

```bash
# Option A: full stack with PostgreSQL
docker compose up --build
# API:  http://localhost:8000      Docs: http://localhost:8000/docs

# Option B: no Docker, SQLite
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
uvicorn app.main:app --reload
```

Run the tests and linter:

```bash
pytest
ruff check .
```

Try it:

```bash
curl -X POST localhost:8000/tickets -H 'Content-Type: application/json' -d '{"title":"Printer offline"}'
curl localhost:8000/tickets
curl -X PATCH localhost:8000/tickets/1/close
```

## Repo layout

```
app/                  the API
tests/                pytest tests
terraform/            AWS infrastructure (Phase 2)
.github/workflows/    CI/CD pipelines (Phase 3)
docs/                 architecture diagram, runbook, problems-I-solved log
```

## Roadmap

- [x] Phase 1: app, tests, Dockerfile, docker-compose
- [ ] Phase 2: Terraform (VPC, ECS Fargate, ALB, RDS, ECR, remote state)
- [x] Phase 3a: GitHub Actions CI (lint, test, Docker build, smoke test, Trivy scan, push to GHCR)
- [ ] Phase 3b: deploy stage (Terraform plan/apply, deploy to AWS, OIDC) once Phase 2 exists
- [ ] Phase 4: dev/prod environments, approval gate
- [ ] Phase 5: Secrets Manager, least-privilege IAM
- [ ] Phase 6: CloudWatch dashboards and alarms
- [ ] Phase 7: Python Lambda automation (cost saving, tag checks, notifications)
- [ ] Phase 8: rollback, runbook, demo

## Problems I solved

_Add an entry each time something breaks: what happened, how you diagnosed it, how you fixed it.
See `docs/problems-solved.md`._
