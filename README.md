[中文文档](README_CN.md)

# Cross Review

Give your AI three expert colleagues. They draft proposals, review each other,
and you just make the call.

Works out of the box — no configuration needed. Optionally add a second AI model
for truly independent review.

Works with Claude Code, Codex, Kiro, Cursor, OpenCode, Gemini CLI, and any
AI assistant that supports the Agent Skills standard.

## How It Works

### Zero Config (Single Model)

```
You:    I want to build a notification system for our app.
You:    cross review this proposal

Claude: I'll review from these perspectives:
        - User: will people actually use this?
        - System: does it conflict with existing features?
        Confirm to proceed.

You:    go

Claude: [produces Proposal A]
        [spawns isolated reviewer roles for each perspective]
        [synthesizes all viewpoints]

        **Final Proposal**: ...
        **Decisions Needed From You**:
        > Disagreement 1: Push vs Pull notification model
        > ...
        **Suggestions to Ignore for Now**: ...
```

### With a Second Model (Enhanced)

```
You:    deep review this design

Claude: [produces Proposal A]
        [calls GPT to independently propose from each perspective]
        [cross-critiques between Claude and GPT]
        [rebuttals and synthesis]

        **Final Proposal**: (combines the best of both)
        **Resolved Disagreements**: (points both models agreed on)
        **Decisions Needed From You**: ...
```

The second model provides a truly independent perspective — different training,
different biases, different blind spots.

## Supported Models

| Provider | Models (API name) | API Type |
|----------|-------------------|----------|
| OpenAI | `gpt-5.4`, `gpt-5.3`, `gpt-4o` | Chat Completions |
| Anthropic | `claude-opus-4-20250514`, `claude-sonnet-4-20250514`, `claude-haiku-4-20250414` | Messages API |
| Google | `gemini-3.1-pro`, `gemini-3.1-flash`, `gemini-2.5-pro`, `gemini-2.5-flash` | generateContent |
| DeepSeek | `deepseek-chat` (V3), `deepseek-reasoner` (R1) | OpenAI compatible |
| Zhipu AI | `glm-5.1`, `glm-5`, `glm-4.7`, `glm-4.5` | OpenAI compatible |
| Alibaba (Qwen) | `qwen-max`, `qwen-plus`, `qwen3.5-flash` | OpenAI compatible |
| Moonshot AI (Kimi) | `kimi-k2.6`, `kimi-k2.5` | OpenAI compatible |
| MiniMax | `MiniMax-M2.7`, `MiniMax-M2.7-highspeed`, `MiniMax-M2.5` | OpenAI compatible |

You only need **one** reviewer model configured to unlock multi-model mode.
The skill automatically picks the best available model that is different from
your current AI. **No configuration is needed for single-model mode** — it works
immediately using sub-agent isolation.

## Installation

### Claude Code

```bash
git clone https://github.com/danta-jz/cross-review.git /tmp/cross-review-skill
cp -r /tmp/cross-review-skill/cross-review ~/.claude/skills/cross-review
rm -rf /tmp/cross-review-skill
```

### Codex

```bash
git clone https://github.com/danta-jz/cross-review.git /tmp/cross-review-skill
cp -r /tmp/cross-review-skill/cross-review ~/.codex/skills/cross-review
rm -rf /tmp/cross-review-skill
```

### Kiro

```bash
git clone https://github.com/danta-jz/cross-review.git /tmp/cross-review-skill
cp -r /tmp/cross-review-skill/cross-review ~/.kiro/skills/cross-review
rm -rf /tmp/cross-review-skill
```

### Cursor

```bash
git clone https://github.com/danta-jz/cross-review.git /tmp/cross-review-skill
cp -r /tmp/cross-review-skill/cross-review ~/.cursor/skills/cross-review
rm -rf /tmp/cross-review-skill
```

### OpenCode

```bash
git clone https://github.com/danta-jz/cross-review.git /tmp/cross-review-skill
cp -r /tmp/cross-review-skill/cross-review ~/.config/opencode/skills/cross-review
rm -rf /tmp/cross-review-skill
```

### Gemini CLI

```bash
gemini extensions install https://github.com/danta-jz/cross-review
```

### Other Agents

