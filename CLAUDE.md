# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this repo is

A build pipeline that patches Google's **DM Sans** (a variable font) with Nerd Fonts
glyphs and publishes it as a versioned GitHub Release + a Homebrew cask. It mirrors the
sibling `quizhats/font-dm-mono-nerd-font`. There is no application to run; the
"product" is the 18 patched TTFs and the release that ships them.

## Commands (Docker is the only local dependency)

```sh
./scripts/patch.sh                 # instance src/ -> build/static/ (18), then patch -> out/ (18 TTFs)
./scripts/package.sh <version>     # zip out/ -> dist/DMSansNerdFont-v<version>.zip + loose TTFs + .sha256

# verify runs fontTools, which is NOT in the patcher image; use the python image:
docker run --rm -v "$PWD:/w:Z" -w /w \
  python:3.12-slim@sha256:423ed6ab25b1921a477529254bfeeabf5855151dc2c3141699a1bfc852199fbf \
  sh -c "pip install --quiet fonttools==4.63.0 && python3 scripts/verify.py out"   # asserts 18 + "Nerd Font"
```

- The patcher image is **amd64**; on Apple Silicon it runs under emulation and a full
  `patch.sh` takes several minutes. A platform warning on stderr is not a failure.
- `patch.sh` honors `SRC_DIR` / `BUILD_DIR` / `OUT_DIR`; `package.sh` honors `OUT_DIR` /
  `DIST_DIR`. `build/`, `out/`, `dist/` are gitignored build artifacts.

## Architecture and non-obvious constraints

**The pipeline:** `src/ (2 variable TTFs) -> instance -> build/static/ (18 statics) -> patch -> out/ (18) -> verify -> package -> dist/`. The only step that differs from the static-font sibling is instancing, because the Nerd Fonts patcher cannot consume a variable font.

**`scripts/instance.py` (the subtle part):**
- Pins `opsz=14` (a deliberate override; the font's `fvar` default is 9, the caption
  size) and each of the 9 named `wght` instances -> 18 statics (roman + italic).
- Before instancing it calls `strip_opsz_from_stat()` to delete the opsz AxisValues from
  the STAT table. DM Sans names every optical size ("9pt", "14pt", ...) as a non-elided
  STAT value; if left in, `updateFontNames` bakes a "14pt" token into the family and the
  patcher emits `DMSans 14pt Nerd Font`. Stripping keeps the static family clean `DM Sans`.

**Two pinned Docker images, different jobs:**
- `nerdfonts/patcher@sha256:5d7ffcb...` - patching only. Does **not** bundle fontTools.
- `python:3.12-slim@sha256:423ed6...` - instancing and verify; `pip install fonttools==4.63.0`.

**Naming:** the pre-patch static family is `DM Sans`; the patcher collapses the space
into `DMSans Nerd Font` (identical to dm-mono's `DMMono Nerd Font`). Output files are
`DMSansNerdFont-<Weight>.ttf`. Single **Standard** flavor only (no Mono/Propo), tracking
what the upstream `font-dm-sans` cask ships.

**18 is load-bearing.** `scripts/verify.py` asserts exactly 18 and `Casks/font-dm-sans-nerd-font.rb`
has exactly 18 `font` stanzas. Changing weights or flavors means updating both, and the
cask stanzas must be regenerated from real `out/*.ttf` filenames, never hand-invented.

**Releases (release-please):** merging Conventional Commits into `main` maintains a
release PR (`.github/workflows/release-please.yml`, config in `release-please-config.json`
+ `.release-please-manifest.json`). Merging that PR tags `vX.Y.Z`, then the gated
`build-release` job patches/verifies/packages, attaches an `attest-build-provenance`
attestation, and uploads assets. The build is in this workflow (not a `v*`-tag workflow)
because a token-created tag cannot trigger `on: push: tags`. Do not push version tags by
hand.

**Cask is a reference.** `Casks/font-dm-sans-nerd-font.rb` has placeholder
`version "0.0.0"` and a zero sha256. The installable cask lives in the separate
`quizhats/homebrew-fonts` tap, which watches this repo's releases and bumps itself
credlessly (verifying the attestation). This repo holds no cross-repo secrets.

## Conventions

- Everything external is pinned: upstream source (`googlefonts/dm-fonts@4412393`), both
  Docker images (by digest), GitHub Actions (by 40-char commit SHA + version comment),
  and `fonttools==4.63.0`. Keep it that way; Dependabot bumps the action SHAs.
- Commits are **signed** (`git commit -S`; repo signs via `gpg.format=ssh`) and follow
  **Conventional Commits** (the PR title becomes the squash commit). No em/en-dashes in
  committed text; use hyphens.
- The design spec and implementation plan live under `docs/superpowers/`; consult them
  before changing the build or output matrix.
- PRs and pushes to `main` run `.github/workflows/ci.yml` (a `patch.sh` + `verify.py`
  smoke test that publishes nothing). Keep workflows `actionlint`-clean.
