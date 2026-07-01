# DM Sans Nerd Font Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a Homebrew-installable Nerd Fonts patch of the variable font DM Sans, tracking the upstream `font-dm-sans` cask (all 9 named weights, single form), published via a pinned, attested GitHub Release.

**Architecture:** Vendor the two upstream variable TTFs. A new `instance.py` stage (fontTools `varLib.instancer`, run inside a pinned `python:3.12-slim` image) pins opsz to 14 and produces 18 static weights. `patch.sh` runs the Nerd Fonts patcher once (Standard flavor only) over those statics → 18 patched TTFs. `verify.py` asserts count + family naming. `package.sh` zips + checksums. CI smoke-tests the build; a `v*` tag triggers a credless, attested Release. A separate tap repo consumes the Release.

**Tech Stack:** bash, Docker (`nerdfonts/patcher` for patching + `python:3.12-slim` for fontTools, both pinned by digest), fontTools `4.63.0`, GitHub Actions (SHA-pinned), Homebrew cask Ruby DSL.

## Global Constraints

- Patcher image, pinned by digest (same as sibling; re-confirm during Task 4): `nerdfonts/patcher@sha256:5d7ffcb702a7c14eeda9b107f9dadd6d250dedf9d1f0993d966b4fd8337c47a6`
- Upstream source, pinned commit: `googlefonts/dm-fonts@4412393b7d2de9fe7a92064c2dce9b5af5d7fd26`
- fontTools in CI: `4.63.0`.
- Instancer/verify runtime image, pinned by digest (the `nerdfonts/patcher` image does NOT bundle fontTools): `python:3.12-slim@sha256:423ed6ab25b1921a477529254bfeeabf5855151dc2c3141699a1bfc852199fbf`, running `pip install --quiet fonttools==4.63.0` at build time. This preserves the "you only need Docker" local-build promise.
- opsz pin: every weight is instanced at **opsz=14** (text optical size). The font's `fvar` default is 9 (= axis minimum, caption design); overridden to 14 by decision.
- Patched font family, as emitted by `font-patcher`: `DMSans Nerd Font` (the patcher collapses the space when building the Nerd Font family, exactly as DM Mono yields `DMMono Nerd Font` from `DM Mono` — confirmed by patching a DM Mono static). The pre-patch static family is `DM Sans` (with space). Renamed per the OFL Reserved Font Name clause. Standard flavor ONLY — no Mono, no Propo. (The cask's `name` display label may still read "DM Sans Nerd Font", mirroring dm-mono's cosmetic label.)
- Expected patched TTF count: **18** (9 named weights × roman/italic × 1 flavor).
- Release asset name: `DMSansNerdFont-v<version>.zip` (+ `.sha256`, + loose TTFs).
- Actions pinned to the same commit SHAs the sibling uses: `actions/checkout@9c091bb21b7c1c1d1991bb908d89e4e9dddfe3e0` (v7.0.0), `actions/attest-build-provenance@a2bbfa25375fe432b6a289bc6b6cd05ecd0c4c32` (v4.1.0), `softprops/action-gh-release@718ea10b132b3b2eba29c1007bb80653f286566b` (v3.0.1).
- Commits: Conventional Commits, **GPG-signed** (`git commit -S`). No em-dashes / en-dashes in any committed text.
- Do NOT run `gh repo create` or `git push` anywhere in this plan. Local build must be green and ryan must sign off first (handoff instruction).
- Sibling repo to copy scaffolding from: `~/github/quizhats/font-dm-mono-nerd-font`.

---

### Task 1: Repo scaffolding and copied config

Copy the sibling's static scaffolding (community health, CI-adjacent config, license, `.claude`) with `dm-mono` → `dm-sans` substitutions. No fonts or scripts yet.

**Files:**
- Create: `.gitignore`, `LICENSE`, `.claude/settings.local.json`, `.superpowers/sdd/.gitignore`
- Create: `.github/dependabot.yml`, `.github/ISSUE_TEMPLATE/config.yml`, `.github/ISSUE_TEMPLATE/bug_report.md`, `.github/pull_request_template.md`, `.github/CODE_OF_CONDUCT.md`, `.github/CONTRIBUTING.md`, `.github/SECURITY.md`

**Interfaces:**
- Produces: a committed scaffold with correct repo-name references, ready for src/scripts.

- [ ] **Step 1: Copy the verbatim-safe files**

