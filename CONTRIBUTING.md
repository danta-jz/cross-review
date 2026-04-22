# Contributing to Cross Review

Thanks for your interest in contributing!

## Reporting Issues

- **Bug**: Include your platform (Claude Code / Codex / Kiro / etc.), Python version, and the exact error message or behavior
- **Model not working**: Include the provider name and which `wire_api` type you're using
- **Feature request**: Describe the use case, not just the feature

## Pull Requests

1. Fork the repo and create a branch from `main`
2. Make your changes in `cross-review/` (the installable skill folder)
3. Test manually: install the skill on at least one platform and verify it works
4. Submit a PR with a clear description of what changed and why

## What We Welcome

- Bug fixes
- New model provider support (add to `scripts/reviewer.py` + `examples/config.example.json` + README tables)
- Platform compatibility fixes
- Documentation improvements
- Translations

## What We're Cautious About

- Changes to the output schema in `SKILL.md` (breaks existing users)
- Adding new dependencies to `reviewer.py` (must stay stdlib-only)
- Changing the config file format (requires migration path)

## Questions

Open an issue with the `question` label.
