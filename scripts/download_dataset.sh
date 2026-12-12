#!/usr/bin/env bash
# Fetch the upstream export without overwriting existing extracted files.
set -euo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")/.."
mkdir -p data/downloads data/raw/iu_xray
archive=data/downloads/iu_xray.zip

if [[ ! -f "$archive" ]]; then
  if ! curl --fail --location --retry 3 \
    --output "${archive}.part" \
    "https://www.kaggle.com/api/v1/datasets/download/raddar/chest-xrays-indiana-university"; then
    echo "Download failed. Use the Kaggle dataset page, then save the ZIP as $archive." >&2
    echo "https://www.kaggle.com/datasets/raddar/chest-xrays-indiana-university" >&2
    exit 1
  fi
  mv "${archive}.part" "$archive"
fi

unzip -qn "$archive" -d data/raw/iu_xray
# The Kaggle ZIP stores PNGs under images/images_normalized/. The frozen eval v4 bank (and run_eval_v4.py) reads
# data/raw/iu_xray/images/<file>.png, so move them up one level (never overwriting an existing file).
nested=data/raw/iu_xray/images/images_normalized
if [[ -d "$nested" ]]; then
  find "$nested" -maxdepth 1 -name '*.png' -exec mv -n {} data/raw/iu_xray/images/ \;
  rmdir "$nested" 2>/dev/null || echo "Note: $nested still has files that already exist one level up." >&2
fi
python3 scripts/verify_dataset.py
echo "Dataset verified. Next: run the README's radarena prepare command."
