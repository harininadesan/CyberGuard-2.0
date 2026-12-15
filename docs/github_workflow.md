# GitHub collaboration workflow

## Branches

- Keep the default branch (`main` or the repository's configured equivalent) stable.
- Create a short-lived branch per task: `feature/<topic>`, `fix/<topic>`, or `docs/<topic>`.
- Do not work directly on the default branch. Keep each change focused and pull the latest default branch before opening a pull request.

## Commits

- Make small, coherent commits with imperative messages, for example `Add alert contract example`.
- Never commit `.env`, credentials, local database files, private telemetry, or generated model/data artifacts.
- Check `git status` and review the diff before committing. Do not include unrelated files.

## Pull requests and reviews

1. Push the task branch to the approved repository and open a pull request targeting the default branch.
2. Describe purpose, affected contracts/modules, tests run, and any follow-up work. Link related work if applicable.
3. Request review from the owner of every affected area; shared API/JSON/database changes require cross-role review.
4. Resolve review comments, run focused tests, and confirm the pull-request diff contains only intended files.
5. Merge using the repository's approved method only after required checks/reviews pass. Delete the branch after merge if the repository policy permits.

## Safe integration rules

- Follow the ownership table in `team_responsibilities.md`; ask the owner before editing their area.
- Update the relevant contract documentation and examples with breaking changes.
- Do not merge incompatible alert or incident shapes. Preserve unknown values and evidence provenance.
- Never force-push shared branches or rewrite another developer's history.
- Do not add AWS credentials or provision resources as part of a code pull request.

This workflow documents a proposal; no repository settings, Git configuration, commits, or remote operations were changed during scaffolding.