```bash
cd ~/github/quizhats/font-dm-sans-nerd-font
S=~/github/quizhats/font-dm-mono-nerd-font
mkdir -p .github/ISSUE_TEMPLATE .claude .superpowers/sdd
cp "$S/.gitignore" .gitignore
cp "$S/LICENSE" LICENSE
cp "$S/.claude/settings.local.json" .claude/settings.local.json
cp "$S/.superpowers/sdd/.gitignore" .superpowers/sdd/.gitignore
cp "$S/.github/dependabot.yml" .github/dependabot.yml
cp "$S/.github/ISSUE_TEMPLATE/bug_report.md" .github/ISSUE_TEMPLATE/bug_report.md
cp "$S/.github/pull_request_template.md" .github/pull_request_template.md
cp "$S/.github/CODE_OF_CONDUCT.md" .github/CODE_OF_CONDUCT.md
cp "$S/.github/CONTRIBUTING.md" .github/CONTRIBUTING.md
cp "$S/.github/SECURITY.md" .github/SECURITY.md
cp "$S/.github/ISSUE_TEMPLATE/config.yml" .github/ISSUE_TEMPLATE/config.yml
```

Note: do NOT copy `.superpowers/sdd/task-*.md` or `review-*.diff` — those are the sibling's execution history. Our own execution regenerates them.

- [ ] **Step 2: Rewrite repo-name and font-name references**

Replace every `dm-mono`/`DM Mono`/`DMMono` reference in the copied text files with the DM Sans equivalent. Run:

```bash
cd ~/github/quizhats/font-dm-sans-nerd-font
grep -rl -e 'dm-mono' -e 'DM Mono' -e 'DMMono' -e 'dmmono' .github .claude .superpowers LICENSE 2>/dev/null \
  | while read -r f; do
      sed -i '' \
        -e 's/font-dm-mono-nerd-font/font-dm-sans-nerd-font/g' \
        -e 's/DM Mono/DM Sans/g' \
        -e 's/DMMono/DMSans/g' \
        -e 's/dm-mono/dm-sans/g' \
        -e 's/dmmono/dmsans/g' \
        "$f";
    done
```

- [ ] **Step 3: Verify no stale references remain**

Run:
```bash
cd ~/github/quizhats/font-dm-sans-nerd-font
grep -rn -e 'dm-mono' -e 'DM Mono' -e 'DMMono' -e 'dmmono' -e 'ofl/dmmono' .github .claude .superpowers LICENSE
```
Expected: no output (exit 1 from grep). The upstream config.yml link should now point to `googlefonts/dm-fonts` (unchanged path, correct for DM Sans too) and the SECURITY advisories URL to `font-dm-sans-nerd-font`.

- [ ] **Step 4: Commit**

```bash
cd ~/github/quizhats/font-dm-sans-nerd-font
git add .gitignore LICENSE .claude .superpowers .github
git commit -S -m "chore: scaffold repo config from sibling template"
```

---

### Task 2: Vendor upstream DM Sans (variable) into src/

Fetch the two variable TTFs and OFL from the pinned upstream commit; assert the axes are what the design expects.

**Files:**
- Create: `src/DMSans[opsz,wght].ttf`, `src/DMSans-Italic[opsz,wght].ttf`, `src/OFL.txt`

**Interfaces:**
- Produces: `src/` containing exactly the two variable TTFs + `OFL.txt`, the input `instance.py` (Task 3) reads.

- [ ] **Step 1: Download the pinned upstream files**

```bash
cd ~/github/quizhats/font-dm-sans-nerd-font
mkdir -p src
C=4412393b7d2de9fe7a92064c2dce9b5af5d7fd26
base="https://raw.githubusercontent.com/googlefonts/dm-fonts/$C"
curl -fsSL --globoff -o "src/DMSans[opsz,wght].ttf"        "$base/Sans/fonts/variable/DMSans%5Bopsz,wght%5D.ttf"
curl -fsSL --globoff -o "src/DMSans-Italic[opsz,wght].ttf" "$base/Sans/fonts/variable/DMSans-Italic%5Bopsz,wght%5D.ttf"
curl -fsSL           -o "src/OFL.txt"                      "$base/Sans/OFL.txt"
ls -la src/
```
Expected: three files, the two TTFs non-trivial in size (hundreds of KB), `OFL.txt` present.

- [ ] **Step 2: Assert the axes and named instances match the design (this is the test)**

Run the check inside the pinned patcher image (has fontTools; no local Python dep):

