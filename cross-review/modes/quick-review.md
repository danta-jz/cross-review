# Quick Review

Best for: proposals that already have a draft and need fast external validation.
Flow: primary model proposes → reviewer model critiques → synthesis.

---

## Step 1: Confirm Review Perspectives

Based on the complexity of the request, decide which perspectives to use:

- Simple (single feature, clear user path) → **User** only
- Medium (multiple modules, data flow involved) → **User + System**
- Complex (cross-domain, new infrastructure needed) → all three: **User + System + Cost**

Output:
> I'll review from these perspectives:
> - [perspective]: [one-line reason]
>
> Confirm to proceed, or tell me to adjust.

**Wait for user confirmation before continuing.**

---

## Step 2: Create the Proposal

Based on the requirements, independently produce Proposal A. Do not consult the
reviewer model at this stage.

---

## Step 3: Call the Reviewer Model

For each selected perspective, write the prompt to a temp file and call the
reviewer script:

```bash
PROMPT_FILE=$(mktemp /tmp/cross_review_XXXXXX.txt)
cat > "$PROMPT_FILE" << 'PROMPT_EOF'
[Task] Review the following proposal from your perspective. For each issue,
explain the specific consequence if not addressed now. Do not rewrite the
proposal. Only list issues.

[Requirements]
{requirement description}

[Proposal A]
{Proposal A content}
PROMPT_EOF

python3 {SKILL_DIR}/scripts/reviewer.py \
  --perspective {perspective_name} \
  --prompt-file "$PROMPT_FILE"

rm -f "$PROMPT_FILE"
```

Perspective names: `user` / `system` / `cost`

**Handling errors:** If the script output contains `"error": true`, check the
`code` field:
- `no_reviewer_model` → fall back to `modes/solo-review.md`
- Other errors → inform the user and stop

---

## Step 4: Synthesize Output

Combine Proposal A and the reviewer's feedback. Follow the Unified Output Schema
defined in `SKILL.md`.

Rules:
- Do not show the reviewer model's raw output directly
- Every item in "Decisions Needed" must include the consequence of not addressing it
- Points the reviewer found reasonable go into "Resolved Disagreements"
