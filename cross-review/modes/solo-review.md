# Solo Review (Single-Model Mode)

The default review mode. Uses context isolation to run multi-perspective review
with the current model — no external API keys needed.

Uses sub-agent isolation (best), two-pass prompting (medium), or same-context
role-play (basic) depending on what the platform supports.

> Want even higher quality? Configure a second model in
> `~/.cross-review-config.json` to unlock multi-model mode.

---

## Isolation Strategy (priority chain)

To minimize role contamination, use the best available isolation:

1. **Sub-agent** (best isolation): Use when any of these tools are available:
   - `invokeSubAgent` (Kiro)
   - `Task` (Claude Code)
   - Subagent tools (Codex)
   - If unsure whether sub-agents are available, skip to option 2
2. **Two-pass prompt** (medium): Complete and mark the proposal as finished,
   then start a fresh response in reviewer role. Do not reference your own
   reasoning across the two passes.
3. **Same-context role-play** (fallback): Switch roles within the same response.
   Warn the user that results may be biased.

---

## Step 1: Confirm Review Perspectives

Inform the user about the current mode, then select perspectives:

> I'll run a multi-perspective review using role isolation.
>
> Perspectives for this review:
> - [perspective]: [one-line reason]
>
> Confirm to proceed.

**Wait for user confirmation.**

---

## Step 2: Create the Proposal

As the primary model, produce Proposal A. Mark the end clearly:

```
=== Proposal A Complete ===
```

---

## Step 3: Switch Role and Review

**If sub-agents are available:**

Spawn a sub-agent with the reviewer role and Proposal A:

```
You are a [perspective role]. Review the following proposal.

Review rules:
- Only list issues, do not rewrite the proposal
- Each issue must explain the consequence if not addressed

[Requirements] {requirement description}
[Proposal A] {Proposal A content}
```

**If sub-agents are not available (two-pass):**

Start a new response with an explicit role switch:

> The following is my independent review as a "[perspective role]". I will
> disregard my reasoning from the proposal phase:

Then output the review.

**Fallback (same context):**

> ⚠️ This review is in the same context as the proposal. Results may be
> influenced by the primary model's reasoning. Use for reference only.
>
> Reviewing as "[perspective role]":

---

## Step 4: Synthesize Output

Combine Proposal A and the role-play review. Follow the Unified Output Schema
defined in `SKILL.md`.

Add this note at the end:
> This review used single-model role isolation. For truly independent review
> from a different AI architecture, you can configure a second model in
> `~/.cross-review-config.json`.
