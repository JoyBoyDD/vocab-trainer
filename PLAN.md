# Project plan: vocab-trainer (working title)

A spaced-repetition vocabulary app for learning English, built as a **hands-on DevOps / software engineering learning project**.
The app itself is deliberately simple. The goal is to master the tooling around it: CI/CD, releases, an artifact repository, tests, secrets management, infrastructure as code, GitOps and observability.

## 1. Goals

- Build a real app and run it through a realistic production-style lifecycle.
- Learn by doing: the owner writes the pipelines, Dockerfiles, Terraform and manifests. AI agents explain, review and unblock.
- Produce a portfolio-quality repo with English documentation (also useful as English practice).

Non-goals: competing with Anki, supporting many users, building a polished commercial product.

## 2. Instructions for AI coding agents (Claude Code, Codex, etc.)

Moved to [AGENTS.md](AGENTS.md). Codex reads it automatically; [CLAUDE.md](CLAUDE.md) imports it for Claude Code.

## 3. Product scope

### MVP (v1)
- Cards with: English word or expression, French meaning, example sentence.
- Import cards from a tab-separated text file (see section 7).
- Add a new card quickly.
- Spaced repetition scheduling (start with SM-2; consider FSRS later).
- "Due today" review screen with a daily streak counter.
- Text-to-speech pronunciation (Web Speech API).
- Mini-test mode (multiple words, answer, score and list of misses).
- Installable PWA (works from the iPhone home screen). Online only: no offline mode.
- Export and import of all data as a backup (JSON).

All business logic (scheduling, import, scoring) lives in the backend. The frontend only displays data and sends user actions to the API.

### v2
- User accounts and authentication.
- AI-generated example sentences (needs an API key, a good reason for a secret manager).
- Vocabulary-level estimation test.
- Stats dashboard.

## 4. Proposed architecture (adjust in Phase 0 if desired)

| Layer | Default choice | Notes |
|---|---|---|
| Frontend | React + TypeScript + Vite, PWA | Display only, no business logic, online only |
| Backend | Python (FastAPI) | Chosen on purpose: two languages, two toolchains, two images |
| Database | PostgreSQL | From Phase 1 |
| Containers | Docker, Docker Compose locally | |
| CI/CD | GitHub Actions | Alternative: GitLab CI |
| Artifacts | GHCR first, then Nexus OSS or JFrog Artifactory | Images and npm packages |
| Secrets | HashiCorp Vault or OpenBao | |
| IaC | Terraform | Most common in job ads; OpenTofu can be tried on the same code later |
| Orchestration | k3s, Helm or Kustomize, Argo CD | Same GitOps model as at work |
| Observability | Prometheus, Grafana, Loki | |
| Security | Trivy, Dependabot, optionally SonarQube | |

Suggested repo layout:

```
vocab-trainer/
  apps/
    web/            # frontend PWA
    api/            # backend (Python, FastAPI)
  infra/
    terraform/      # cloud resources
    k8s/            # manifests / Helm charts (GitOps repo content)
  .github/workflows/
  docs/
    decisions/      # ADRs
    notes/          # learning notes, one per phase
    runbooks/
  PLAN.md
  README.md
```

## 5. Phases

Each phase ends with a short written note in `docs/notes/phase-N.md` on what was learned and what went wrong.

### Phase 0: Foundations
- [x] Create the repo, README, `.gitignore`, `.editorconfig`, `.gitattributes` (no license for now: all rights reserved by default)
- [x] Branch protection on `main`, pull requests only, even when working alone
- [x] Adopt Conventional Commits
- [x] Decide the stack above and record it as [ADR 0001](docs/decisions/0001-initial-tech-stack.md)

**Learn:** trunk-based workflow, PR hygiene.

### Phase 1: Backend and database
- [x] FastAPI app with cards and review endpoints, validation, error handling
- [x] SM-2 scheduling in the backend, with unit tests
- [x] PostgreSQL with migrations (Alembic), database run with `docker-compose.yml`
- [x] Import of the sample file, backup export and import (JSON)
- [x] API tests (unit and integration with a test database)
- [x] Daily streak counter, from a review history table
- [x] Linting, formatting and type checking (Ruff, mypy)
- [x] Config through environment variables, `.env.example`

**Learn:** API design, 12-factor config, integration testing.

### Phase 2: Frontend and local stack
- [ ] React frontend that only displays data and calls the API (review flow, add card, mini-test, streak)
- [ ] Text-to-speech pronunciation
- [ ] PWA manifest so the app installs on the phone home screen
- [ ] `docker-compose.yml` running frontend, API and database
- [ ] A few end-to-end tests (Playwright) against the full stack
- [ ] Linting and formatting (ESLint, Prettier)

