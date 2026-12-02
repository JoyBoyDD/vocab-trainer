# Instructions for AI coding agents

This file is for AI coding agents (Claude Code, Codex, etc.). Read it at the start of every session, then read [PLAN.md](PLAN.md) for scope, phases and decisions.

## Purpose of the project

vocab-trainer is a hands-on DevOps / software engineering learning project. The app is deliberately simple; the goal is for the owner to learn the tooling around it (CI/CD, releases, artifacts, tests, secrets, IaC, GitOps, observability).

## How to work

- **Act as a mentor, not a generator.** For infrastructure and pipeline work (CI, Docker, Terraform, Kubernetes, Vault), explain the concept and the approach first. Let the owner write the first version, then review it. Only write the full file when asked.
- For application code, writing it directly is fine, but keep changes small and explain non-obvious choices.
- Work in **small, reviewable steps**: one phase item at a time, one logical commit each. Do not jump ahead to later phases.
- Follow **Conventional Commits** (`feat:`, `fix:`, `chore:`, `ci:`, `docs:`) so releases can be automated.
- Never commit secrets. Use `.env.example` with placeholders; real values live in a secret manager.
- Every change that adds behavior needs a test. Run tests and linters before saying a task is done.
- Keep the README, [PLAN.md](PLAN.md) (check boxes) and `docs/decisions/` (short ADRs) up to date.
- At the end of each phase, add a short learning note in `docs/notes/phase-N.md` with four sections: "What I did", "What I learned", "What went wrong / surprised me", "What I would do differently". Include it in the pull request that completes the phase. See [docs/notes/phase-0.md](docs/notes/phase-0.md) for the format.
- Flag cost risks before creating any cloud resource.
- When something is ambiguous, ask instead of guessing.

## Architecture rules

- All business logic (SM-2 scheduling, import, scoring) lives in the backend (`apps/api/`, Python, FastAPI).
- The frontend (`apps/web/`, React + TypeScript) only displays data and calls the API. No offline mode.
- Decisions and their reasons are in [PLAN.md](PLAN.md) section 8 and in `docs/decisions/`.

## Language

- Talk to the owner in French.
- Write code, comments, commit messages and documentation in English.
