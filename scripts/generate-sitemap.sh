#!/usr/bin/env bash
# Reuse the publishing implementation: preserve each page's real modification date.
set -euo pipefail
repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
python3 - "$repo_root" <<'PY'
import importlib.util
from pathlib import Path
import sys
site = Path(sys.argv[1])
spec = importlib.util.spec_from_file_location('prepare_pages', site / 'scripts/prepare-pages.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
module.update_sitemap(site, site, [])
print('Sitemap updated with per-page modification dates; deployment also runs this automatically.')
PY
