---
name: hkust-rbm-reimbursement
description: Fill the HKUST(GZ) BPM form "Purchase_and_Reimbursement_of_RBM_Thesis_Project" via the user's Chrome (ChatGPT browser extension connected, with HKUST SSO already signed in). Use when an HKUST-GZ RBM MPhil student asks to file a thesis-related purchase reimbursement — cloud server, hardware, API credits, conference fees, etc. The skill prompts the student for their own supervisor / group / project title + the purchase spec on each run, drives the in-page iframe form, surfaces a screenshot for review, and waits for explicit confirmation before clicking Submit. Do NOT auto-submit.
---

# HKUST(GZ) RBM Thesis Reimbursement Form Filler

## Who this is for

HKUST-GZ Red Bird MPhil (RBM) students who need to file a purchase reimbursement through the BPM form at:

```
https://eform.hkust-gz.edu.cn/BPM/YZSoft/Forms/Post.aspx?pn=Purchase_and_Reimbursement_of_RBM_Thesis_Project
```

The skill assumes the total is under RMB 10,000 (uses the simple form path). For purchases at or above that threshold, the form unlocks several additional justification textareas (market research comparison, credentials, etc.) that the skill will surface and ask the user to fill in manually.

## Prerequisites — verify these before the first run

| Requirement | How to check | Failure mode |
|-------------|--------------|--------------|
| **HKUST SSO signed in** in Chrome | Open `https://eform.hkust-gz.edu.cn/` in Chrome. If it redirects to SSO login, sign in. | Form will redirect away mid-fill. |
| **ChatGPT browser extension** installed and connected | Settings → Computer use in Codex should list this Chrome instance. | Skill cannot drive the page; report "browser extension not connected" and stop. |
| **Logged into Codex desktop app** | The skill runs inside Codex; not a CLI/skill for the browser itself. | n/a |

If any prerequisite fails, walk the user through it; do not attempt the form fill. See `references/setup.md` for installation steps and screenshots.

## What the skill needs from the user (ask up-front)

On every run, ask for these values **before** touching the form. Don't guess any of them.

1. **Project Supervisor slug** — short identifier used by the BPM dropdown. Not the same as Prime Supervisor (Prime Supervisor is auto-filled by SSO). The skill needs the *value attribute*, not the displayed label. To find it: open the form, inspect the Project Supervisor dropdown, find the option matching your supervisor's name, copy its `value` attribute. Examples from the current dropdown list: `lanhuili` (李岚慧 Lanhui LI), `menglinyang`, `chenli` (陈力 Li CHEN), `tonggehuang`, etc.
2. **Group NO** — the 8-digit RBM group identifier.
3. **Group Project Title** — full title as registered in the RBM project system.
4. **Purchase spec**:
   - **Item description** (vendor + product + key spec, ≤ 100 chars after trimming)
   - **Brand/Model** (≤ 100 chars)
   - **Quantity** (integer)
   - **Unit price** (RMB)
   - **Duration** (e.g. "15-month", "6-month", "one-time")
   - **Category** — pick one; this drives the pre-fill template for Purchase Reason / Function / Usage Frequency / Placement Location. See `references/field-map.md` for the full list. Default categories: `cloud-server`, `api-credits`, `hardware`, `conference-fee`, `other`.

If the user does not know the supervisor slug, point them to `references/setup.md` §"Finding your supervisor slug".

## Workflow

1. **Verify prerequisites** (see table above). If any prerequisite fails, abort and tell the user what to fix.
2. **Collect user inputs** (supervisor slug, group NO, title, purchase spec, category). If anything is missing or the user says "I don't know" for a free-text field, ask. Do NOT fabricate values for the student-specific fields (supervisor, group NO, title) — only the project-justification text can be drafted from templates.
3. **Connect to Chrome** via the browser plugin runtime:
   ```js
   if (globalThis.agent?.browsers == null) {
     const { setupBrowserRuntime } = await import("<plugin-root>/scripts/browser-client.mjs");
     globalThis.agent = await setupBrowserRuntime();
   }
   if (globalThis.chrome == null) {
     globalThis.chrome = await agent.browsers.get("chrome");
   }
   ```
4. **Locate the BPM tab**. Prefer `chrome.tabs.list()` (already-controllable tabs). Otherwise `await chrome.user.openTabs()` to find the user's open tab and `await chrome.user.claimTab(tabId)` to attach.
5. **Verify the iframe loaded**: `await frame.locator('#ext-element-2').evaluate(el => !!el)` must return `true`. If not, the SSO session is gone — tell the user to reload and log in again, then retry.
6. **Rebind on every action**. Tab bindings wipe between `mcp__node_repl__js` calls. Always do this in the same block as the action:
   ```js
   const myTab = await chrome.tabs.get(tabId);
   const pw = myTab.playwright;
   const frame = pw.frameLocator('iframe[id="ext-77_frm"]');
   ```
