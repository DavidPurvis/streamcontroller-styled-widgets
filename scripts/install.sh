#!/usr/bin/env bash
set -euo pipefail

project_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
destination="${HOME}/.var/app/com.core447.StreamController/data/plugins/com_davidp_StyledWidgets"

mkdir -p "$destination"
rsync -a --delete \
  --exclude '.git/' \
  --exclude '.pytest_cache/' \
  --exclude '.ruff_cache/' \
  --exclude '__pycache__/' \
  --exclude '*.pyc' \
  --exclude '*.egg-info/' \
  --exclude '.venv/' \
  --exclude 'tests/' \
  "$project_dir/" "$destination/"

echo "Installed Styled Widgets to $destination"
