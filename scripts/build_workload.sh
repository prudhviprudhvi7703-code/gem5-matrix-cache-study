#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
CC="${CC:-gcc}"
mkdir -p "$ROOT/bin"

"$CC" \
  -O2 \
  -fno-tree-vectorize \
  -static \
  -Wall -Wextra -Werror \
  -o "$ROOT/bin/matrix" \
  "$ROOT/src/matrix.c"

"$CC" --version | head -n 1
file "$ROOT/bin/matrix"
sha256sum "$ROOT/bin/matrix"
python3 "$ROOT/scripts/write_build_manifest.py" --compiler "$CC"
