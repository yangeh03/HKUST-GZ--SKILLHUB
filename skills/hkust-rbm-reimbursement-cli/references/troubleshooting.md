# Troubleshooting

Common failures and how to diagnose them. All exit codes listed in `submit.py --help`.

## Exit 2 — Auth errors

### "expected to land on SSO login page"

Login flow broke before reaching the SSO login form. Likely causes:
- HKUST changed the entry URL or removed the `/BPM/YZSoft/login/2020/` redirect.
- Network egress blocked. Try `curl -v https://eform.hkust-gz.edu.cn/BPM/YZSoft/Forms/Post.aspx`.

Fix: update `DEFAULT_FORM_URL` in `submit.py` or troubleshoot your network.

### "could not find __RequestVerificationToken / ReturnUrl on SSO login page"

SSO login page structure changed. The regex in `submit.py` looks for these inputs:
```html
<input name="__RequestVerificationToken" type="hidden" value="..." />
<input name="ReturnUrl" type="hidden" value="..." />
```

Fix: visit the SSO login page in a browser, inspect the form, update `CSRF_RE` and `RETURNURL_RE` patterns.

### "login failed (still on login page — wrong password or MFA required)"

Two causes:
1. **Wrong password.** Verify by logging into the SSO portal in a browser.
2. **MFA required.** HKUST added MFA / 2FA / captcha. This skill cannot handle that.

Fix for #2: there's no automated fix. Either wait for HKUST to make MFA skippable for short-duration programmatic use, or revert to the browser-based `hkust-rbm-reimbursement` skill which can drive the full MFA UI.

### "unexpected post-login URL"

The OIDC callback chain broke. Probably a `state` mismatch (clock skew, stale session cookie, or HKUST changed callback parameters).

Fix: clear `~/.hkust-bpm/session.json` and retry. If still failing, HKUST SSO has changed; debug by enabling `--verbose` and walking through each redirect.

## Exit 3 — Schema / payload errors

### "no saved session. Run `submit.py login` first."

The session cookie file doesn't exist. Run `login` first, or check that `--session` points to a valid file.

### "Data format error! Value '...' is not a valid 'String'"

Same as the browser skill — the most common culprit is a field value exceeding the server's `maxlength=100`. Trim the offending value.

Less common: the field name in your payload doesn't match what the server expects. Compare your payload's `FormData` keys against the discovered schema (`schema.json`).

### Server returns HTML instead of JSON

Indicates a redirect — usually session expired mid-request. Re-run `login` and retry. If the HTML is the SSO login page, the session was rejected.

### All field values are silently dropped

If `Post.ashx` accepts the request but doesn't actually save anything, the column names in your `FormData` might be wrong. YZSoft validates against the schema; mismatched names get ignored rather than erroring.

Fix: capture a payload from the browser skill (see "Hybrid workflow" below) and use that as the ground truth.

## Exit 4 — Server-side rejection

### `{"success": false, "errorMessage": "..."}`

The server rejected the submission but the JSON parsed cleanly. The `errorMessage` field will tell you what went wrong. Common cases:
- Missing required field — check the schema
- Business-rule violation (e.g., total exceeds category limit)
- Duplicate submission — the same application is already pending

### HTTP 500

Server-side error. Either you sent something the server couldn't parse, or there's a backend bug. Try again; if persistent, check the BPM portal manually to see if the submission went through anyway.

## Exit 5 — Network errors

Connection timeout, DNS failure, etc. Check:
- Internet works: `curl https://eform.hkust-gz.edu.cn/`
- VPN / proxy isn't intercepting: try `curl --noproxy '*' ...`
- HKUST servers are up: try the portal in a browser

## Diagnostic flags

For all failures, run with `-v` (verbose) to see the redirect chain and HTTP details:

```bash
python3 scripts/submit.py run --payload my-payload.json -v
```

This prints each redirect URL, status code, and payload structure to stderr, making it easy to pinpoint where the flow breaks.

## Hybrid workflow (recommended for first run)

If the CLI fails and you can't figure out why, do this:

1. Use the browser-based `hkust-rbm-reimbursement` skill to fill and submit the same form once. This proves the data is correct.
2. In the browser's DevTools Network tab, find the `POST .../Post.ashx` request. Copy its JSON request body.
3. Save that JSON to a file (e.g., `captured-payload.json`).
4. Pass it to `submit.py submit --payload captured-payload.json` with the same SSO session.
5. If the CLI accepts the captured payload but rejects your hand-written one, your column names are wrong — diff them against the capture.
SETUP_EOF
echo "wrote troubleshooting.md"
wc -l "/Users/yangenhui/code/Github/yangeh03/HKUST(GZ)-SKILLHUB/skills/hkust-rbm-reimbursement-cli/references/troubleshooting.md"