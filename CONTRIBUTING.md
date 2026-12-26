# Contributing to PROJECT_NAME

Thank you for your interest. This file tells you how to claim work, report problems and send changes.

## Before you start

- Find an issue. Join the [PulseEngine Discord](https://discord.gg/VU8RUByEeG). Its commission board lists the open issues, and you can ask questions there.
- Claim an issue. Comment on it on GitHub, so that two people do not work on the same thing. You can hold at most two issues at a time. When a pull request for one of them is merged, you can claim another.
- Use one GitHub account. Claims from a second account of the same person count toward the same limit of two.
- Read [`docs/project-plan.md`](docs/project-plan.md). It defines the scope. Ideas that are out of scope go in an issue first. Do not send a pull request for them.
- For security problems, do not open a public issue. Read [`SECURITY.md`](SECURITY.md).

## Report a bug

Open an issue and include:

1. Your OS and version.
2. The version of PROJECT_NAME.
3. The steps to reproduce the problem.
4. What you expected and what happened.

Do not paste secrets, keys or tokens.

## Set up the project

TODO: Requirements, then the clone, build and test commands.

## Send a change

1. Fork the repository and create a branch from `main`.
2. Keep each pull request to one change, and link the issue it closes.
3. Run the checks below before you push. CI runs the same checks.

   TODO: The lint, format, type check and test commands.

4. Add tests for new behavior.
5. Write a clear pull request title and describe what changed and why.

## Review rules

A maintainer reviews every pull request. The review checks these points:

- The change does what the issue asks, and nothing outside it.
- New behavior has tests, and the tests fail without the change.
- The docs that describe the changed behavior are updated in the same pull request.
- No secret ever reaches a log, an error message or the UI.

TODO: Rules that only this project has, for example a spec file that must stay in step with the code.

### Changes that always wait for a maintainer

A pull request waits for a maintainer's own review, however small it is, when it does one of these things:

- It changes `.github/`, dependency files, shell scripts, a Makefile, test setup such as `conftest.py`, `LICENSE`, `SECURITY.md`, this file or `docs/project-plan.md`.
- It changes crypto, authentication or key handling.
- It changes more than 600 lines.
- It contains text that a person cannot see on GitHub, such as zero-width or direction-override characters. The `Hidden text` check fails such a pull request.
- Its description, comments, commit messages or code address an AI tool or try to give instructions to a reviewer.

Write your pull request for the people who read it. Text that tries to steer a review counts against the pull request.

## Commit messages

Use a short summary line in the imperative mood, starting with the area you changed, for example:

```text
client: reject an empty pairing code
```

## License

When you contribute, you agree that your contribution is licensed under the [MIT License](LICENSE).
