#!/usr/bin/env python3
"""
Cross Review Reviewer Script
Calls an external AI model to review proposals from different perspectives.
Used in multi-model mode. Single-model mode does not use this script.

Usage:
  python3 reviewer.py --perspective user --prompt-file /tmp/prompt.txt
  python3 reviewer.py --perspective system --prompt "inline prompt text"
  python3 reviewer.py --list-models
"""

import argparse
import json
import os
import sys
import ssl
import threading
from pathlib import Path

CONFIG_PATH = Path.home() / ".cross-review-config.json"
PERSPECTIVES_PATH = Path(__file__).parent.parent / "references" / "perspectives.md"


def load_config():
    """Load config from file, with env var overrides for API keys.
    Checks current directory first, then home directory."""
    # Project-level config takes priority
    project_config = Path.cwd() / ".cross-review-config.json"
    if project_config.exists():
        config_path = project_config
    elif CONFIG_PATH.exists():
        config_path = CONFIG_PATH
    else:
        print(json.dumps({
            "error": True,
            "code": "config_not_found",
            "message": f"Config file not found: {CONFIG_PATH}. "
                       "Please create it or run the setup script."
        }, ensure_ascii=False))
        sys.exit(2)

    with open(config_path) as f:
        config = json.load(f)

    # Allow env var overrides for API keys: CROSS_REVIEW_{MODEL}_KEY
    for model_name, model_cfg in config.get("models", {}).items():
        env_key = f"CROSS_REVIEW_{model_name.upper()}_KEY"
        env_val = os.environ.get(env_key)
        if env_val:
            model_cfg["api_key"] = env_val

    return config


def select_reviewer_model(config):
    """Pick the first available model that is not the current model."""
    current = config.get("current_model", "")
    priority = config.get("reviewer_priority", list(config.get("models", {}).keys()))
    models = config.get("models", {})

    for model_name in priority:
        if model_name == current:
            continue
        model_cfg = models.get(model_name, {})
        if model_cfg.get("api_key"):
            return model_name, model_cfg

    return None, None


def load_system_prompt(perspective):
    """Load the system prompt for a given perspective from perspectives.md."""
    if not PERSPECTIVES_PATH.exists():
        print(json.dumps({
            "error": True,
            "code": "perspectives_not_found",
            "message": f"perspectives.md not found: {PERSPECTIVES_PATH}"
        }, ensure_ascii=False))
        sys.exit(1)

    content = PERSPECTIVES_PATH.read_text(encoding="utf-8")
    sections = {}
    current_key = None
    current_lines = []

    for line in content.split("\n"):
        if line.startswith("## "):
            if current_key:
                sections[current_key] = "\n".join(current_lines).strip()
            current_key = line[3:].strip().lower()
            current_lines = []
        elif current_key:
            current_lines.append(line)
    if current_key:
        sections[current_key] = "\n".join(current_lines).strip()

    # Support both English and Chinese aliases
    aliases = {
        "user": ["user", "用户视角", "用户", "user perspective"],
        "system": ["system", "系统视角", "系统", "system perspective"],
        "cost": ["cost", "成本视角", "成本", "cost perspective"],
    }
    for key, names in aliases.items():
        if perspective.lower() in names:
            for name in names:
                if name in sections:
                    return sections[name]

    # Fallback generic prompt
    return """You are a rigorous review expert conducting a cross-review of a proposal.

Output in this exact format:

**Consensus**
(Parts of the proposal that are sound, one sentence)

**Issues**
(Up to 3 issues, each: issue description → consequence if not addressed)

**Suggestions to Skip**
(Up to 2 items not worth addressing now, with reason)

**Key Recommendation**
(One sentence: the single most important improvement)"""


def make_ssl_ctx(model_cfg):
    """Create SSL context, optionally skipping verification."""
    ctx = ssl.create_default_context()
    if not model_cfg.get("ssl_verify", True):
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
    return ctx