```bash
cd ~/github/quizhats/font-dm-sans-nerd-font
IMG='nerdfonts/patcher@sha256:5d7ffcb702a7c14eeda9b107f9dadd6d250dedf9d1f0993d966b4fd8337c47a6'
docker run --rm -v "$PWD/src:/in:Z" --entrypoint python3 "$IMG" - <<'PY'
from fontTools import ttLib
for name in ("DMSans[opsz,wght].ttf", "DMSans-Italic[opsz,wght].ttf"):
    f = ttLib.TTFont(f"/in/{name}")
    axes = {a.axisTag: (a.minValue, a.defaultValue, a.maxValue) for a in f["fvar"].axes}
    insts = sorted({round(i.coordinates.get("wght")) for i in f["fvar"].instances})
    print(name, "axes=", axes)
    print(name, "wght instances=", insts)
    assert "opsz" in axes and "wght" in axes, "missing expected axis"
    assert len(insts) == 9, f"expected 9 weight instances, got {len(insts)}"
print("OK: axes and 9 weights present in both files")
PY
```
Expected: prints `opsz` range ~ (9, ?, 40), `wght` range (100, 400, 1000), 9 weight instances per file, ends `OK`. **Record the printed opsz default** in the spec's open-items note. If it is not 14, surface to ryan before continuing.

- [ ] **Step 3: Commit**

```bash
cd ~/github/quizhats/font-dm-sans-nerd-font
git add src
git commit -S -m "feat: vendor DM Sans variable sources (dm-fonts@4412393)"
```

---

### Task 3: Instancing script (variable → 18 statics)

New `scripts/instance.py`: pin opsz to **14**, wght to each of the 9 named instances, for both source files; write 18 statics to `build/static/`. Runs inside the pinned `python:3.12-slim` image (not the patcher image, which lacks fontTools).

**Files:**
- Create: `scripts/instance.py`
- Create (gitignored output): `build/static/*.ttf`

**Interfaces:**
- Consumes: `src/*.ttf` (Task 2).
- Produces: 18 static TTFs in `build/static/` (env `SRC_DIR`, `BUILD_DIR` overridable; defaults `src`, `build/static`). Each static has no `fvar` table (opsz+wght fully pinned) and a name-table family/subfamily reflecting its weight. This is the input `patch.sh` (Task 4) consumes. Runs via the pinned `python:3.12-slim` image with `fonttools==4.63.0`.

- [ ] **Step 1: Write `scripts/instance.py`**

```python
#!/usr/bin/env python3
"""Instance DM Sans variable fonts into 18 static named-weight TTFs.

For each source variable TTF, pin opsz to 14 (text optical size) and wght to
each distinct fvar named-instance value, producing one static per weight. Runs
inside a pinned python:3.12-slim image with fonttools installed.
"""
import os
from fontTools import ttLib
from fontTools.varLib.instancer import instantiateVariableFont

SRC_DIR = os.environ.get("SRC_DIR", "src")
BUILD_DIR = os.environ.get("BUILD_DIR", "build/static")

# Text optical size. The font's fvar opsz default is 9 (caption/min); we
# override to 14 as the general-purpose text pin (project decision).
OPSZ_PIN = 14


def weight_values(font):
    """Distinct wght values, one per fvar named instance (9 per file)."""
    vals, seen = [], set()
    for inst in font["fvar"].instances:
        wght = inst.coordinates.get("wght")
        if wght is None:
            continue
        key = round(wght)
        if key in seen:
            continue
        seen.add(key)
        vals.append(wght)
    return vals


def ps_name(font):
    n = font["name"].getDebugName(6)
    return n or font["name"].getDebugName(4) or "DMSans"


def strip_opsz_from_stat(font):
    """Drop the opsz AxisValues from STAT.

    DM Sans's STAT names every optical size (9pt, 14pt, ...) with non-elided
    AxisValue records. If they survive, fontTools' updateFontNames stamps the
    pinned opsz (e.g. "14pt") into the family/subfamily and the patcher then
    emits "DM Sans 14pt Nerd Font". Removing them keeps the family "DM Sans".
    """
    if "STAT" not in font:
        return
    stat = font["STAT"].table
    opsz_idx = {i for i, a in enumerate(stat.DesignAxisRecord.Axis)
                if a.AxisTag == "opsz"}
    if not opsz_idx or not stat.AxisValueArray:
        return
    kept = []
    for av in stat.AxisValueArray.AxisValue:
        if av.Format == 4:
            if {r.AxisIndex for r in av.AxisValueRecord} & opsz_idx:
                continue
        elif av.AxisIndex in opsz_idx:
            continue
        kept.append(av)
    stat.AxisValueArray.AxisValue = kept
    stat.AxisValueCount = len(kept)


def main():
    os.makedirs(BUILD_DIR, exist_ok=True)
    count = 0
    for src in sorted(os.listdir(SRC_DIR)):
        if not src.endswith(".ttf"):
            continue
        src_path = os.path.join(SRC_DIR, src)
        base = ttLib.TTFont(src_path)
        for wght in weight_values(base):
            f = ttLib.TTFont(src_path)
            # Remove the opsz optical-size names first, then instance both axes
            # with name updates: the name is built from wght alone, yielding a
            # clean "DM Sans <weight>" family with no "14pt" token.
            strip_opsz_from_stat(f)
            instantiateVariableFont(
                f, {"opsz": OPSZ_PIN, "wght": wght},
                inplace=True, updateFontNames=True,
            )
            out = os.path.join(BUILD_DIR, ps_name(f).replace(" ", "") + ".ttf")
            f.save(out)
            count += 1
            print("wrote", out)
    print(f"instanced {count} statics into {BUILD_DIR}")


if __name__ == "__main__":
    main()
```