The skill follows the [Agent Skills](https://agentskills.io) open standard. Copy
the `cross-review/` folder into your agent's skills directory.

### Update

Re-run the same clone + copy commands. The new files will overwrite the old ones.

### Uninstall

```bash
# Remove from whichever platform(s) you installed to:
rm -rf ~/.claude/skills/cross-review
rm -rf ~/.codex/skills/cross-review
rm -rf ~/.kiro/skills/cross-review
rm -rf ~/.cursor/skills/cross-review
rm -rf ~/.config/opencode/skills/cross-review

# Config file (optional — keep it if you plan to reinstall)
rm ~/.cross-review-config.json
```

## Configuration

### Zero Configuration (Default)

Cross Review works immediately after installation — no API keys or config files
needed. It uses sub-agent isolation or role-play to review from multiple
perspectives using your current AI model.

### Multi-Model Mode (Enhanced)

For higher quality review with a truly independent second model, create a config
file. The AI will guide you through this on first request, or you can set it up
manually.

#### Guided Setup (Recommended)

If you want to enable multi-model mode, tell the AI. It will ask for:

1. Which AI product you're currently using (claude / gpt / etc.)
2. Which other model(s) you have API keys for (if any)

The AI will call the setup script to create your config automatically.

#### Manual Setup

Copy the example config and edit it:

```bash
cp examples/config.example.json ~/.cross-review-config.json
chmod 600 ~/.cross-review-config.json
```

Edit `~/.cross-review-config.json`:
- Set `current_model` to the AI you're using (e.g. `"claude"`)
- Add any other models you have API keys for
- Remove models you don't have keys for

**Minimal config** (just one reviewer model):

```json
{
  "current_model": "claude",
  "models": {
    "gpt": {
      "api_key": "sk-your-key-here",
      "model": "gpt-5.4"
    }
  }
}
```

### Environment Variables

API keys can also be set via environment variables, which take precedence over
the config file:

```bash
export CROSS_REVIEW_GPT_KEY="sk-..."
export CROSS_REVIEW_DEEPSEEK_KEY="sk-..."
```

Format: `CROSS_REVIEW_{MODEL}_KEY` (model name in uppercase).

### Project-Level Override

The global config at `~/.cross-review-config.json` works for most cases. If you
need different settings per project (e.g. different reviewer model or API key),
place a `.cross-review-config.json` in your project root. The skill checks the
current directory first, then falls back to the home directory.

### Security Notes

- The config file contains API keys. Set permissions to owner-only: `chmod 600 ~/.cross-review-config.json`
- Add `.cross-review-config.json` to your global gitignore
- Consider using environment variables instead of storing keys in the file

## Quick Start

After installation, just use natural language — no configuration needed:

```
"Cross review this proposal"
"Review this design from different perspectives"
"评审一下这个方案"
```

Or specify a mode:

```
"Quick review this"          → fast one-way review
"Full debate on this design" → thorough two-way debate
```

## Review Modes

| Mode | Requires Multi-Model? | Best For |
|------|-----------------------|----------|
| **Solo Review** | No (default) | Zero config, works immediately |
| **Quick Review** | Yes | Fast one-way validation of an existing draft |
| **Full Debate** | Yes | Deep two-way debate for early-stage ideas |

Quick Review and Full Debate require multi-model configuration. Without it,
the skill uses Solo Review automatically — which still provides multi-perspective
review through role isolation.

## Review Perspectives

Each review uses 1-3 perspectives based on complexity:

| Perspective | Role | Focuses On |
|-------------|------|------------|
| **User** | UX Expert | Will users actually use this? Is the flow smooth? |
| **System** | Architect | Conflicts with existing features? Edge cases covered? |
| **Cost** | Minimalist Engineer | Is there a simpler way? What's over-engineered? |

## File Structure

```
cross-review/
├── SKILL.md                 # Entry point and configuration reference
├── scripts/
│   ├── reviewer.py          # External model API caller (zero dependencies)
│   └── setup.py             # Config file generator (multi-model mode)
├── modes/
│   ├── quick-review.md      # One-way review flow (multi-model)
│   ├── full-debate.md       # Two-way debate flow (multi-model)
│   └── solo-review.md       # Default single-model mode
└── references/
    └── perspectives.md      # System prompts for each review perspective
```

## Requirements

- Python 3.8+ (stdlib only, no pip install needed)
- At least one model API key (optional — zero-config mode works without any)

## Compatibility

| Platform | Status | Install Path |
|----------|--------|-------------|
| Claude Code | ✅ Tested | `~/.claude/skills/cross-review/` |
| Codex | ✅ Tested | `~/.codex/skills/cross-review/` |
| Kiro | ✅ Tested | `~/.kiro/skills/cross-review/` |
| Cursor | 🔲 Should work | `~/.cursor/skills/cross-review/` |
| OpenCode | 🔲 Should work | `~/.config/opencode/skills/cross-review/` |
| Gemini CLI | 🔲 Should work | via `gemini extensions install` |

✅ Tested = verified working. 🔲 Should work = follows Agent Skills standard but not personally verified.

## Troubleshooting

**"Config file not found"**
→ This only affects multi-model mode. Single-model mode works without any config.
  To set up multi-model mode, run the setup or create `~/.cross-review-config.json`
  manually. See Configuration above.

**"No reviewer model available"**
→ The skill will automatically use single-model mode. To enable multi-model mode,
  configure at least one model that is different from `current_model`.

**Script hangs or times out**
→ Check your API key and network connection. Some providers have rate limits.
  Try a different model with `--model <name>`.

**"python3: command not found"**
→ Install Python 3.8+. On macOS: `brew install python3`. On Ubuntu: `sudo apt install python3`.

**Wrong perspective used (generic review instead of specific)**
→ Make sure `references/perspectives.md` exists in the skill directory. The
  script loads perspective prompts from this file.

## Contributing

Issues and PRs welcome. Please test with at least two different model providers
before submitting.

## License

MIT — see [LICENSE](LICENSE).
