# HKUST(GZ)-SKILLHUB

**Languages:** [English](README.md) | [简体中文](README.zh-CN.md)

A community-curated hub of **Codex skills** for the HKUST(GZ) community — students, faculty, alumni, and staff.

Each skill is a small, focused set of instructions (and optional scripts/assets) that teaches Codex how to handle a specific task: filling out a BPM reimbursement form, querying the campus library catalog, drafting a thesis-style cover letter, etc. Drop a skill folder into your local Codex skills directory and it's immediately available alongside the built-in ones.

## Why this exists

HKUST(GZ) has its own set of repetitive digital workflows — the BPM form system, the SSO flow, the IT helpdesk tickets, the library proxies, the Canvas / Panopto quirks, the PhD/MPhil paperwork templates. Most of these can be automated with Codex + a few well-written instructions. This hub collects those instructions in one place so:

- You don't reinvent the wheel every semester.
- A fix made by one student helps everyone.
- The community can audit what's safe to run.

## Repository layout

```
.
├── README.md                          # this file
├── LICENSE                            # MIT
├── skills/
│   ├── README.md                      # skill catalog + how-to-add guide
│   ├── hkust-rbm-reimbursement/       # first skill — BPM reimbursement form filler
│   │   ├── SKILL.md
│   │   ├── references/
│   │   │   ├── setup.md
│   │   │   ├── field-map.md
│   │   │   └── troubleshooting.md
│   │   └── assets/
│   │       └── profile.example.json
│   └── <your-skill>/                  # future skills live here
└── .gitignore
```

## Quick start — install a skill

```bash
# 1. Clone the hub
git clone https://github.com/yangeh03/HKUST\(GZ\)-SKILLHUB.git ~/code/hkustgz-skillhub
cd ~/code/hkustgz-skillhub

# 2. Pick the skill(s) you want and symlink them into Codex's skills directory
ln -s "$(pwd)/skills/hkust-rbm-reimbursement" ~/.codex/skills/

# 3. Restart Codex (or trigger the skill via @skills)
```

After that, Codex picks up the skill automatically — you can trigger it by saying things like "帮我填 RBM 报销" or "fill my RBM reimbursement form".

## Quick start — add a new skill

See [`skills/README.md`](./skills/README.md) for the full guide. Short version:

1. Create `skills/<your-skill-name>/` with a valid `SKILL.md`.
2. Optionally add `references/` and `assets/`.
3. Validate with the bundled validator:
   ```bash
   python3 ~/.codex/skills/.system/skill-creator/scripts/quick_validate.py skills/<your-skill-name>/
   ```
4. Add a row to the catalog table in `skills/README.md`.
5. Commit + open a PR (or push directly if you have write access).

## Conventions

- **Don't fabricate user-specific data.** Skills must ask for student numbers, slugs, etc. — never hardcode them.
- **Confirmation before destructive actions.** No skill should click Submit / Send / Delete without an explicit user confirmation step.
- **Document failure modes.** Other students will hit the same errors you did; write them down in `references/troubleshooting.md`.
- **Respect privacy.** Don't commit real student numbers, supervisor names, or financial details. Use placeholders in examples.
- **Skill scope is narrow.** One skill = one workflow. Split rather than expand.

## Community & contributions

Issues and PRs are welcome. If you're at HKUST(GZ) and wrote a Codex skill for a campus workflow that isn't here yet, please open a PR — that's how this hub grows.

## License

MIT — see [`LICENSE`](./LICENSE). Use freely; attribution appreciated.

## Disclaimer

Skills in this hub are contributed by community members and not officially endorsed by HKUST(GZ). Always double-check form submissions, especially ones involving approvals or money, before clicking Submit.
