# Contributing Guide

Thank you for your interest in contributing to this project! We welcome community contributions to help improve and grow this software.

Please take a moment to review this document to understand the contribution process and ensure a smooth experience for everyone.

## Code of Conduct

This project and everyone participating in it is governed by the [Code of Conduct](CODE_OF_CONDUCT.md). By participating, you are expected to uphold this code. Please report unacceptable behavior to [Your Contact Email, e.g., maintenance@example.com].

## 💡 How to Contribute

There are many ways to contribute, not just by writing code:

1.  **Reporting Bugs:** Find and report errors or unexpected behavior.
2.  **Suggesting Features:** Propose new ideas and functionality.
3.  **Writing Documentation:** Improve our guides, READMEs, or API references.
4.  **Submitting Code:** Fix bugs, add features, or improve existing code via Pull Requests.

---

## 🐛 Reporting Bugs

If you find a bug, please help us by submitting an issue to our [Issue Tracker].

Before submitting a bug report, please check the existing issues to see if the problem has already been reported. If not, open a new issue and include the following details:

* **A clear and concise description** of the bug.
* **Steps to reproduce:** Provide the exact steps (1, 2, 3...) to replicate the issue.
* **Expected behavior** and the **actual behavior**.
* **Environment details:** Your operating system, version of the software, and any relevant dependencies.
* Screenshots or logs (if applicable).

## ✨ Suggesting Enhancements

We welcome suggestions for new features! To propose a new enhancement:

1.  Open a new issue in the [Issue Tracker].
2.  Use the "Feature Request" template (if available).
3.  Explain why the feature is needed and how it would be used.
4.  If possible, suggest a high-level technical approach.

---

## 💻 Submitting Code via Pull Requests (PRs)

For code changes, whether fixes or new features, please use the following workflow:

### General Workflow

1.  **Fork** the repository to your own GitHub account.
2.  **Clone** the fork to your local machine.
3.  **Create a new branch** for your fix or feature (e.g., `git checkout -b feature/new-api-endpoint` or `git checkout -b fix/auth-bug`).
4.  **Implement your changes.**
5.  **Write Tests** for the changes you made. All existing tests must pass.
6.  **Run linters/formatters** (if applicable) to ensure code style consistency.
7.  **Commit your changes** using a clear, descriptive commit message (see Commit Guidelines below).
8.  **Push** your changes to your remote branch.
9.  **Open a Pull Request** against the `main` or `master` branch of the original repository.

### Commit Guidelines

Please keep your commit messages clear and atomic. We recommend using a conventional commit format (e.g., the standard used in Angular):

* **`feat:`** for new features.
* **`fix:`** for bug fixes.
* **`docs:`** for documentation-only changes.
* **`style:`** for formatting, missing semicolons, etc. (no code change).
* **`refactor:`** for code changes that neither fix a bug nor add a feature.
* **`test:`** for adding or correcting tests.
* **`build:`** for changes that affect the build system or external dependencies.

**Example:** `fix: resolve ClassCastException when loading installation entity`

## 📝 Licensing

By submitting a Pull Request, you agree to license your contributions under the project's **[LICENSE]** (found in the root directory of this repository).