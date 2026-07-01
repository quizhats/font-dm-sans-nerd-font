# Contributing

Thanks for your interest. This repo builds a Nerd Fonts-patched DM Sans and
publishes it via GitHub Releases and the `quizhats/homebrew-fonts` Homebrew tap.

## Building locally

Requires Docker.

```sh
./scripts/patch.sh              # instance + patch src/ -> out/ (18 patched TTFs)
python3 -m pip install fonttools
python3 scripts/verify.py out   # assert 18 Nerd Font TTFs
./scripts/package.sh 0.0.0-dev  # zip + sha256 -> dist/
```

Do not commit patched output; `out/` and `dist/` are gitignored and CI builds them.

## Commit and PR conventions

- **Conventional Commits** for both messages and PR titles. PRs are
  **squash-merged**, and the squash commit uses the **PR title**, so the PR title
  itself must be a valid conventional commit (for example `fix: ...`, `ci: ...`).
- Commits must be **signed**; `main` requires signed commits.
- Branch names use conventional prefixes (`feat/`, `fix/`, `ci/`, `docs/`, ...).
- Keep workflows clean under `actionlint`, and pin every GitHub Action by full
  commit SHA (Dependabot keeps the pins current).

## Releases

Releases are cut by pushing a semver `vX.Y.Z` tag. The `release.yml` workflow then
patches, verifies, packages, attaches a build-provenance attestation, and creates the
GitHub Release in one run. The `quizhats/homebrew-fonts` tap watches releases and
bumps its own cask (verifying the attestation), so this repo holds no cross-repo
credentials.

## Good things to contribute

Bumping the pinned patcher image, adding a weight or flavor, or fixing the
build/release workflows.