- [ ] **Step 2: Run it in the patcher image and assert 18 clean statics (the test)**

```bash
cd ~/github/quizhats/font-dm-sans-nerd-font
FT='python:3.12-slim@sha256:423ed6ab25b1921a477529254bfeeabf5855151dc2c3141699a1bfc852199fbf'
rm -rf build/static && mkdir -p build/static
docker run --rm -v "$PWD:/w:Z" -w /w "$FT" \
  sh -c "pip install --quiet fonttools==4.63.0 && python3 scripts/instance.py"
n=$(find build/static -name '*.ttf' | wc -l | tr -d ' ')
echo "static count: $n"
test "$n" -eq 18 || { echo "FAIL expected 18 got $n"; exit 1; }
# assert each is static (no fvar), unique styles, and opsz baked to 14
docker run --rm -i -v "$PWD/build/static:/s:Z" "$FT" \
  sh -c "pip install --quiet fonttools==4.63.0 && python3 -" <<'PY'
import os
from fontTools import ttLib
fulls = []
for p in sorted(os.listdir("/s")):
    f = ttLib.TTFont(f"/s/{p}")
    assert "fvar" not in f, f"{p} still variable"
    fam = f["name"].getDebugName(16) or f["name"].getDebugName(1) or ""
    # family must stay clean "DM Sans ..." with NO optical-size token, else the
    # patcher produces "DMSansPt 14 Nerd Font" instead of "DM Sans Nerd Font".
    assert fam.startswith("DM Sans"), f"{p}: family {fam!r} does not start with 'DM Sans'"
    assert "14" not in fam and "pt" not in fam.lower(), f"{p}: opsz token leaked into family {fam!r}"
    fulls.append(f["name"].getDebugName(4))
assert len(set(fulls)) == 18, f"expected 18 unique styles, got {len(set(fulls))}"
print("OK: 18 unique static styles, clean 'DM Sans' family, none variable")
PY
```
Expected: `static count: 18`, then `OK: 18 unique static styles, none variable`. If the count is wrong, iterate on `weight_locations` (e.g. duplicate wght across opsz) until it passes. Note: the `-i` on the second `docker run` is required for the heredoc to reach `python3 -`.

- [ ] **Step 3: Commit**

```bash
cd ~/github/quizhats/font-dm-sans-nerd-font
git add scripts/instance.py
git commit -S -m "feat: add variable-to-static instancing step"
```

---

### Task 4: Patch script (Standard flavor, 18 patched TTFs)

`scripts/patch.sh`: instance (via Task 3) then run the patcher once over `build/static/`.

**Files:**
- Create: `scripts/patch.sh`
- Create (gitignored output): `out/*.ttf`

**Interfaces:**
- Consumes: `src/*.ttf`; invokes `scripts/instance.py`.
- Produces: 18 patched TTFs in `out/`, families containing `DM Sans Nerd Font`. `SRC_DIR`, `BUILD_DIR`, `OUT_DIR` overridable (defaults `src`, `build/static`, `out`).

- [ ] **Step 1: Write `scripts/patch.sh`**

