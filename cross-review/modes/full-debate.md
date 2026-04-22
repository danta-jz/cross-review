# Full Debate

Best for: early-stage ideas that need thorough challenge from multiple angles.
Flow: both models propose independently → cross-critique → rebuttals → synthesis.

---

## Step 1: Confirm Review Perspectives (must pause for user confirmation)

Based on complexity:
- Simple → **User** only
- Medium → **User + System**
- Complex → all three: **User + System + Cost**

Output:
> I'll review from these perspectives:
> - [perspective]: [one-line reason]
>
> Confirm to proceed, or tell me to adjust.

**Wait for user confirmation. All subsequent steps run automatically.**

---

## Step 2: Extract Requirements Baseline (mandatory, do not skip)

Before producing any proposal, extract a structured requirements baseline from
the conversation history:

```
[Goal] One sentence: what problem to solve, who benefits

[Hard Constraints]
- [confirmed boundaries that cannot change]

[Excluded Approaches]
- [approaches discussed and explicitly rejected, with reason]

[Open Questions]
- [key decisions the proposals need to answer]
```

This baseline is the shared foundation for all subsequent steps.

---

## Step 3: Primary Model Proposes

Based on the requirements baseline, independently produce Proposal A. Do not
consult the reviewer model.

---

## Step 4: Reviewer Model Proposes

For each perspective, call the reviewer to produce an independent proposal
(do NOT include Proposal A — avoid influence):

```bash
PROMPT_FILE=$(mktemp /tmp/cross_review_XXXXXX.txt)
cat > "$PROMPT_FILE" << 'PROMPT_EOF'
[Task] Based on the following requirements, independently propose a solution
from your perspective. Do not reference any existing proposals.

[Requirements Baseline]
{Step 2 requirements baseline, full content}
PROMPT_EOF

python3 {SKILL_DIR}/scripts/reviewer.py \
  --perspective {perspective_name} \
  --prompt-file "$PROMPT_FILE"

rm -f "$PROMPT_FILE"
```

Collect all perspective proposals as Proposal B.

**Handling errors:** If the script output contains `"error": true`, inform the
user and stop.

---

## Step 5: Cross-Critique

**5a. Reviewer critiques Proposal A**

For each perspective, send Proposal A to the reviewer:

```bash
PROMPT_FILE=$(mktemp /tmp/cross_review_XXXXXX.txt)
cat > "$PROMPT_FILE" << 'PROMPT_EOF'
[Task] Review the following proposal from your perspective. For each issue,
explain the specific consequence if not addressed now. Do not rewrite the
proposal. Only list issues.

[Requirements Baseline]
{Step 2 requirements baseline, full content}

[Proposal A (Primary Model)]
{Proposal A content}
PROMPT_EOF

python3 {SKILL_DIR}/scripts/reviewer.py \
  --perspective {perspective_name} \
  --prompt-file "$PROMPT_FILE"

rm -f "$PROMPT_FILE"
```

**5b. Primary model critiques Proposal B**

Independently review the reviewer's Proposal B. List up to 3 issues, each with
the consequence of not addressing it.

---

## Step 6: Rebuttals

**6a. Reviewer responds to critique of Proposal B**

```bash
PROMPT_FILE=$(mktemp /tmp/cross_review_XXXXXX.txt)
cat > "$PROMPT_FILE" << 'PROMPT_EOF'
[Task] Respond to the following critique of your proposal. For each point,
either accept and suggest a fix, or explain why you disagree.

[Requirements Baseline]
{Step 2 requirements baseline, full content}

[Your Proposal B]
{Proposal B content}

[Critique of Proposal B]
{Primary model's critique from Step 5b}
PROMPT_EOF

python3 {SKILL_DIR}/scripts/reviewer.py \
  --perspective {perspective_name} \
  --prompt-file "$PROMPT_FILE"

rm -f "$PROMPT_FILE"
```

**6b. Primary model responds to critique of Proposal A**

For each issue raised in Step 5a, respond: accept and fix, or disagree with
reasoning.

---

## Step 7: Synthesize Output

Integrate both proposals, cross-critiques, and rebuttals. Follow the Unified
Output Schema defined in `SKILL.md`.

Rules:
- Do not show the reviewer model's raw output directly
- The final proposal should combine the best of both, not just pick one
- Points both sides agree on go into "Resolved Disagreements"
- Remaining disagreements go into "Decisions Needed", each with a recommendation
