# Contributing to llm-works/docs

This repository holds the site shell and build tooling. To fix or extend a package's guides,
examples or API docs, open a pull request on that package's repository instead.

## Development Setup

```bash
git clone https://github.com/llm-works/docs.git
cd docs
make workspace
```

## Running Checks

```bash
make test.unit      # unit tests
make test           # all tests
make check          # format, lint, type check, tests
```

Two groups of tests are skipped without what they need; CI runs both. The browser tests need the
built site (`make build`), and the example that uses llm-kelt needs PostgreSQL with pgvector, at the
URL in `DOCS_EXAMPLES_PG_URL`.

## Sign-off (DCO)

We use the [Developer Certificate of Origin (DCO)](https://developercertificate.org). Every commit
must be signed off, asserting you have the right to submit it under the project's MIT license.

```bash
git commit -s -m "your commit message"
```

Forgot? Amend with `git commit --amend -s`.

## PR Process

- Fork the repo, work on a branch
- Ensure every commit has `Signed-off-by:`
- Open PR against `develop`
- Maintainer review + merge gate applies — not every PR will be merged

**Merge policy:** all PRs are squash-merged.

## License

By contributing, you agree that your contributions will be licensed under the MIT License.
