#!/usr/bin/env bash
# Download and extract the OASIS-1 cross-sectional release (12 discs, ~1.4 GB each),
# keeping only the RAW individual acquisitions mpr-1..mpr-4 (the averages are not extracted).
# Each tarball's sha256 is appended to out/inputs.sha256 before the tarball is deleted.
# Resumable: a disc with raw/.done<i> is skipped; a truncated tarball is re-fetched.
set -euo pipefail
RUN_DIR="${1:?usage: fetch.sh RUN_DIR}"
mkdir -p "$RUN_DIR/discs" "$RUN_DIR/raw" "$RUN_DIR/out"
BASE=https://download.nrg.wustl.edu/data
for i in $(seq 1 12); do
  [ -f "$RUN_DIR/raw/.done$i" ] && { echo "disc$i already extracted"; continue; }
  f="$RUN_DIR/discs/oasis_cross-sectional_disc$i.tar.gz"
  if [ -s "$f" ] && ! gzip -t "$f" 2>/dev/null; then rm -f "$f"; fi
  if [ ! -s "$f" ]; then
    curl -sS -o "$f" -w "disc$i http=%{http_code} bytes=%{size_download}\n" "$BASE/oasis_cross-sectional_disc$i.tar.gz"
  fi
  ( cd "$RUN_DIR/discs" && sha256sum "oasis_cross-sectional_disc$i.tar.gz" ) >> "$RUN_DIR/out/inputs.sha256"
  tar xzf "$f" -C "$RUN_DIR/raw" --wildcards '*/RAW/*_mpr-[1-4]_anon.img' '*/RAW/*_mpr-[1-4]_anon.hdr'
  rm -f "$f"; touch "$RUN_DIR/raw/.done$i"
  echo "disc$i extracted; volumes so far $(find "$RUN_DIR/raw" -name '*_mpr-[1-4]_anon.img' | wc -l)"
done
find "$RUN_DIR/raw" -name '*_mpr-[1-4]_anon.img' | wc -l
