#!/usr/bin/env bash
# f2sc set-up: fetch cadmpeg beside this repository, build the decoder, and remember where
# the SolidCraft CLI is. Written for macOS; works on Linux too. Run it again to update.
#
#   ./setup.sh [--cadmpeg mine|upstream|main|v10|prerelease] [--solidcraft PATH]
#
#   --cadmpeg mine        (default) f2sc's tested cadmpeg: fork commit 16992b683f (branch w4/c1-c4-c7-local),
#                         upstream cadmpeg main 30189cb42b plus wave-4 changes C1 (a stored ring of coincident
#                         curves read when an Extrude's transition is compared with its rings), C4 (a
#                         face-point Hole placed at its point record) and C7 (a tracked replacement that
#                         another stored ring names is dropped); upstream PRs pending. The last cadmpeg the converter was measured on (MANAGER.md, waves). Decoder
#                         built with default features (CADIR v11).
#             upstream    plain upstream cadmpeg main, whatever it is today (untested; the converter may
#                         lose features to upstream changes until it is re-measured)
#             main        same as upstream (kept for old scripts)
#             v10         RETIRED 23 Dec 2026: the last CADIR v10 line (fork branch f2sc/v10, 30 Nov),
#                         kept only to reproduce old results; no longer maintained
#             prerelease  RETIRED: the 28/29 Nov build (fork f2sc/prerelease)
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
    --cadmpeg) flavour="${2:?--cadmpeg needs mine, upstream, main, v10 or prerelease}"; shift 2 ;;
    --solidcraft) cli="${2:?--solidcraft needs a path}"; shift 2 ;;
    -h|--help) awk 'NR > 1 && /^#/ { sub(/^# ?/, ""); print; next } NR > 1 { exit }' "$0"; exit 0 ;;
    *) echo "setup: unknown option $1 (see ./setup.sh --help)" >&2; exit 2 ;;
  esac
done
case "$flavour" in
  mine) remote=fork; ref=16992b683fa0dfbf45cedef557c53c5485aedd11; build=v11 ;;
  upstream|main) flavour=upstream; remote=origin; ref=main; build=v11 ;;
  v10) remote=fork; ref=f2sc/v10; build=v10; echo "setup: note: the v10 line is retired (23 Dec 2026) and no longer maintained" >&2 ;;
  prerelease) remote=fork; ref=f2sc/prerelease; build=v10; echo "setup: note: prerelease is retired" >&2 ;;
  *) echo "setup: --cadmpeg must be mine, upstream, main, v10 or prerelease" >&2; exit 2 ;;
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
if [ "$build" = v10 ]; then
  (cd "$HERE/decoder" && cargo build --release --features wire-omitted)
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
