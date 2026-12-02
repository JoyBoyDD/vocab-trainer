# Phase 0 notes: foundations

## What I did

- Chose the stack and recorded it in [ADR 0001](../decisions/0001-initial-tech-stack.md).
- Added `.gitignore`, `.editorconfig`, `.gitattributes`, a minimal README and agent instructions (`AGENTS.md`, `CLAUDE.md`).
- Created the GitHub repository, made it public, and protected `main` with a ruleset.
- Merged the first pull request (ADR 0001) with a squash merge.

## What I learned

- **ADRs** record a decision and its reasons. An accepted ADR is never edited: a new ADR replaces it. The "Consequences" section must list the costs, not only the benefits.
- **`.gitattributes`** fixes line endings in Git itself (`eol=lf`). `.editorconfig` only configures the editor. On Windows, a shell script with CRLF endings breaks inside a Linux container.
- **Commit e-mail**: the GitHub noreply address keeps my personal e-mail out of a public history.
- **Rewriting history** (`git rebase`, `--amend`) is fine before the first push, and dangerous after it.
- **Rulesets**: block deletions and force pushes on `main`, and require a pull request. Required approvals is 0 because GitHub does not let you approve your own pull request. Status checks will be required once CI exists (Phase 3).
- **Squash merge** creates a new commit on `main` with the same content, so the branch shows "1 commit ahead, 1 commit behind". Git cannot see that the branch was merged, so deleting it locally needs `git branch -D`.

## What went wrong / surprised me

- My commits used the noreply address of my old GitHub username. I fixed it by rewriting the three commits before the first push.
- A direct push to `main` was rejected with `GH013: Repository rule violations`. That was the goal: the protection works.
- I changed one decision along the way: business logic moved entirely to the backend, and the offline mode was dropped because I always have network access.

## What I would do differently

- Set up the ruleset and "Automatically delete head branches" right after creating the repository, before the first pull request.
- Check the Git user name and e-mail before the first commit.
