# DM Sans Nerd Font — Design

Date: 2026-07-01
Status: Approved (pending spec review)

## Goal

Produce and publish a Nerd Fonts–patched build of Google's **DM Sans** (which is not
in the official Nerd Fonts collection). Distribute via a versioned **GitHub Release**
(source of truth) and a **Homebrew tap cask** that points at the Release assets.

This repo mirrors its sibling `quizhats/font-dm-mono-nerd-font` in structure, CI,
release flow, and supply-chain hardening. It differs in exactly one place: DM Sans
ships as a **variable font**, and the Nerd Fonts patcher only operates on static
fonts, so an **instancing stage** runs before patching. Everything downstream is
identical to dm-mono.

## Inputs and licensing

- Upstream: DM Sans, the 2023 Colophon variable redesign, vendored from
  `googlefonts/dm-fonts` (OFL-1.1). Two variable TTFs:
  - `DMSans[opsz,wght].ttf` — roman, axes opsz 9–40, wght 100–1000.
  - `DMSans-Italic[opsz,wght].ttf` — italic, same axes.
  - The exact upstream commit/tag is recorded at vendoring time and in the release
    notes.
- License: OFL-1.1. The Reserved Font Name clause requires the patched output be
  renamed; `font-patcher` renames it to "DM Sans Nerd Font", so the build is
  license-clean by construction. Upstream `OFL.txt` is vendored verbatim in `src/`.

## Distribution targets

1. **GitHub Release** on `quizhats/font-dm-sans-nerd-font` — the canonical artifact.
2. **Homebrew cask** in the separate tap repo `quizhats/homebrew-fonts`. Install UX:
   `brew tap quizhats/fonts && brew install --cask font-dm-sans-nerd-font`.

## The one difference from dm-mono: instancing

DM Mono ships static TTFs, so its pipeline was `src → patch → package`. DM Sans ships
two **variable** TTFs, and the Nerd Fonts patcher only eats statics. So a stage slots
in front:

```
src/ (2 variable TTFs + OFL)
  → instance   → build/static/ (6 statics)
  → patch      → out/ (12 patched TTFs)
  → verify     → (assert 12, all "Nerd Font")
  → package    → dist/ (zip + loose TTFs + sha256)
```

### Static matrix

Mirror dm-mono's weight lineup exactly: **Light, Regular, Medium**, each roman +
italic = **6 statics**. The opsz axis is pinned to the variable font's default value
(read from the `fvar` table at build time; not hardcoded to a guess). If the default
is not 14 it is surfaced before locking.

| weight   | wght value | roman | italic |
|----------|-----------:|:-----:|:------:|
| Light    | 300        | ✓     | ✓      |
| Regular  | 400        | ✓     | ✓      |
| Medium   | 500        | ✓     | ✓      |

### `scripts/instance.py`

Uses fontTools `varLib.instancer`. For each of the 3 weights, pin `opsz=<default>` and
`wght=<value>` on both the roman and italic source, with the name table updated
(`--update-name-table` semantics) so each static inherits its correct weight/style
names from the font's STAT table. Writes 6 static TTFs into `build/static/`
(gitignored intermediate).

The instancer runs **inside the pinned `nerdfonts/patcher` Docker image** (which
bundles fontTools). This keeps "you only need Docker" true for local builds and pins
the instancer to the same image digest as the patcher — one supply-chain surface, no
separate local Python/fonttools dependency.

## Build pipeline

Patching uses the official **`nerdfonts/patcher`** Docker image, **pinned by digest**
(same digest as dm-mono, re-confirmed during implementation). `scripts/patch.sh` runs
the image twice over `build/static/`:

- Standard flavor → `out/`: `--complete --careful`
  → family "DM Sans Nerd Font" (icons may be up to double-width).
- Mono flavor → `out/`: `--complete --careful --mono`
  → family "DM Sans Nerd Font Mono" (all icons forced single-cell).

`--careful` avoids overwriting glyphs already present in DM Sans. Result: 6 statics ×
2 flavors = **12 patched TTFs**.

The **Propo** flavor is intentionally not shipped: dm-mono did not ship it, and this
repo is a deliberate dm-mono clone.

`scripts/package.sh <version>`:

- Collects all patched TTFs into one release asset `DMSansNerdFont-v<version>.zip`.
- Also emits the loose TTFs as convenience assets.
- Writes `DMSansNerdFont-v<version>.zip.sha256`.

`scripts/verify.py`:

- Asserts exactly **12** patched TTFs in `out/`.
- Asserts each file's family name contains "Nerd Font".

## CI/CD

- **`ci.yml`** (PR + push to main): runs `instance` + `patch.sh` + `verify.py` as a
  smoke test to prove the build still works on the current sources/patcher. Publishes
  nothing.
- **`release.yml`** (trigger: push of a `v*` tag), credless model — top-level
  `permissions: contents: read`, job elevates to `contents: write`, `id-token: write`,
  `attestations: write`:
  1. `instance` → `patch.sh` → `verify.py` → `package.sh`.
  2. `actions/attest-build-provenance` over `dist/*.zip` and `dist/*.ttf`.
  3. Create the GitHub Release for the tag; upload the zip, loose TTFs, and `.sha256`.

No cross-repo secrets live in this repo. The `quizhats/homebrew-fonts` tap watches
this repo's releases and bumps its own cask, verifying the build-provenance
attestation first.

## Repository layout

```
font-dm-sans-nerd-font/
├── src/                              # vendored upstream DM Sans (OFL)
│   ├── DMSans[opsz,wght].ttf
│   ├── DMSans-Italic[opsz,wght].ttf
│   └── OFL.txt
├── scripts/
│   ├── instance.py                   # varLib.instancer: 2 variable → 6 static
│   ├── patch.sh                      # docker patcher over build/static/ → out/ (2 flavors)
│   ├── package.sh                    # zip out/ + emit sha256
│   └── verify.py                     # assert 12 TTFs, all "Nerd Font"
├── Casks/
│   └── font-dm-sans-nerd-font.rb     # reference copy of the cask (12 font stanzas)
├── .github/
│   ├── workflows/{ci.yml,release.yml}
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
one `font` stanza per patched TTF (6 Standard + 6 Mono). Final TTF filenames come from
the patcher output and are filled in once a build runs; expected shape
`DMSansNerdFont-<Weight>.ttf` and `DMSansNerdFontMono-<Weight>.ttf`.

## Versioning

- Tag-driven: `vX.Y.Z` on this repo triggers a release.
- Release notes record the upstream DM Sans commit/tag, the pinned opsz value, and the
  pinned `nerdfonts/patcher` image digest, so every release maps to exact inputs.

## Naming

Patched family renamed "DM Sans Nerd Font" (and "DM Sans Nerd Font Mono") per the OFL
Reserved Font Name clause, done automatically by `font-patcher`. README carries the
same license note as dm-mono.

## Out of scope (v1)

- The Propo flavor (dm-mono parity).
- Weights beyond Light/Regular/Medium (dm-mono parity).
- Multiple opsz instances (single pinned opsz only).
- npm / Fontsource packaging, woff2/web fonts.
- Shipping variable-font output (patcher requires statics).

## Open items to confirm during implementation

- Exact upstream `googlefonts/dm-fonts` commit/tag and the two variable TTF filenames.
- The variable font's default opsz value (assert, don't guess).
- Exact `nerdfonts/patcher` image digest and its precise CLI flags / mount layout.
- Exact patched TTF filenames the patcher emits (drives the cask `font` stanzas).
- fontTools `varLib.instancer` invocation for a clean static with correct name table,
  run via the patcher image's bundled Python.
```