def call_responses_api(model_cfg, system_prompt, user_prompt):
    """Call OpenAI Responses API (for services using wire_api=responses)."""
    import urllib.request

    base_url = model_cfg.get("base_url", "https://api.openai.com").rstrip("/")
    if base_url.endswith("/v1"):
        base_url = base_url[:-3]

    api_key = model_cfg["api_key"]
    model = model_cfg.get("model", "gpt-5.4")

    payload = {
        "model": model,
        "instructions": system_prompt,
        "input": [{"role": "user", "content": user_prompt}],
        "stream": True,
    }

    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        f"{base_url}/responses",
        data=data,
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
        },
    )

    ctx = make_ssl_ctx(model_cfg)
    chunks = []
    done_event = threading.Event()

    def read_stream(resp):
        try:
            for line in resp:
                if done_event.is_set():
                    return
                line = line.decode("utf-8").strip()
                if not line:
                    continue
                if line.startswith("data: "):
                    data_str = line[6:]
                    if data_str == "[DONE]":
                        done_event.set()
                        return
                    try:
                        obj = json.loads(data_str)
                        event_type = obj.get("type", "")
                        if event_type == "response.output_text.delta":
                            chunks.append(obj.get("delta", ""))
                        elif event_type in (
                            "response.completed",
                            "response.output_text.done",
                            "response.done",
                        ):
                            done_event.set()
                            return
                    except (json.JSONDecodeError, KeyError):
                        continue
        except Exception:
            done_event.set()

    try:
        resp = urllib.request.urlopen(req, timeout=300, context=ctx)
        reader = threading.Thread(target=read_stream, args=(resp,), daemon=True)
        reader.start()
        done_event.wait(timeout=240)
        return "".join(chunks)
    except Exception as e:
        print(json.dumps({"error": True, "code": "api_error", "message": str(e)}, ensure_ascii=False))
        sys.exit(1)


def call_openai_compatible(model_cfg, system_prompt, user_prompt):
    """Call OpenAI Chat Completions compatible API (DeepSeek, GLM, Qwen, Kimi, MiniMax, etc.)."""
    import urllib.request

    base_url = model_cfg.get("base_url", "https://api.openai.com/v1").rstrip("/")
    api_key = model_cfg["api_key"]
    model = model_cfg.get("model", "gpt-5.4")
    use_stream = model_cfg.get("stream", True)

    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        "max_tokens": model_cfg.get("max_tokens", 4096),
        "temperature": model_cfg.get("temperature", 0.3),
        "stream": use_stream,
    }

    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        f"{base_url}/chat/completions",
        data=data,
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
        },
    )

    ctx = make_ssl_ctx(model_cfg)
    try:
        with urllib.request.urlopen(req, timeout=180, context=ctx) as resp:
            if not use_stream:
                result = json.loads(resp.read().decode("utf-8"))
                return result["choices"][0]["message"]["content"]
            else:
                chunks = []
                for line in resp:
                    line = line.decode("utf-8").strip()
                    if line.startswith("data: "):
                        data_str = line[6:]
                        if data_str == "[DONE]":
                            break
                        try:
                            chunk = json.loads(data_str)
                            delta = chunk["choices"][0].get("delta", {})
                            content = delta.get("content", "")
                            if content:
                                chunks.append(content)
                        except (json.JSONDecodeError, KeyError):
                            continue
                return "".join(chunks)
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")
        print(json.dumps({"error": True, "code": f"http_{e.code}", "message": body}, ensure_ascii=False))
        sys.exit(1)
    except Exception as e:
        print(json.dumps({"error": True, "code": "api_error", "message": str(e)}, ensure_ascii=False))
        sys.exit(1)


def call_anthropic(model_cfg, system_prompt, user_prompt):
    """Call Anthropic Claude Messages API."""
    import urllib.request

    api_key = model_cfg["api_key"]
    model = model_cfg.get("model", "claude-sonnet-4-20250514")
    base_url = model_cfg.get("base_url", "https://api.anthropic.com").rstrip("/")

    payload = {
        "model": model,
        "max_tokens": model_cfg.get("max_tokens", 4096),
        "system": system_prompt,
        "messages": [{"role": "user", "content": user_prompt}],
    }

    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        f"{base_url}/v1/messages",
        data=data,
        headers={
            "Content-Type": "application/json",
            "x-api-key": api_key,
            "anthropic-version": "2023-06-01",
        },
    )

    ctx = make_ssl_ctx(model_cfg)
    try:
        with urllib.request.urlopen(req, timeout=180, context=ctx) as resp:
            result = json.loads(resp.read().decode("utf-8"))
            return result["content"][0]["text"]
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")
        print(json.dumps({"error": True, "code": f"http_{e.code}", "message": body}, ensure_ascii=False))
        sys.exit(1)
    except Exception as e:
        print(json.dumps({"error": True, "code": "api_error", "message": str(e)}, ensure_ascii=False))
        sys.exit(1)


