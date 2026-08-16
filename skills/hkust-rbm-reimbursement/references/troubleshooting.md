# Troubleshooting

Common failure modes and how to recover. Try these in order.

## 1. "Chrome browser is unavailable" / no Chrome instance in Codex

**Symptom:** `agent.browsers.list()` does not include a Chrome entry.

**Cause:** The ChatGPT browser extension is not installed, or Chrome is not running.

**Fix:**
1. Confirm Chrome is running.
2. Codex desktop → Settings → Computer use → reinstall the extension.
3. Reload Codex.

## 2. "Browser extension not connected" / `chrome.tabs.list()` returns empty

**Symptom:** Code reaches `chrome.tabs.list()` but the list is empty even though Chrome has tabs.

**Cause:** Chrome was restarted since you last connected the extension, so the connection dropped.

**Fix:**
1. Reload Codex (or trigger the skill again) — it'll reconnect to Chrome.
2. Verify the extension icon is visible in Chrome (top-right).

## 3. BPM tab disappears after Chrome restart

**Symptom:** The form was filled, you walked away, came back to find the BPM tab gone.

**Cause:** Chrome was restarted. Browser instance ID changes on restart; previously claimed tabs are lost.

**Fix:**
1. Open the BPM URL again: `https://eform.hkust-gz.edu.cn/BPM/YZSoft/Forms/Post.aspx?pn=Purchase_and_Reimbursement_of_RBM_Thesis_Project`
2. Sign into HKUST SSO if prompted.
3. Trigger the skill again. The skill will detect the new tab via `chrome.user.openTabs()` and `claimTab` it.

> Tip: while the form is being filled, leave Chrome alone. Don't open DevTools, don't restart, don't close the tab.

## 4. "Tab not found: <id>" right after `tabs.get(id)`

**Symptom:** First `get()` succeeds, second one in the next call fails with "Tab not found".

**Cause:** The tab binding is per-call. It does not persist between `mcp__node_repl__js` invocations.

**Fix:** Always re-bind inside the same block as the action. Pattern:
```js
const myTab = await chrome.tabs.get(tabId);  // do NOT hoist this to a shared var
const pw = myTab.playwright;
const frame = pw.frameLocator('iframe[id="ext-77_frm"]');
// ... your action here
```

## 5. "Timeout after 3000ms" / selector deadline exceeded

**Symptom:** `frame.locator(...).evaluate(...)` times out at 3 seconds.

**Cause 1:** The iframe content is slow to load. The BPM form is a heavy YZSoft/ExtJS app.

**Cause 2:** The iframe is cross-origin so outer-page `evaluate` cannot reach it (but `frameLocator` should still work).

**Fix:**
1. Add `await pw.waitForTimeout(500)` before the operation to let the iframe settle.
2. For `fill`, retry with `{timeout: 8000}` if needed.
3. If it persists, take a screenshot to see what state the page is actually in. The BPM form may have shown a validation modal that's blocking the underlying iframe.

## 6. `Data format error! Value "..." is not a valid "String"` on Submit

**Symptom:** Submit click triggers a `Prompt` modal showing this message, naming a specific field's value.

**Cause (most likely):** That field's value exceeded `maxlength="100"`. The textarea silently truncated client-side but the server enforces the limit.

**Fix:**
1. Note which field the modal names.
2. Trim that field's value to ≤ 100 characters (see `field-map.md` for guidance on how to abbreviate).
3. Re-fill and retry Submit.

**Cause (less likely):** Special character serialization. Try removing `+`, quotes, backslashes from the value.

**Cause (rare):** Field type mismatch — if a numeric field has non-numeric content, the same error can appear. Re-check the field type before refilling.

## 7. Total Price / Sum Total stuck at 0

**Symptom:** After filling qty + unit, `ext-element-69` reads `0.00` and `ext-element-16` reads `0`.

**Cause:** Auto-calc only fires after the unit-price field loses focus. If you filled everything in one shot, the blur event might not have fired.

**Fix:**
```js
await frame.locator('input#ext-element-68').click();
await frame.locator('input#ext-element-68').fill('');
await frame.locator('input#ext-element-68').type('<unit>');
await frame.locator('input#ext-element-68').press('Tab');
```

## 8. Conditional fields (28..32, 44, etc.) are required but hidden

**Symptom:** Submit fails with errors about fields you can't see on screen.

**Cause:** Your total is ≥ 10000, OR you selected a category that triggers extra justification fields. These fields are usually hidden via `display: none` until the relevant radio is checked.

**Fix:**
1. Scroll the iframe; sometimes the hidden fields are below the visible content.
2. Check field visibility: `await frame.locator('#ext-element-28').evaluate(el => getComputedStyle(el).display)` — if it's not `"none"`, the field is visible and you need to fill it.
3. Ask the user to write the justification text. Templates for market-research comparisons, credentials, etc. are NOT pre-filled because they vary widely per purchase.

## 9. SSO session expired mid-fill

**Symptom:** Form fields stop accepting input, or page navigates to SSO login.

**Cause:** HKUST SSO session timed out (idle timeout is typically 30 min – 2 hr).

**Fix:**
1. Tell the user: "Your HKUST SSO session expired. Please reload the BPM form, sign in again, and tell me to continue."
2. Resume from the last filled state. The form should keep the values you entered (auto-save is enabled in YZSoft).

## 10. The dropdown for Project Supervisor doesn't include my supervisor

**Symptom:** `selectOption('<your-slug>')` fails because no `<option value="<your-slug>">` exists.

**Cause:** Either (a) the slug is wrong (most common — see setup.md to find the real one), or (b) your supervisor hasn't been added to the BPM roster yet. Talk to your supervisor / RBM program office.

**Fix:**
1. Re-inspect the dropdown to find the right slug.
2. If truly missing, pick `notconfirmedyet` and flag to the user that they need to update RBM admin records before submission.
