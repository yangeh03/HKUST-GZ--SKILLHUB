# First-Time Setup

Before triggering this skill for the first time, make sure all three prerequisites below are met. Each step takes 1–2 minutes.

## 1. Sign into HKUST SSO in Chrome

1. Open Chrome (any profile).
2. Navigate to `https://eform.hkust-gz.edu.cn/`.
3. Sign in with your HKUST(GZ) SSO credentials. The page should land you on the BPM portal without redirecting.
4. Open `https://eform.hkust-gz.edu.cn/BPM/YZSoft/Forms/Post.aspx?pn=Purchase_and_Reimbursement_of_RBM_Thesis_Project` and confirm it loads the form directly (no SSO redirect).

> If you close Chrome or restart it, you'll have to redo step 4 — the SSO session survives Chrome restarts but the form tab itself does not.

## 2. Install the ChatGPT browser extension

This is the bridge that lets Codex drive your Chrome session.

1. In Codex desktop, go to **Settings → Computer use**.
2. Follow the install instructions. You'll be prompted to install the ChatGPT browser extension from the Chrome Web Store.
3. After installation, make sure Chrome is running and the extension icon is visible.
4. Back in Codex, the **Computer use** panel should now list your Chrome instance by name (e.g. `Chrome`, `Chrome (Profile 1)`).

> If you have multiple Chrome profiles, sign into HKUST SSO on the same profile that the extension is connected to. Different profiles have isolated cookie jars.

## 3. Find your Project Supervisor slug

The BPM form's Project Supervisor dropdown uses short slugs, not the supervisor's display name. To find yours:

1. Open the BPM form in Chrome.
2. Right-click the **Project Supervisor** dropdown → **Inspect**.
3. Find the `<option>` element matching your supervisor's name. Read its `value` attribute — that's your slug.

Examples (current as of writing; the list may grow):

| Display name | Slug |
|--------------|------|
| 李岚慧 Lanhui LI | `lanhuili` |
| 陈力 Li CHEN | `chenli` |
| 黄同舸 Tongge HUANG | `tonggehuang` |
| ... | ... |

If your supervisor isn't on the list, the dropdown also has options like `menglinyang` (the Prime Supervisor, who may also serve as Project Supervisor) and `notconfirmedyet` (a placeholder for unassigned).

> **Save this slug** — you'll need to provide it every time you run this skill. (A future version of the skill may cache it; for now just keep a note.)

## Group NO and Group Project Title

These are the same as what's in the RBM project registry. If you don't have them handy, ask your supervisor or check the RBM program materials. The skill does not guess these.

## Verifying everything

Run the skill once with a throwaway purchase spec (you can change the values later). If the form fills without timing out and the screenshot looks right, you're set.

If you hit a problem, see `troubleshooting.md`.