def call_gemini(model_cfg, system_prompt, user_prompt):
    """Call Google Gemini generateContent API."""
    import urllib.request

    api_key = model_cfg["api_key"]
    model = model_cfg.get("model", "gemini-2.5-pro")

    payload = {
        "system_instruction": {"parts": [{"text": system_prompt}]},
        "contents": [{"parts": [{"text": user_prompt}]}],
        "generationConfig": {
            "maxOutputTokens": model_cfg.get("max_tokens", 4096),
            "temperature": model_cfg.get("temperature", 0.3),
        },
    }

    data = json.dumps(payload).encode("utf-8")
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})

    try:
        with urllib.request.urlopen(req, timeout=180) as resp:
            result = json.loads(resp.read().decode("utf-8"))
            return result["candidates"][0]["content"]["parts"][0]["text"]
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")
        print(json.dumps({"error": True, "code": f"http_{e.code}", "message": body}, ensure_ascii=False))
        sys.exit(1)
    except Exception as e:
        print(json.dumps({"error": True, "code": "api_error", "message": str(e)}, ensure_ascii=False))
        sys.exit(1)


def call_model(model_name, model_cfg, system_prompt, user_prompt):
    """Route to the correct API caller based on model type and wire_api config."""
    wire_api = model_cfg.get("wire_api", "")

    # Explicit wire_api=responses → Responses API
    if wire_api == "responses":
        return call_responses_api(model_cfg, system_prompt, user_prompt)

    # Explicit wire_api=anthropic or Anthropic Claude
    if wire_api == "anthropic" or model_name == "claude" or "anthropic" in model_cfg.get("base_url", "").lower():
        return call_anthropic(model_cfg, system_prompt, user_prompt)

    # Google Gemini
    if wire_api == "gemini" or model_name == "gemini" or "generativelanguage" in model_cfg.get("base_url", ""):
        return call_gemini(model_cfg, system_prompt, user_prompt)

    # Default: OpenAI Chat Completions compatible
    return call_openai_compatible(model_cfg, system_prompt, user_prompt)


def main():
    parser = argparse.ArgumentParser(description="Cross Review Reviewer")
    parser.add_argument("--perspective", default="general",
                        help="Review perspective: user / system / cost")
    parser.add_argument("--prompt", help="Prompt text (inline)")
    parser.add_argument("--prompt-file", help="Read prompt from file")
    parser.add_argument("--list-models", action="store_true", help="List available models")
    parser.add_argument("--model", help="Force a specific reviewer model")
    args = parser.parse_args()

    config = load_config()

    if args.list_models:
        current = config.get("current_model", "not set")
        models = config.get("models", {})
        reviewer_name, _ = select_reviewer_model(config)
        info = {
            "current_model": current,
            "reviewer_model": reviewer_name,
            "has_reviewer": reviewer_name is not None,
            "default_mode": config.get("default_mode", None),
            "models": {
                name: {
                    "model": cfg.get("model", ""),
                    "has_key": bool(cfg.get("api_key")),
                    "wire_api": cfg.get("wire_api", "chat"),
                    "is_current": name == current,
                }
                for name, cfg in models.items()
            },
        }
        print(json.dumps(info, ensure_ascii=False, indent=2))
        return

    if args.prompt:
        user_prompt = args.prompt
    elif args.prompt_file:
        user_prompt = Path(args.prompt_file).read_text(encoding="utf-8")
    else:
        user_prompt = sys.stdin.read()

    if not user_prompt.strip():
        print("Error: prompt is empty", file=sys.stderr)
        sys.exit(1)

    if args.model:
        model_name = args.model
        model_cfg = config.get("models", {}).get(model_name)
        if not model_cfg:
            print(json.dumps({
                "error": True,
                "code": "model_not_found",
                "message": f"Model '{model_name}' not found in config"
            }, ensure_ascii=False))
            sys.exit(1)
    else:
        model_name, model_cfg = select_reviewer_model(config)
        if model_name is None:
            print(json.dumps({
                "error": True,
                "code": "no_reviewer_model",
                "message": "No reviewer model available. Use single-model mode."
            }, ensure_ascii=False))
            sys.exit(2)

    system_prompt = load_system_prompt(args.perspective)

    print(f"[cross-review] Using model: {model_name} ({model_cfg.get('model', '')})", file=sys.stderr)
    result = call_model(model_name, model_cfg, system_prompt, user_prompt)
    print(result)

    # Force exit to prevent hanging on unclosed streaming connections
    sys.stdout.flush()
    sys.stderr.flush()
    os._exit(0)


if __name__ == "__main__":
    main()