```bash
#!/usr/bin/env bash
set -euo pipefail

# Instance DM Sans (variable) to static weights, then patch with Nerd Fonts
# glyphs. Standard flavor only, matching the single-form upstream font-dm-sans.
# Requires Docker.

# Pinned by digest for reproducibility and supply-chain integrity.
PATCHER_IMAGE="nerdfonts/patcher@sha256:5d7ffcb702a7c14eeda9b107f9dadd6d250dedf9d1f0993d966b4fd8337c47a6"
# fontTools runtime: the patcher image does NOT bundle fontTools.
FONTTOOLS_IMAGE="python:3.12-slim@sha256:423ed6ab25b1921a477529254bfeeabf5855151dc2c3141699a1bfc852199fbf"
SRC_DIR="${SRC_DIR:-$(pwd)/src}"
BUILD_DIR="${BUILD_DIR:-$(pwd)/build/static}"
OUT_DIR="${OUT_DIR:-$(pwd)/out}"

rm -rf "$BUILD_DIR" "$OUT_DIR"
mkdir -p "$BUILD_DIR" "$OUT_DIR"

# 1. Variable -> 18 statics via fontTools in a pinned python image.
#    Mount SRC_DIR/BUILD_DIR at fixed container paths and derive the env from
#    them, so SRC_DIR/BUILD_DIR overrides are honored (not hardcoded).
docker run --rm \
  -v "$SRC_DIR:/in:Z" \
  -v "$BUILD_DIR:/out:Z" \
  -v "$(pwd)/scripts:/scripts:Z" \
  -e SRC_DIR=/in -e BUILD_DIR=/out \
  "$FONTTOOLS_IMAGE" \
  sh -c "pip install --quiet fonttools==4.63.0 && python3 /scripts/instance.py"

# 2. Patch the statics (Standard flavor). --careful keeps existing glyphs.
docker run --rm \
  -v "$BUILD_DIR:/in:Z" \
  -v "$OUT_DIR:/out:Z" \
  "$PATCHER_IMAGE" --complete --careful

count="$(find "$OUT_DIR" -name '*.ttf' | wc -l | tr -d ' ')"
echo "Patched TTFs produced: $count"
```

- [ ] **Step 2: Make executable and run (the test)**

```bash
cd ~/github/quizhats/font-dm-sans-nerd-font
chmod +x scripts/patch.sh
./scripts/patch.sh
n=$(find out -name '*.ttf' | wc -l | tr -d ' ')
echo "patched: $n"
test "$n" -eq 18 || { echo "FAIL expected 18 got $n"; exit 1; }
ls out/
# assert the patched family is exactly "DM Sans Nerd Font" (no opsz token)
FT='python:3.12-slim@sha256:423ed6ab25b1921a477529254bfeeabf5855151dc2c3141699a1bfc852199fbf'
docker run --rm -i -v "$PWD/out:/o:Z" "$FT" \
  sh -c "pip install --quiet fonttools==4.63.0 && python3 -" <<'PY'
import os
from fontTools import ttLib
for p in sorted(os.listdir("/o")):
    n = ttLib.TTFont(f"/o/{p}")["name"]
    fam = n.getDebugName(16) or n.getDebugName(1) or ""
    assert fam == "DMSans Nerd Font", f"{p}: family {fam!r} != 'DMSans Nerd Font'"
print("OK: all 18 patched families are 'DMSans Nerd Font'")
PY
```
Expected: ends `Patched TTFs produced: 18`, `patched: 18`, `out/` lists `DMSansNerdFont-Regular.ttf`, `DMSansNerdFont-BoldItalic.ttf`, etc., and `OK: all 18 patched families are 'DMSans Nerd Font'`. **Record the exact filenames** — Task 8 (cask) needs them. (Family has no space after "DM" — the patcher's behavior, matching dm-mono's `DMMono Nerd Font`.)

- [ ] **Step 3: Commit**

```bash
cd ~/github/quizhats/font-dm-sans-nerd-font
git add scripts/patch.sh
git commit -S -m "feat: add patch script (instance + Standard-flavor patch)"
```

---

### Task 5: Verify script (assert 18 + Nerd Font family)

**Files:**
- Create: `scripts/verify.py`

**Interfaces:**
- Consumes: `out/*.ttf` (Task 4). Usage `python3 scripts/verify.py [out_dir]`.
- Produces: exit 0 + `OK` line on success, `AssertionError` on failure.

- [ ] **Step 1: Write `scripts/verify.py`**

