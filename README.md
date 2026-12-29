# LLM Works Docs

[![CI](https://github.com/llm-works/docs/actions/workflows/ci.yml/badge.svg)](https://github.com/llm-works/docs/actions/workflows/ci.yml)
![License](https://img.shields.io/badge/license-MIT-blue.svg)

Shell and build for [docs.llm-works.ai](https://docs.llm-works.ai), the documentation site for
the LLM Works open-source packages.

This repo holds the site's structure, header, styling and build tooling. Package content
(guides, examples, docstrings) lives in each package's own repository and is fetched during the
build, at the version set in `pyproject.toml`: `develop` while working on the site, release tags
for the published one. Fixes to a package's docs go to that package's repository.

## Development

```bash
make workspace      # set up .workspace/venv, or update it; needs Python 3.12 or newer
make serve          # the site with live reload, on localhost:8000
make check          # format, lint, type check, tests
make help           # every target
```

Every target runs in `.workspace/venv` once it is there, so nothing needs to be activated.

## Branches and releases

- `develop` is the default branch; pull requests target it.
- `main` is what is live. A merge from `develop` into `main` is a release: it deploys the site.
- Before that merge, set the five packages in `pyproject.toml` to release tags (`@develop` to
  `@v1.2.3`). The build, the versions shown on the pages, the examples and CI all follow those
  lines, and the deploy stops at anything but a release tag.
- There are no version tags and nothing is published to PyPI.

## License

MIT, see [LICENSE](LICENSE). Package content keeps the license of the package it comes from.