**Done when:** the full stack runs locally with one command and the app can be used from a phone on the local network.

**Learn:** containers, multi-service local environments, end-to-end testing.

### Phase 3: Continuous integration
- [ ] Workflow on every PR: install, lint, test, build
- [ ] Docker image build with caching
- [ ] Image scan with Trivy, dependency updates with Dependabot
- [ ] Required status checks before merge
- [ ] Optional: SonarQube for code quality and coverage

**Done when:** a broken test or a vulnerable image blocks the merge.

### Phase 4: Releases and artifacts
- [ ] Semantic versioning with automated changelog and tags (semantic-release or release-please)
- [ ] Push versioned images to GHCR
- [ ] Stand up Nexus OSS or an Artifactory free tier, publish images or packages there
- [ ] Image tagging policy (never deploy `latest`)

**Learn:** release engineering, artifact promotion, immutable tags.

### Phase 5: Infrastructure as code
- [ ] Set **budget alerts** on the cloud account first
- [ ] Terraform: one small server or VM, network, firewall, DNS
- [ ] Remote state with locking
- [ ] Prove `destroy` then `apply` recreates everything

**Learn:** IaC workflow, state, cost control.

### Phase 6: First deployment (CD v1)
- [ ] Deploy with Docker Compose on the server, triggered by the pipeline
- [ ] HTTPS with a reverse proxy (Caddy or Traefik)
- [ ] Health checks, automatic rollback on failure
- [ ] Database backups and a tested restore

**Done when:** merging to `main` and tagging a release updates the live app without manual steps.

### Phase 7: Secrets management
- [ ] Run Vault or OpenBao
- [ ] Move database credentials and API keys into it
- [ ] The app and the pipeline fetch secrets at runtime (short-lived where possible)
- [ ] Rotate a secret and verify nothing breaks

**Learn:** secret lifecycle, authentication methods, least privilege.

### Phase 8: Kubernetes and GitOps
- [ ] Install k3s
- [ ] Package the app with Helm or Kustomize
- [ ] Argo CD watches the `infra/k8s` directory and syncs the cluster
- [ ] Separate staging and production namespaces, promotion through Git
- [ ] Ingress and cert-manager

**Learn:** declarative deployment, drift detection, rollbacks through Git.

### Phase 9: Observability
- [ ] Prometheus metrics from the API
- [ ] Grafana dashboards (latency, errors, saturation)
- [ ] Centralized logs (Loki)
- [ ] Alerts for downtime and error spikes
- [ ] Define one simple SLO

### Phase 10: Hardening and documentation
- [ ] Runbooks for common incidents
- [ ] Threat-model notes, dependency and image policy
- [ ] Architecture diagram and a polished English README
- [ ] Short retrospective

## 6. Cost guardrails

- Budget alerts before any resource is created.
- Prefer one small VM (or k3s on one VM) over managed Kubernetes while learning.
- Tag every resource, destroy what is not in use.
- Check pricing and free-tier terms on the provider's site before choosing; they change.

## 7. Sample data

`anki_vocabulaire_anglais.txt` is a tab-separated file with 24 cards. Each line is `word<TAB>French meaning — example sentence`. Use it as the import test fixture.

## 8. Open decisions

- ~~Cloud provider~~: **decided: AWS** (most in-demand skills; the plan self-hosts most tooling, so the cloud mainly provides a VM, networking, DNS and Terraform state in S3 with `use_lockfile`). Fallback if Phase 8 costs grow: Hetzner. See [ADR 0001](docs/decisions/0001-initial-tech-stack.md).
- Domain name for HTTPS.
- ~~Backend language~~: **decided: Python (FastAPI)**, to practice Python and run a polyglot build (npm + Python toolchains, separate images and pipelines). See [ADR 0001](docs/decisions/0001-initial-tech-stack.md).
- ~~Repository host~~: **decided: GitHub** (Actions, GHCR, Dependabot built in; portfolio visibility). See [ADR 0001](docs/decisions/0001-initial-tech-stack.md).
- ~~Scheduling algorithm~~: **decided: SM-2** for the MVP (simple pure function, easy to test); FSRS is a possible v2 upgrade. See [ADR 0001](docs/decisions/0001-initial-tech-stack.md).
- ~~IaC tool~~: **decided: Terraform** (industry standard; BSL license is fine for personal use). See [ADR 0001](docs/decisions/0001-initial-tech-stack.md).
- ~~Where business logic runs~~: **decided: backend only**, frontend is display only. Offline mode dropped (the owner always has network). See [ADR 0001](docs/decisions/0001-initial-tech-stack.md).