```python
#!/usr/bin/env python3
"""Verify patched Nerd Font output: exactly 18 TTFs, each a Nerd Font family."""
import sys, glob, os
from fontTools.ttLib import TTFont

out_dir = sys.argv[1] if len(sys.argv) > 1 else "out"
ttfs = sorted(glob.glob(os.path.join(out_dir, "*.ttf")))

assert len(ttfs) == 18, f"expected 18 patched TTFs in {out_dir!r}, got {len(ttfs)}"

for path in ttfs:
    font = TTFont(path)
    family = font["name"].getDebugName(1) or ""
    assert "Nerd Font" in family, f"{path}: family {family!r} is missing 'Nerd Font'"

print(f"OK: {len(ttfs)} patched TTFs, all Nerd Font families")
```

- [ ] **Step 2: Run against `out/` (the test)**

```bash
cd ~/github/quizhats/font-dm-sans-nerd-font
FT='python:3.12-slim@sha256:423ed6ab25b1921a477529254bfeeabf5855151dc2c3141699a1bfc852199fbf'
docker run --rm -v "$PWD:/w:Z" -w /w "$FT" \
  sh -c "pip install --quiet fonttools==4.63.0 && python3 scripts/verify.py out"
```
Expected: `OK: 18 patched TTFs, all Nerd Font families`. (CI runs `verify.py` with runner-installed fonttools instead, per Task 7 - same pinned version.)

- [ ] **Step 3: Commit**

```bash
cd ~/github/quizhats/font-dm-sans-nerd-font
git add scripts/verify.py
git commit -S -m "feat: add verify script asserting 18 Nerd Font TTFs"
```

---

### Task 6: Package script (zip + loose TTFs + sha256)

**Files:**
- Create: `scripts/package.sh`
- Create (gitignored output): `dist/`

**Interfaces:**
- Consumes: `out/*.ttf` (Task 4). Usage `scripts/package.sh <version>`.
- Produces: `dist/DMSansNerdFont-v<version>.zip`, its `.sha256`, and loose TTFs.

- [ ] **Step 1: Write `scripts/package.sh`**

```bash
#!/usr/bin/env bash
set -euo pipefail

VERSION="${1:?usage: package.sh <version>   e.g. package.sh 1.0.0}"
OUT_DIR="${OUT_DIR:-$(pwd)/out}"
DIST_DIR="${DIST_DIR:-$(pwd)/dist}"
ZIP_NAME="DMSansNerdFont-v${VERSION}.zip"

rm -rf "$DIST_DIR"
mkdir -p "$DIST_DIR"

# Loose TTFs as convenience assets.
cp "$OUT_DIR"/*.ttf "$DIST_DIR"/

# Single combined zip of all patched TTFs.
( cd "$OUT_DIR" && zip -q -r "$DIST_DIR/$ZIP_NAME" . -i '*.ttf' )

# Checksum (shasum is present on macOS and the GitHub ubuntu runner).
( cd "$DIST_DIR" && shasum -a 256 "$ZIP_NAME" > "$ZIP_NAME.sha256" )

echo "Packaged $ZIP_NAME"
cat "$DIST_DIR/$ZIP_NAME.sha256"
```

- [ ] **Step 2: Make executable and run (the test)**

```bash
cd ~/github/quizhats/font-dm-sans-nerd-font
chmod +x scripts/package.sh
./scripts/package.sh 0.0.1
test -f dist/DMSansNerdFont-v0.0.1.zip || { echo "FAIL no zip"; exit 1; }
test -f dist/DMSansNerdFont-v0.0.1.zip.sha256 || { echo "FAIL no sha256"; exit 1; }
n=$(find dist -name '*.ttf' | wc -l | tr -d ' ')
test "$n" -eq 18 || { echo "FAIL expected 18 loose ttf got $n"; exit 1; }
echo "package OK"
```
Expected: prints the sha256 line and `package OK`.

- [ ] **Step 3: Commit**

```bash
cd ~/github/quizhats/font-dm-sans-nerd-font
git add scripts/package.sh
git commit -S -m "feat: add package script (zip + sha256)"
```

---

### Task 7: CI and release workflows

Adapt the sibling workflows; the only functional change is that `patch.sh` now also instances (already self-contained), so the workflow steps match the sibling except the fonttools install stays and paths are unchanged.

**Files:**
- Create: `.github/workflows/ci.yml`, `.github/workflows/release.yml`

**Interfaces:**
- Consumes: `scripts/patch.sh`, `scripts/verify.py`, `scripts/package.sh`.
- Produces: PR/push smoke test; `v*` tag → attested Release.

