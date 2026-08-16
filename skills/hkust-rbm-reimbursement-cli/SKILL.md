---
name: hkust-rbm-reimbursement-cli
description: "Submit the HKUST(GZ) BPM form \"Purchase_and_Reimbursement_of_RBM_Thesis_Project\" via the command line without a browser. Use when an HKUST-GZ RBM MPhil student needs to file a small-amount (under RMB 10,000) thesis-related purchase reimbursement programmatically — typically for batch automation, scheduled jobs, or CI workflows. Requires the user's HKUST SSO username + password (read from env vars, CLI flags, or macOS Keychain). Does NOT require the ChatGPT browser extension. Trade-off: brittle to SSO flow changes; the browser-based `hkust-rbm-reimbursement` skill is more robust for one-off submissions."
---

# HKUST(GZ) RBM Thesis Reimbursement — CLI Submitter

## Overview

Walks the HKUST SSO + OIDC login chain via `requests`, then POSTs a JSON payload to the YZSoft `Post.ashx` REST endpoint. No browser, no extensions, no Chrome session needed — just the user's SSO credentials and a Python install with `requests`.

The full chain (from earlier reverse-engineering):

1. `GET /BPM/YZSoft/Forms/Post.aspx?pn=...` → 302 to `/BPM/YZSoft/login/2020/` → 302 to SSO authorize URL → 302 to SSO login page
2. POST username + password + `__RequestVerificationToken` to SSO
3. SSO redirects through `/connect/authorize/callback?code=...` (OIDC) which sets the session cookies
4. Subsequent requests to `eform.hkust-gz.edu.cn` are authenticated
5. POST the JSON payload to `/BPM/YZSoft.Services.REST/BPM/Post.ashx`

## Prerequisites

| Requirement | How to check |
|-------------|--------------|
| Python ≥ 3.8 with `requests` | `python3 -c 'import requests'` |
| HKUST SSO username + password | Must already be a valid SSO account |
| macOS, Linux, or WSL | Tested on macOS; should work anywhere `requests` works |

Install:
```bash
pip3 install requests
```

No CAPTCHA / MFA observed in the SSO login page as of writing. If HKUST adds MFA later, the script will fail with "still on login page" — see `references/troubleshooting.md`.

## Provide credentials

Three options (highest to lowest precedence):

```bash
# 1. CLI flags
python3 scripts/submit.py login --username myname --password 'mypassword'

# 2. Environment variables
export HKUST_USERNAME=myname
export HKUST_PASSWORD='mypassword'

# 3. macOS Keychain (recommended for repeat use)
security add-generic-password -s hkust-bpm-cli -a username -w 'myname'
security add-generic-password -s hkust-bpm-cli -a password -w 'mypassword'
```

## Workflow

### Quick start (full submission in one step)

```bash
# 1. Build the payload file
cp assets/payload.example.json my-payload.json
$EDITOR my-payload.json   # edit fields, supervisor slug, prices, etc.

# 2. Dry-run (shows the JSON that would be POSTed, no actual submission)
python3 scripts/submit.py run --payload my-payload.json --dry-run

# 3. Real submission
python3 scripts/submit.py run --payload my-payload.json
```

### Step-by-step

```bash
# 1. Login and persist cookies
python3 scripts/submit.py login

# 2. (Optional) Discover the form schema and save it
python3 scripts/submit.py schema --save schema.json

# 3. Build payload (see assets/payload.example.json)

# 4. Submit
python3 scripts/submit.py submit --payload my-payload.json
```

### Inspect what the server returns

The submit script prints the JSON response from `Post.ashx` on stdout. Look for:

- `"success": true` + an instance ID → submission accepted
- `"errorMessage": "..."` → server-side validation or business rule failure
- HTTP 200 + HTML body → unexpected redirect; check cookies haven't expired

## Payload format

The script accepts a JSON file containing the full body sent to `Post.ashx`. Minimal shape:

```json
{
  "Header": { "Comment": "" },
  "FormData": {
    "Form": {
      "ProjectSupervisor": "lanhuili",
      "GroupNO": "20250652",
      "GroupProjectTitle": "PetSense: Smart Sensing and Interaction Framework for Pet-Centered Wearable Systems",
      "InfoLessTenThousandFlag": true,
      "InfoBelongTo": "Service"
    },
    "PurchaseList": [
      {
        "Description": "Tencent Cloud Lighthouse (4 vCPU, 8 GB RAM, 12 Mbps bandwidth) — 15-month package",
        "Reason": "Deploy Cloud-Native Brain backend for the Memory-Enhanced Multimodal Agent (LLM and retrieval-augmented generation inference) supporting PetSense wearable experiments during the MPhil thesis project.",
        "BrandModel": "Tencent Cloud Lighthouse — S5.4C8G / 12 Mbps",
        "Function": "LLM inference and RAG serving and long-term memory storage for the agent",
        "UsageFrequency": "24/7 continuous operation",
        "PlacementLocation": "Tencent Cloud",
        "Quantity": 1,
        "UnitPrice": 880,
        "TotalPrice": 880
      }
    ]
  }
}
```

> **Field-name caveat.** The actual server-side column names (`"Description"`, `"Reason"`, etc.) and table names (`"Form"`, `"PurchaseList"`) above are best-effort defaults. They may not match the real YZSoft schema. If the server returns `Data format error!`, the most likely cause is a wrong column name. Run `python3 scripts/submit.py schema` to discover the actual names from the live form, or capture a payload via the browser-based `hkust-rbm-reimbursement` skill and pass it through.

## Quirks & limitations

- **Schema discovery is heuristic.** `schema` subcommand greps the page for `TableName` / `ColumnName` declarations. If those are obfuscated, the hardcoded fallback in `submit.py` is used. Real-world success depends on matching the server's expected names.
- **No CSRF token beyond `__RequestVerificationToken`.** We don't pass an explicit CSRF header to `Post.ashx`; the SSO session cookie is expected to be sufficient. If the server rejects with 403, add a CSRF header (see troubleshooting).
- **First-time Application creation.** When submitting a *new* reimbursement, the server may require schema-row identifiers (`RelationRowGuid`, `RowPrimaryKeys`) that we don't generate. If the server creates the row implicitly on first POST, fine. Otherwise you need to load the form once via the browser, capture the request payload, and reuse its identifiers.
- **No auto-retry on transient failures.** If SSO is slow or the network blips, the script exits with a non-zero code. Wrap in your own retry logic if needed.
- **HKUST SSO changes silently break this skill.** Any SSO change (added MFA, captcha, new IdP, callback URL change) will manifest as "still on login page" errors. Update `scripts/submit.py` accordingly.

## What this skill does NOT do

- Does NOT bypass MFA / captcha. If HKUST adds them, this skill is dead until updated.
- Does NOT verify the form was approved — it just submits. Check BPM later for status.
- Does NOT attach invoice files. The current schema doesn't include attachments in the JSON; the BPM UI requires attaching files separately through the portal after submission.

## References

- `references/setup.md` — credential storage options, dependency install
- `references/troubleshooting.md` — common failures and how to diagnose them
- `references/payload-structure.md` — detailed payload field documentation
- `assets/payload.example.json` — minimal working payload example
