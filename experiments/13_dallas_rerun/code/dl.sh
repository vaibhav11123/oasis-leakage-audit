#!/usr/bin/env bash
# Download one ds004856 key into $DALLAS/nii under the flat name the run uses.
# Skips a file that is already present and never leaves a partial behind.
set -u
k="$1"
f="$DALLAS/nii/$(echo "$k" | sed 's#ds004856/##; s#/#_#g')"
[ -s "$f" ] && exit 0
curl -sS --retry 3 --max-time 300 -o "$f.part" "${S3BASE:-https://s3.amazonaws.com/openneuro.org}/$k" && mv "$f.part" "$f"
