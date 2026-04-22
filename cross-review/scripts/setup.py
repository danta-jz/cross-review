#!/usr/bin/env python3
"""
Cross Review Setup Script
Creates or updates ~/.cross-review-config.json via command-line arguments.
Designed to be called by AI agents (non-interactive).

Usage:
  python3 setup.py --current-model claude --add-model gpt --api-key "sk-..."
  python3 setup.py --current-model gpt --add-model claude --api-key "sk-ant-..." --add-model deepseek --api-key "sk-..." --base-url "https://api.deepseek.com/v1"
  python3 setup.py --show  # Show current config summary
"""

import argparse
import json
import os
import stat
import sys
from pathlib import Path

CONFIG_PATH = Path.home() / ".cross-review-config.json"

# Default base URLs and models for known providers
PROVIDER_DEFAULTS = {
    "gpt": {"base_url": "https://api.openai.com/v1", "model": "gpt-5.4"},
    "claude": {"model": "claude-sonnet-4-20250514"},
    "gemini": {"model": "gemini-2.5-pro"},
    "deepseek": {"base_url": "https://api.deepseek.com/v1", "model": "deepseek-chat"},
    "glm": {"base_url": "https://open.bigmodel.cn/api/paas/v4", "model": "glm-5.1"},
    "qwen": {"base_url": "https://dashscope.aliyuncs.com/compatible-mode/v1", "model": "qwen-max"},
    "kimi": {"base_url": "https://api.moonshot.cn/v1", "model": "kimi-k2.6"},
    "minimax": {"base_url": "https://api.minimax.chat/v1", "model": "MiniMax-M2.7"},
}


def load_existing():
    if CONFIG_PATH.exists():
        return json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    return {"models": {}}


def save_config(config):
    CONFIG_PATH.write_text(json.dumps(config, ensure_ascii=False, indent=2), encoding="utf-8")
    # Set file permissions to owner-only (chmod 600)
    os.chmod(CONFIG_PATH, stat.S_IRUSR | stat.S_IWUSR)
    print(f"Config saved to {CONFIG_PATH} (permissions: 600)")


def show_config():
    if not CONFIG_PATH.exists():
        print("No config file found.")
        return
    config = load_existing()
    current = config.get("current_model", "not set")
    mode = config.get("default_mode", "not set")
    models = config.get("models", {})
    print(f"Current model: {current}")
    print(f"Default mode:  {mode}")
    print(f"Configured models ({len(models)}):")
    for name, cfg in models.items():
        has_key = "✓" if cfg.get("api_key") else "✗"
        model = cfg.get("model", "default")
        marker = " ← current" if name == current else ""
        print(f"  {name}: {model} (key: {has_key}){marker}")


def main():
    parser = argparse.ArgumentParser(description="Cross Review Setup")
    parser.add_argument("--current-model", help="Set the current AI product (claude/gpt/etc.)")
    parser.add_argument("--add-model", action="append", dest="add_models",
                        help="Add a model (can be repeated)")
    parser.add_argument("--api-key", action="append", dest="api_keys",
                        help="API key for the preceding --add-model")
    parser.add_argument("--base-url", action="append", dest="base_urls",
                        help="Base URL for the preceding --add-model (optional)")
    parser.add_argument("--model-name", action="append", dest="model_names",
                        help="Model name for the preceding --add-model (optional)")
    parser.add_argument("--wire-api", action="append", dest="wire_apis",
                        help="Wire API type for the preceding --add-model (optional)")
    parser.add_argument("--default-mode", choices=["quick", "full"],
                        help="Set default review mode")
    parser.add_argument("--show", action="store_true", help="Show current config")
    args = parser.parse_args()

    if args.show:
        show_config()
        return

    if not args.current_model and not args.add_models:
        parser.print_help()
        return

    config = load_existing()

    if args.current_model:
        config["current_model"] = args.current_model

    if args.default_mode:
        config["default_mode"] = args.default_mode

    if args.add_models:
        if not args.api_keys or len(args.api_keys) < len(args.add_models):
            print("Error: each --add-model needs a corresponding --api-key", file=sys.stderr)
            sys.exit(1)

        for i, model_id in enumerate(args.add_models):
            model_cfg = {}

            # Start with provider defaults
            if model_id in PROVIDER_DEFAULTS:
                model_cfg.update(PROVIDER_DEFAULTS[model_id])

            # Apply user overrides
            model_cfg["api_key"] = args.api_keys[i]

            if args.base_urls and i < len(args.base_urls) and args.base_urls[i]:
                model_cfg["base_url"] = args.base_urls[i]

            if args.model_names and i < len(args.model_names) and args.model_names[i]:
                model_cfg["model"] = args.model_names[i]

            if args.wire_apis and i < len(args.wire_apis) and args.wire_apis[i]:
                model_cfg["wire_api"] = args.wire_apis[i]

            config.setdefault("models", {})[model_id] = model_cfg
            print(f"Added model: {model_id} ({model_cfg.get('model', 'default')})")

    # Set reviewer_priority if not already set
    if "reviewer_priority" not in config:
        all_models = list(config.get("models", {}).keys())
        config["reviewer_priority"] = all_models

    save_config(config)


if __name__ == "__main__":
    main()
