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

Releases are automated with
[release-please](https://github.com/googleapis/release-please). Merging Conventional
Commits into `main` maintains a release PR; merging that PR tags the version and, in
the same run, instances, patches, packages, attaches a signed build-provenance
attestation, and uploads the assets to the GitHub Release. The
`quizhats/homebrew-fonts` tap watches this repo's releases and updates its own cask
(verifying the attestation first), so this repo needs no cross-repo credentials.

## License

Fonts: SIL Open Font License 1.1 (see `src/OFL.txt`). DM Sans is a trademark of
its respective owners; the patched build is renamed (the patcher emits the family
"DMSans Nerd Font") per the OFL Reserved Font Name clause. Build scripts: MIT (see
`LICENSE`).
