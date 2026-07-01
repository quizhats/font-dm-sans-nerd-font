# DM Sans Nerd Font — Design

Date: 2026-07-01
Status: Approved (pending spec review)

## Goal

Produce and publish a Nerd Fonts–patched build of Google's **DM Sans** (which is not
in the official Nerd Fonts collection). Distribute via a versioned **GitHub Release**
(source of truth) and a **Homebrew tap cask** that points at the Release assets.

This repo reuses its sibling `quizhats/font-dm-mono-nerd-font` for structure, CI,
release flow, and supply-chain hardening. It differs from that sibling in two ways,
both forced by the source material rather than chosen:

1. DM Sans ships as a **variable font**; the Nerd Fonts patcher only operates on
   statics, so an **instancing stage** runs before patching.
2. To match the upstream Homebrew `font-dm-sans` cask, which ships a **single form**
   of the font across its **full weight range**, this build ships **one flavor**
   (Standard) across **all 9 named weights** — not dm-mono's two-flavor pattern.

## Parity target: the upstream `font-dm-sans` cask

The official cask (`homebrew/cask`, `Casks/font/font-d/font-dm-sans.rb`) installs the
font as **two variable files, one form, no flavor concept**:

```ruby
cask "font-dm-sans" do
  version :latest
  sha256 :no_check
  url "https://github.com/google/fonts.git", ... only_path: "ofl/dmsans"
  font "DMSans-Italic[opsz,wght].ttf"
  font "DMSans[opsz,wght].ttf"
end
```

The full weight range (100–1000) and optical-size range (9–40) live inside those two
files; the OS selects an instance at render time. There is no static weight set and no
"flavor" split to mirror.

Our build is the faithful Nerd Font analog of that: **all named weights, single form,
plus icons and supply-chain pinning.** We diverge from upstream only where we must:

- We **synthesize statics** (upstream is variable) — the patcher requires it.
- We **pin a single opsz = 14** (text optical size). A static cannot carry a live
  axis; the font's own `fvar` default is 9 (the caption design = axis minimum), so we
  override to 14 as the general-purpose text pin.
- We **pin inputs and sign outputs** (upstream trusts a live `:no_check` git branch;
  we pin the upstream commit, pin the patcher digest, sha256 the zip, and attest build
  provenance).

## Inputs and licensing

- Upstream: DM Sans, the 2023 Colophon variable redesign, vendored from
  `googlefonts/dm-fonts` (OFL-1.1). Two variable TTFs:
  - `DMSans[opsz,wght].ttf` — roman, axes opsz 9–40, wght 100–1000.
  - `DMSans-Italic[opsz,wght].ttf` — italic, same axes.
  - The exact upstream commit/tag is recorded at vendoring time and in the release
    notes.
- License: OFL-1.1. The Reserved Font Name clause requires the patched output be
  renamed; `font-patcher` renames it (to "DMSans Nerd Font"), so the build is
  license-clean by construction. Upstream `OFL.txt` is vendored verbatim in `src/`.

## Distribution targets

1. **GitHub Release** on `quizhats/font-dm-sans-nerd-font` — the canonical artifact.
2. **Homebrew cask** in the separate tap repo `quizhats/homebrew-fonts`. Install UX:
   `brew tap quizhats/fonts && brew install --cask font-dm-sans-nerd-font`.

## Pipeline

```
src/ (2 variable TTFs + OFL)
  → instance   → build/static/ (18 statics)
  → patch      → out/ (18 patched TTFs, one flavor)
  → verify     → (assert 18, all "Nerd Font")
  → package    → dist/ (zip + loose TTFs + sha256)
```

### Static matrix

Instance **all 9 named weights**, each roman + italic = **18 statics** — the static
projection of the full weight range the upstream variable font exposes.

| weight    | wght value | roman | italic |
|-----------|-----------:|:-----:|:------:|
| Thin      | 100        | ✓     | ✓      |
| ExtraLight| 200        | ✓     | ✓      |
| Light     | 300        | ✓     | ✓      |
| Regular   | 400        | ✓     | ✓      |
| Medium    | 500        | ✓     | ✓      |
| SemiBold  | 600        | ✓     | ✓      |
| Bold      | 700        | ✓     | ✓      |
| ExtraBold | 800        | ✓     | ✓      |
| Black     | 900        | ✓     | ✓      |

(Exact `wght` values and the named-instance list are read from the font's `fvar` /
STAT tables at build time, not hardcoded to this table.)

The opsz axis is pinned to **14** (text optical size). The font's own `fvar` default
is 9 (= axis minimum, the caption design); we override to 14 as the general-purpose
text pin. Single opsz only.

### `scripts/instance.py`

Uses fontTools `varLib.instancer`. For each named weight, pin `opsz=14` and
`wght=<value>` on both the roman and italic source, with the name table updated so
each static inherits its correct weight/style names from the font's STAT table. Writes
18 static TTFs into `build/static/` (gitignored intermediate).

The instancer runs **inside a pinned `python:3.12-slim` image**
(`sha256:423ed6ab25b1921a477529254bfeeabf5855151dc2c3141699a1bfc852199fbf`) that
installs `fonttools==4.63.0` at build time. The `nerdfonts/patcher` image does **not**
bundle fontTools, so it cannot host the instancer. Running instancing in a container
keeps "you only need Docker" true for local builds, and the pinned fontTools version
matches what CI and `verify.py` use.

### Patching (`scripts/patch.sh`)

One docker run over `build/static/`, mirroring the upstream single-form model:

