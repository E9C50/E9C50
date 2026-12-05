#!/usr/bin/env python3
"""Switch E9C50's active root README.md between all 4 themes and toggle modules.

Examples:
  python3 scripts/switch_theme.py --theme cosmic-holo
  python3 scripts/switch_theme.py --theme retro-arcade --exclude contrib3d,guestbook
  python3 scripts/switch_theme.py --list
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from fetch_data import build_profile_context
from generate_profile import (
    ALL_MODULES,
    ROOT,
    build_readme_markdown,
    load_active_config,
    save_active_config,
)
from theme_config import THEME_ORDER, THEMES


def main() -> None:
    parser = argparse.ArgumentParser(description="Switch active GitHub Profile README theme & modules.")
    parser.add_argument("--theme", choices=THEME_ORDER, help="Target theme id")
    parser.add_argument(
        "--modules",
        help=f"Comma-separated modules to include (choices: {','.join(ALL_MODULES)})",
    )
    parser.add_argument(
        "--exclude",
        help="Comma-separated modules to exclude from the default full set",
    )
    parser.add_argument("--list", action="store_true", help="List available themes and active config")
    args = parser.parse_args()

    cfg = load_active_config()

    if args.list or (not args.theme and not args.modules and not args.exclude):
        print("Available themes:")
        for tid in THEME_ORDER:
            mark = " (ACTIVE)" if tid == cfg.get("theme") else ""
            print(f"  - {tid:15s} : {THEMES[tid]['name_zh']}{mark}")
        print(f"Active modules: {', '.join(cfg.get('modules', ALL_MODULES))}")
        return

    if args.theme:
        cfg["theme"] = args.theme

    if args.modules:
        chosen = [m.strip() for m in args.modules.split(",") if m.strip() in ALL_MODULES]
        if not chosen:
            raise SystemExit(f"No valid modules provided. Valid choices: {', '.join(ALL_MODULES)}")
        cfg["modules"] = chosen
    elif args.exclude:
        excl = {m.strip() for m in args.exclude.split(",") if m.strip()}
        cfg["modules"] = [m for m in ALL_MODULES if m not in excl]

    save_active_config(cfg)
    ctx = build_profile_context(offline=True)
    md = build_readme_markdown(cfg["theme"], ctx, cfg["modules"], asset_prefix="./assets")
    (ROOT / "README.md").write_text(md, encoding="utf-8")
    print(f"[ok] Switched README.md -> theme={cfg['theme']} ({THEMES[cfg['theme']]['name_zh']})")
    print(f"[ok] Enabled modules -> {', '.join(cfg['modules'])}")


if __name__ == "__main__":
    main()
