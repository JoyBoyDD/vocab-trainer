# ADR 0001: Initial tech stack

- Status: Accepted
- Date: 2026-12-01

## Context

vocab-trainer is a learning project. The app is deliberately simple; the real goal is to practice the tooling used to build, ship and run software in a company (CI/CD, artifacts, IaC, secrets, GitOps, observability).

Constraints:

- One developer, working alone, with a limited budget.
- The repository is public and serves as a portfolio, so the chosen tools should be widely used in the industry.
- The owner always has network access when using the app.
- The stack should look like a real company project: more than one language, more than one build chain, more than one container image.

## Decision

We will use:

| Area | Choice | Reason |
|---|---|---|
| Backend | Python, FastAPI | Practice Python; a second language gives a second toolchain and image |
| Frontend | React, TypeScript, Vite, installable PWA | Common stack; installs on the iPhone home screen |
| Database | PostgreSQL | Standard relational database, well supported everywhere |
| Business logic | Backend only; the frontend only displays data and calls the API | One place for logic and tests; no duplicated code across languages |
| Offline mode | None | Not needed by the owner; keeps the design simple |
| Scheduling algorithm | SM-2 | Small pure function, easy to test; FSRS is a possible later upgrade |
| Source hosting and CI | GitHub, GitHub Actions | Actions, GHCR and Dependabot are built in; public portfolio |
| Cloud provider | AWS | Most in-demand cloud skills; Hetzner is the fallback if costs grow |
| Infrastructure as code | Terraform | Industry standard; OpenTofu can be tried later on the same code |

Choices for later phases (Helm or Kustomize, Vault or OpenBao, Nexus or Artifactory, release tooling) will be made in their own ADRs when those phases start.

## Consequences

Positive:

- Two languages give two build chains, two sets of linters and tests, and two images to build, scan and publish, which is closer to real projects.
- Keeping all logic in the backend means one implementation of SM-2 and one place to test it.
- Tools match common job requirements (AWS, Terraform, GitHub Actions).

Negative:

- Two toolchains to maintain and keep up to date.
- The app does not work without network access.
- AWS bills mistakes easily: budget alerts must be in place before any resource is created, and costs will grow in Phase 8 (Kubernetes and observability on one VM).
- Terraform uses the BSL license; fine for this project, but worth knowing.