- `--complete --careful` → family "DMSans Nerd Font" (patcher collapses the space;
  matches dm-mono's "DMMono Nerd Font").

`--careful` avoids overwriting glyphs already present in DM Sans. Result: 18 statics ×
1 flavor = **18 patched TTFs**. The **Mono** and **Propo** flavors are intentionally
not shipped: upstream `font-dm-sans` has no flavor split, and this build tracks
upstream, not dm-mono's two-flavor pattern.

### Package (`scripts/package.sh <version>`)

- Collects all patched TTFs into one release asset `DMSansNerdFont-v<version>.zip`.
- Also emits the loose TTFs as convenience assets.
- Writes `DMSansNerdFont-v<version>.zip.sha256`.

### Verify (`scripts/verify.py`)

- Asserts exactly **18** patched TTFs in `out/`.
- Asserts each file's family name contains "Nerd Font".

## CI/CD

- **`ci.yml`** (PR + push to main): runs `instance` + `patch.sh` + `verify.py` as a
  smoke test to prove the build still works on the current sources/patcher. Publishes
  nothing. Top-level `permissions: contents: read`.
- **`release-please.yml`** (trigger: push to main), credless model — top-level
  `permissions: contents: read`. Two jobs:
  1. `release-please` (perms `contents: write`, `pull-requests: write`): maintains a
     release PR from Conventional Commits (`release-type: simple`, manifest mode, tags
     `vX.Y.Z`). Merging the PR creates the tagged GitHub Release.
  2. `build-release` (`needs: release-please`, `if: release_created`; perms
     `contents: write`, `id-token: write`, `attestations: write`): checks out the tag,
     `instance` → `patch.sh` → `verify.py` → `package.sh`, `actions/attest-build-provenance`
     over `dist/*.zip` and `dist/*.ttf`, then uploads the zip, loose TTFs, and `.sha256`
     to the release. The build lives here (not a standalone `v*`-tag workflow) because a
     token-created tag does not trigger `on: push: tags`.

No cross-repo secrets live in this repo (only the implicit `GITHUB_TOKEN`). The
`quizhats/homebrew-fonts` tap watches this repo's releases and bumps its own cask,
verifying the build-provenance attestation first. Version bumps and tags are owned by
release-please; do not hand-edit or push tags.

## Repository layout

```
font-dm-sans-nerd-font/
├── src/                              # vendored upstream DM Sans (OFL)
│   ├── DMSans[opsz,wght].ttf
│   ├── DMSans-Italic[opsz,wght].ttf
│   └── OFL.txt
├── scripts/
│   ├── instance.py                   # varLib.instancer: 2 variable → 18 static
│   ├── patch.sh                      # docker patcher over build/static/ → out/ (1 flavor)
│   ├── package.sh                    # zip out/ + emit sha256
│   └── verify.py                     # assert 18 TTFs, all "Nerd Font"
├── Casks/
│   └── font-dm-sans-nerd-font.rb     # reference copy of the cask (18 font stanzas)
├── .github/
│   ├── workflows/{ci.yml,release-please.yml}
│   ├── ISSUE_TEMPLATE/, pull_request_template.md
│   ├── CODE_OF_CONDUCT.md, CONTRIBUTING.md, SECURITY.md
│   └── dependabot.yml
├── build/static/                     # gitignored instancing intermediate
├── out/                              # gitignored patcher output
├── dist/                             # gitignored release artifacts
├── docs/superpowers/{specs,plans}/
├── README.md
└── LICENSE
```

`.claude/` and `.superpowers/` are copied from the sibling repo.

## Homebrew cask

`Casks/font-dm-sans-nerd-font.rb` is the reference; the live copy lives in the tap.
Placeholder `version "0.0.0"` and zero sha256, `livecheck` via `:github_latest`, and
one `font` stanza per patched TTF (18 total, one flavor). Final TTF filenames come from
the patcher output and are filled in once a build runs; expected shape
`DMSansNerdFont-<Weight>.ttf`.

## Versioning

- release-please-driven: Conventional Commits on `main` drive the version; merging the
  release PR tags `vX.Y.Z` and publishes. `release-type: simple` with manifest
  (`release-please-config.json`, `.release-please-manifest.json`, seeded at `0.0.0`).
- Release notes are generated by release-please from the commit history; the build job
  ties each release to exact inputs (upstream DM Sans commit, pinned opsz, pinned
  `nerdfonts/patcher` digest).

## Naming

`font-patcher` renames the family automatically (satisfying the OFL Reserved Font Name
clause). The pre-patch static family is `DM Sans`; the patched family the patcher emits
is `DMSans Nerd Font` — it collapses the internal space when building the Nerd Font
name, exactly as DM Mono yields `DMMono Nerd Font` from `DM Mono` (confirmed by patching
a DM Mono static). Patched filenames are `DMSansNerdFont-<Weight>.ttf`. The cask's
`name` display label may still read "DM Sans Nerd Font" (cosmetic, mirroring dm-mono).
README carries the same license note as dm-mono.

## Out of scope (v1)

- Mono and Propo flavors (upstream `font-dm-sans` ships a single form).
- Multiple opsz instances (single pinned opsz only).
- Shipping variable-font output (patcher requires statics).
- npm / Fontsource packaging, woff2/web fonts.

## Open items to confirm during implementation

- The exact named-instance list (assert from `fvar` / STAT, don't guess). The `fvar`
  opsz default is **9** (recorded from the vendored fonts); we pin **opsz=14** by
  decision, not the default.
- Exact patched TTF filenames the patcher emits (drives the cask `font` stanzas).
- fontTools `varLib.instancer` invocation for a clean static with correct name table,
  run via the pinned `python:3.12-slim` image (the `nerdfonts/patcher` image does not
  bundle fontTools).
```
