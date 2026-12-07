#!/usr/bin/env python3
"""Regenerate embed.html from index.html (embed.js is a static loader). Called by the daily cron.

Self-contained: imports _gen_embeds.py from this script's own directory, so it works from any
checkout location (the old /home/user/workspace/dashboards-2026-07 helper path no longer exists).
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from _gen_embeds import generate_embed  # noqa: E402

generate_embed(HERE, 'pa-erp-scorecard', 'https://partnerawesome-llc.github.io/erp-partner-scorecard/')
print('Regenerated embed.html for pa-erp-scorecard (embed.js unchanged)')