- [ ] **Step 1: Write `.github/workflows/ci.yml`**

```yaml
name: ci

on:
  pull_request:
  push:
    branches: [main]

jobs:
  patch-smoke-test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@9c091bb21b7c1c1d1991bb908d89e4e9dddfe3e0 # v7.0.0

      - name: Patch fonts
        run: ./scripts/patch.sh

      - name: Verify patched output
        run: |
          python3 -m pip install --quiet fonttools==4.63.0
          python3 scripts/verify.py out
```

- [ ] **Step 2: Write `.github/workflows/release.yml`**

```yaml
name: release

on:
  push:
    tags: ['v*']

permissions:
  contents: read

jobs:
  build-release:
    runs-on: ubuntu-latest
    permissions:
      contents: write       # create the GitHub Release
      id-token: write       # OIDC token for provenance attestation
      attestations: write   # write the build provenance attestation
    steps:
      - uses: actions/checkout@9c091bb21b7c1c1d1991bb908d89e4e9dddfe3e0 # v7.0.0

      - id: version
        run: echo "version=${GITHUB_REF_NAME#v}" >> "$GITHUB_OUTPUT"

      - name: Patch fonts
        run: ./scripts/patch.sh

      - name: Verify patched output
        run: |
          python3 -m pip install --quiet fonttools==4.63.0
          python3 scripts/verify.py out

      - name: Package
        env:
          VERSION: ${{ steps.version.outputs.version }}
        run: ./scripts/package.sh "$VERSION"

      - name: Attest build provenance
        uses: actions/attest-build-provenance@a2bbfa25375fe432b6a289bc6b6cd05ecd0c4c32 # v4.1.0
        with:
          subject-path: |
            dist/*.zip
            dist/*.ttf

      - name: Create GitHub Release
        uses: softprops/action-gh-release@718ea10b132b3b2eba29c1007bb80653f286566b # v3.0.1
        with:
          files: |
            dist/*.zip
            dist/*.sha256
            dist/*.ttf
```

- [ ] **Step 3: Lint the YAML locally (the test)**

```bash
cd ~/github/quizhats/font-dm-sans-nerd-font
python3 -c "import yaml,glob;[yaml.safe_load(open(f)) for f in glob.glob('.github/workflows/*.yml')];print('workflows parse OK')"
```
Expected: `workflows parse OK`. (If `pyyaml` is absent, `pip install --quiet pyyaml` first.)

- [ ] **Step 4: Commit**

```bash
cd ~/github/quizhats/font-dm-sans-nerd-font
git add .github/workflows
git commit -S -m "ci: add patch smoke test and attested release workflows"
```

---

### Task 8: Homebrew cask reference

Fill the 18 `font` stanzas from the real `out/` filenames produced in Task 4.

**Files:**
- Create: `Casks/font-dm-sans-nerd-font.rb`

**Interfaces:**
- Consumes: exact filenames from `out/` (Task 4).
- Produces: reference cask (placeholder version/sha256, 18 stanzas).

- [ ] **Step 1: Generate the stanza list from real output**

```bash
cd ~/github/quizhats/font-dm-sans-nerd-font
( cd out && ls -1 *.ttf | sort | sed 's/^/  font "/; s/$/"/' )
```
Copy the printed lines into Step 2 in place of the placeholder block. (Do not hand-invent filenames.)

- [ ] **Step 2: Write `Casks/font-dm-sans-nerd-font.rb`**

