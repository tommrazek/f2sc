#!/usr/bin/env bash
# f2sc set-up: fetch cadmpeg beside this repository, build the decoder, and remember where
# the SolidCraft CLI is. Written for macOS; works on Linux too. Run it again to update.
#
#   ./setup.sh [--cadmpeg mine|prerelease|upstream|main] [--solidcraft PATH]
#
#   --cadmpeg mine        (default) f2sc's own cadmpeg line (fork branch f2sc/v10): the last upstream
#                         with the CADIR v10 design model (30 Nov) plus all of the converter's cadmpeg
#                         fixes. f2sc maintains it separately since upstream removed v10 (#2781/#2787)
#             prerelease  the 28/29 Nov build (fork f2sc/prerelease), kept for comparison
#             upstream    plain upstream cadmpeg main, decoder built --no-default-features (no v10
#                         arenas); the converter detects such decodes and rebuilds the v10 records
#                         from CADIR v11 (path B, the "v11" decoder flavour, V11-PORT.md)
#             main        same as upstream (kept for old scripts)
#   --solidcraft PATH     the solidcraft-cli to use for --check and --build (default: the path
#                         saved before, else on macOS /Applications/SolidCraft.app/Contents/MacOS/solidcraft-cli)
set -euo pipefail

UPSTREAM=https://github.com/cadmpeg/cadmpeg
FORK=https://github.com/tommrazek/cadmpeg
HERE="$(cd "$(dirname "$0")" && pwd)"
CADMPEG="$(dirname "$HERE")/cadmpeg"

flavour=mine
saved=$(sed -n 's/^solidcraft_cli=//p' "$HERE/f2sc.conf" 2>/dev/null || true)
if [ -n "$saved" ]; then
  cli=$saved  # a re-run keeps the path saved before
elif [ "$(uname)" = Darwin ]; then
  cli=/Applications/SolidCraft.app/Contents/MacOS/solidcraft-cli
else
  cli=$(command -v solidcraft-cli || true)
fi
while [ $# -gt 0 ]; do
  case "$1" in
    --cadmpeg) flavour="${2:?--cadmpeg needs mine, prerelease, upstream or main}"; shift 2 ;;
    --solidcraft) cli="${2:?--solidcraft needs a path}"; shift 2 ;;
    -h|--help) awk 'NR > 1 && /^#/ { sub(/^# ?/, ""); print; next } NR > 1 { exit }' "$0"; exit 0 ;;
    *) echo "setup: unknown option $1 (see ./setup.sh --help)" >&2; exit 2 ;;
  esac
done
case "$flavour" in
  mine) remote=fork; ref=f2sc/v10 ;;
  prerelease) remote=fork; ref=f2sc/prerelease ;;
  upstream|main) flavour=upstream; remote=origin; ref=main ;;
  *) echo "setup: --cadmpeg must be mine, prerelease, upstream or main" >&2; exit 2 ;;
esac

say() { printf '\n== %s\n' "$*"; }
need() { command -v "$1" >/dev/null || { echo "setup: $1 is missing. $2" >&2; exit 1; }; }

say "Checking the tools"
if [ "$(uname)" = Darwin ] && ! xcode-select -p >/dev/null 2>&1; then
  echo "setup: the Xcode command line tools are missing. Run: xcode-select --install, then run this again." >&2
  exit 1
fi
need git "macOS: xcode-select --install"
need python3 "macOS: xcode-select --install, or python.org"
python3 -c 'import sys; sys.exit(sys.version_info < (3, 10))' \
  || { echo "setup: Python 3.10 or newer is needed (found $(python3 --version))." >&2; exit 1; }
[ -f "$HOME/.cargo/env" ] && . "$HOME/.cargo/env"
need cargo "Install Rust from https://rustup.rs (one command), open a new terminal, and run this again."

say "Fetching cadmpeg ($flavour: $remote/$ref) into $CADMPEG"
if [ ! -d "$CADMPEG/.git" ]; then
  git clone "$UPSTREAM" "$CADMPEG"
fi
git -C "$CADMPEG" remote get-url fork >/dev/null 2>&1 || git -C "$CADMPEG" remote add fork "$FORK"
if [ -n "$(git -C "$CADMPEG" status --porcelain --untracked-files=no)" ]; then
  echo "setup: $CADMPEG has local changes; commit or stash them first." >&2
  exit 1
fi
git -C "$CADMPEG" fetch "$remote" "$ref"
git -C "$CADMPEG" checkout -q --detach FETCH_HEAD
echo "cadmpeg is at $(git -C "$CADMPEG" log -1 --format='%h %cs %s')"

say "Building the decoder (the first build takes a few minutes)"
if [ "$flavour" = upstream ]; then
  (cd "$HERE/decoder" && cargo build --release --no-default-features)
else
  (cd "$HERE/decoder" && cargo build --release)
fi
mkdir -p "$HERE/bin"
cp "$HERE/decoder/target/release/f3d2sc-decode" "$HERE/bin/"
"$HERE/bin/f3d2sc-decode" --version

say "SolidCraft CLI"
if [ -n "$cli" ] && [ -x "$cli" ]; then
  printf 'solidcraft_cli=%s\n' "$cli" > "$HERE/f2sc.conf"
  echo "Saved $cli in f2sc.conf: --check and --build use it when given no path."
  "$cli" --version 2>/dev/null || true
else
  rm -f "$HERE/f2sc.conf"
  echo "No solidcraft-cli at '${cli:-?}'. The converter works without it; to use --check or --build,"
  echo "install SolidCraft and run ./setup.sh --solidcraft /path/to/solidcraft-cli (or give the path to --check)."
fi

say "Done"
echo "Try:  python3 f3d2sc.py benchmarks/steel_test_articles.f3d -o out/steel.solidcraft.json --check"