7. **Fill Section I** (student particulars):
   - `select#ext-element-2` — Project Supervisor: `await frame.locator(...).selectOption('<supervisor-slug>')`
   - `input#ext-element-4` — Group NO
   - `input#ext-element-5` — Group Project Title
   - Other Section I fields (Student Name, Student No., Prime Supervisor, Accumulated Purchase Amount) are auto-filled by SSO; do not touch them.
8. **Fill Section II radios**:
   - `input[name="InfoLessTenThousandFlag"][value="Y"]` — check (Yes for <10000)
   - `input[name="InfoBelongTo"][value="<Goods|Service|Goods-Biochemical>"]` — check the category-appropriate radio
9. **Fill Item 1 row** using `references/field-map.md` for the exact selector / template mapping. For the chosen category, take the template, splice in the user's item description, brand, etc. **Every textarea must be ≤ 100 characters.** Count before filling.
10. **Re-trigger the total calculation** if needed. After filling qty + unit, `ext-element-69` (Total Price) and `ext-element-16` (Sum Total) should auto-update once the unit-price field loses focus. If they read `0`, click into the unit-price field, clear it, retype the value, then `Tab` away.
11. **Take a screenshot** of the filled form (scroll mid so Item 1 + Sum Total + Other Document(s) row are visible) and surface it to the user with a one-paragraph summary of what's filled. Do **NOT** click Submit.
12. **Wait for user confirmation**. The user must explicitly say "submit" (or equivalent) before the skill clicks the Submit button.
13. **On Submit, watch for `Prompt` modal** with text starting `Data format error!`. If it appears:
    - Dismiss it.
    - Read the offending field name and value from the modal text.
    - Most common cause: textarea value > 100 chars. Trim and re-fill.
    - Less common: special-character serialization issue. Try removing `+`, quotes, backslashes.
    - Retry Submit.
14. **Other Document(s)** (`ext-element-21`) — file upload. The user attaches the invoice / screenshot manually. Leave empty unless the user asks the skill to handle it (and even then, only if the user provides a local file path).

## Quirks to remember (share this with anyone debugging)

- **Tab bindings are per-call.** Rebind `myTab`, `pw`, `frame` inside every `mcp__node_repl__js` block.
- **`pw.evaluate(() => ...)` requires a function expression, not a quoted string.** A string returns `undefined`.
- **Chrome browser ID can change** if Chrome restarts. The previously-claimed BPM tab is lost. Tell the user to reopen the form URL and sign in again.
- **Every `<textarea>` has `maxlength="100"`.** The server enforces it; client-side truncation is silent. Trim before filling.
- **`ext-element-69` (Total) and `ext-element-16` (Sum) are `disabled`.** They auto-calc only after the unit-price field loses focus.
- **Conditional fields** (`ext-element-28..32`, `44`, `70..73`, `48`, `49`, `56`) are hidden when `<10000 + Service` (or `<10000 + Goods` depending on form version). Don't try to fill them when hidden. If the user has >10000 total, they need to fill these manually.
- **Project Supervisor dropdown options are fixed.** Use `selectOption('<slug>')`, not the Chinese name.
- **Submit popup says "Data format error" with the offending field's value quoted.** Read the value — if it's >100 chars, that's the cause.

## What this skill does NOT do

- Does NOT log the user into HKUST SSO. The user does that themselves.
- Does NOT fabricate student-specific values (supervisor, group NO, title). The skill asks.
- Does NOT upload attachments unless the user provides a file path.
- Does NOT auto-submit. Always waits for user confirmation.

## Forward-testing before sharing

Before sharing this skill with someone else, walk through these steps yourself with a fresh Chrome profile (or have the friend do it once under your supervision):

1. Install the ChatGPT browser extension in their Chrome.
2. Sign into HKUST SSO.
3. Open the BPM form URL.
4. Trigger the skill.
5. Provide your own supervisor slug / group NO / title / purchase spec.
6. Verify the form fills, screenshot looks right, Submit goes through without errors.

If anything in the iframe selectors or dropdown options has changed since this skill was written, the skill will fail at step 5 with a timeout / not-found error. Update `references/field-map.md` and any affected selectors in this SKILL.md, then re-test.

## References

- `references/setup.md` — install ChatGPT browser extension, sign into HKUST SSO, find your supervisor slug
- `references/field-map.md` — full selector-to-value mapping, content templates per purchase category, validation error recovery
- `references/troubleshooting.md` — common failure modes and how to recover
- `assets/profile.example.json` — example profile payload (currently unused; reserved for future "save my profile" feature)
