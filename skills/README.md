# Skills Catalog

Each subfolder under `skills/` is one standalone Codex skill. Drop a new folder
in here, give it a `SKILL.md` with proper YAML frontmatter, and it shows up in
Codex alongside the built-in skills.

## Active skills

| Skill | One-liner | Trigger when the user... |
|-------|-----------|--------------------------|
| [`hkust-rbm-reimbursement`](./hkust-rbm-reimbursement/) | Fills the HKUST(GZ) BPM form for RBM thesis purchase reimbursements via the user's Chrome (ChatGPT browser extension + HKUST SSO required). | asks to file a small-amount (< RMB 10,000) thesis purchase reimbursement — cloud server, hardware, API credits, conference fee, etc. **Recommended for one-off submissions.** |
| [`hkust-rbm-reimbursement-cli`](./hkust-rbm-reimbursement-cli/) | Submits the same BPM form via the command line using `requests` + the user's HKUST SSO credentials. No browser, no extension required. | wants to file the same kind of reimbursement programmatically (batch jobs, CI, scheduled automation). Requires HKUST username + password. **Trade-off: brittle to SSO changes; not robust against MFA.** |

## Choosing between the two reimbursement skills

| Scenario | Use |
|----------|-----|
| Filing one reimbursement yourself | `hkust-rbm-reimbursement` (browser) |
| Batch / scheduled / CI / programmatic | `hkust-rbm-reimbursement-cli` |
| HKUST SSO has MFA enabled and you can't bypass it | `hkust-rbm-reimbursement` (browser can drive MFA UI) |
| Sharing with alumni who don't trust scripts with their password | `hkust-rbm-reimbursement` (browser needs no credentials) |
| You want to capture the exact payload once and replay it later | Run browser skill once, copy payload, then run CLI skill with that payload |

## How to add a new skill

1. Create a folder `skills/<your-skill-name>/` (lowercase, hyphens, ≤ 64 chars).
2. Add a `SKILL.md` with this frontmatter:
   ```yaml
   ---
   name: your-skill-name
   description: <One sentence: what it does + when to trigger. Include the trigger keywords — the description is what Codex matches against.>
   ---
   ```
3. Add a body that walks through:
   - **What this skill is for** (1–2 lines)
   - **Prerequisites / setup** (anything the user must do first)
   - **Inputs the skill needs from the user** (don't fabricate user-specific values)
   - **Workflow** (step-by-step, with code snippets where useful)
   - **Quirks / gotchas** (so future-you doesn't relearn them)
   - **What this skill does NOT do** (be explicit about scope)
   - **References** (link to detail files in `references/`)
4. Optionally add `references/` for detailed field maps / setup guides / troubleshooting, and `assets/` for templates / config examples / static files.
5. Validate the frontmatter:
   ```bash
   python3 ~/.codex/skills/.system/skill-creator/scripts/quick_validate.py skills/<your-skill-name>/
   ```
   Should print `Skill is valid!`. Description must not contain `<` or `>`.
6. Update this README's catalog table (one row, plus a row in the comparison table if your skill is a variant of another).
7. Commit + push.

## Skill naming

- Lowercase letters, digits, hyphens only.
- ≤ 64 chars.
- Verb-led phrases preferred (`fill-...`, `parse-...`, `extract-...`).
- Namespace when it improves clarity (`hkust-rbm-reimbursement` rather than just `reimbursement`).

## Skill conventions used in this hub

- **Don't fabricate user-specific data.** Always ask the user for their own values (student IDs, slugs, project titles) before using them.
- **Don't auto-submit / auto-confirm destructive actions.** Build in a confirmation step.
- **Cross-reference detail files.** Keep `SKILL.md` lean; push detail into `references/`.
- **Document failure modes** in `references/troubleshooting.md` so other users can self-recover.
- **CLI skills: declare what they require.** Be explicit about credentials, dependencies, network access, and brittleness to upstream changes.