```ruby
cask "font-dm-sans-nerd-font" do
  version "0.0.0"
  sha256 "0000000000000000000000000000000000000000000000000000000000000000"

  url "https://github.com/quizhats/font-dm-sans-nerd-font/releases/download/v#{version}/DMSansNerdFont-v#{version}.zip"
  name "DM Sans Nerd Font"
  desc "DM Sans patched with Nerd Fonts glyphs"
  homepage "https://github.com/quizhats/font-dm-sans-nerd-font"

  livecheck do
    url :url
    strategy :github_latest
  end

  # Standard flavor, all 9 named weights x roman/italic (18 files).
  # Generated from `ls out/*.ttf` after a real build (Task 8 Step 1).
  # <PASTE the 18 `font "..."` lines here>
end
```

- [ ] **Step 3: Validate stanza count (the test)**

```bash
cd ~/github/quizhats/font-dm-sans-nerd-font
n=$(grep -c '^\s*font "' Casks/font-dm-sans-nerd-font.rb)
echo "stanzas: $n"
test "$n" -eq 18 || { echo "FAIL expected 18 stanzas got $n"; exit 1; }
# every stanza names a file that actually exists in out/
grep -oE 'font "([^"]+)"' Casks/font-dm-sans-nerd-font.rb | sed -E 's/font "([^"]+)"/\1/' \
  | while read -r fn; do test -f "out/$fn" || { echo "MISSING out/$fn"; exit 1; }; done
echo "cask OK"
```
Expected: `stanzas: 18`, `cask OK`. If `ruby` is available, also run `ruby -c Casks/font-dm-sans-nerd-font.rb` (expect `Syntax OK`).

- [ ] **Step 4: Commit**

```bash
cd ~/github/quizhats/font-dm-sans-nerd-font
git add Casks/font-dm-sans-nerd-font.rb
git commit -S -m "feat: add reference Homebrew cask (18 stanzas)"
```

---

### Task 9: README and final consistency pass

**Files:**
- Create: `README.md`

**Interfaces:**
- Produces: install / build / releasing / license docs matching the single-flavor design.

- [ ] **Step 1: Write `README.md`**

```markdown
# DM Sans Nerd Font

[DM Sans](https://fonts.google.com/specimen/DM+Sans) patched with
[Nerd Fonts](https://www.nerdfonts.com/) glyphs (icons from Font Awesome,
Devicons, Powerline, Octicons, and more).

Tracks the upstream `font-dm-sans` cask: a single proportional form across all
9 named weights (Thin through Black), roman and italic. DM Sans ships as a
variable font, so this build instances those weights to statics before patching
(the Nerd Fonts patcher requires static fonts).

## Install (Homebrew)

```sh
brew tap quizhats/fonts
brew install --cask font-dm-sans-nerd-font
```

## Install (manual)

Download the latest `DMSansNerdFont-v*.zip` from
[Releases](https://github.com/quizhats/font-dm-sans-nerd-font/releases),
unzip, and install the TTFs.

## Build it yourself

Requires Docker.

```sh
./scripts/patch.sh                 # -> out/*.ttf (18 files)
./scripts/package.sh 1.0.0         # -> dist/ zip + sha256
```

`patch.sh` instances the two variable source files into 18 static weights
(fontTools, run inside a pinned `python:3.12-slim` image), then patches them
with the pinned `nerdfonts/patcher` image. Docker is the only local dependency.

## Releasing

Push a semver `vX.Y.Z` tag. CI instances, patches, packages, creates the GitHub
Release, and attaches a signed build-provenance attestation. The
`quizhats/homebrew-fonts` tap watches this repo's releases and updates its own
cask (verifying the attestation first), so this repo needs no cross-repo
credentials.

## License

Fonts: SIL Open Font License 1.1 (see `src/OFL.txt`). DM Sans is a trademark of
its respective owners; the patched build is renamed "DM Sans Nerd Font" per the
OFL Reserved Font Name clause. Build scripts: MIT (see `LICENSE`).
```

- [ ] **Step 2: Final repo-wide consistency check (the test)**

```bash
cd ~/github/quizhats/font-dm-sans-nerd-font
# no leftover sibling references anywhere tracked
git grep -n -e 'dm-mono' -e 'DM Mono' -e 'DMMono' -- . ':!docs/superpowers/*' && { echo "FAIL stale refs"; exit 1; } || echo "no stale refs"
# count claims agree
grep -q '18' README.md && echo "README count OK"
```
Expected: `no stale refs`, `README count OK`.

- [ ] **Step 3: Commit**

```bash
cd ~/github/quizhats/font-dm-sans-nerd-font
git add README.md
git commit -S -m "docs: add README"
```

---

## Final gate (before any GitHub action)

After Task 9, run the full pipeline end-to-end once more and confirm green, then STOP and show ryan:

```bash
cd ~/github/quizhats/font-dm-sans-nerd-font
./scripts/patch.sh \
  && docker run --rm -v "$PWD:/w:Z" -w /w \
       'python:3.12-slim@sha256:423ed6ab25b1921a477529254bfeeabf5855151dc2c3141699a1bfc852199fbf' \
       sh -c "pip install --quiet fonttools==4.63.0 && python3 scripts/verify.py out" \
  && ./scripts/package.sh 0.0.1 \
  && echo "FULL BUILD GREEN"
```

Do NOT `gh repo create` or `git push`. Per the handoff, ryan confirms the local build and the plan before anything goes to GitHub.
```
