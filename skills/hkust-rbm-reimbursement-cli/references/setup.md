# Setup

## 1. Install dependencies

```bash
pip3 install requests
```

If you want to use Keychain storage on macOS, no extra dependencies are needed — `security` is a built-in CLI.

## 2. Provide HKUST SSO credentials

The script accepts credentials from any of these sources (highest precedence first):

### CLI flags

```bash
python3 scripts/submit.py login --username myname --password 'mysecret'
```

Useful for one-shot use, but the password will be in your shell history unless you escape it carefully. Not recommended for repeated use.

### Environment variables

```bash
export HKUST_USERNAME=myname
export HKUST_PASSWORD='mysecret'
```

Add to your `~/.zshrc` or `~/.bashrc` if you use this skill often. **Do not commit these to git.**

### macOS Keychain (recommended)

```bash
security add-generic-password -s hkust-bpm-cli -a username -w 'myname'
security add-generic-password -s hkust-bpm-cli -a password -w 'mysecret'
```

After this, just run `python3 scripts/submit.py login` with no flags. The script will fetch from Keychain automatically.

To verify Keychain storage worked:

```bash
security find-generic-password -s hkust-bpm-cli -a username -w
security find-generic-password -s hkust-bpm-cli -a password -w
```

To remove credentials:

```bash
security delete-generic-password -s hkust-bpm-cli -a username
security delete-generic-password -s hkust-bpm-cli -a password
```

## 3. Test the login flow

```bash
python3 scripts/submit.py login -v
```

You should see verbose output walking through the SSO redirect chain, ending with "Session saved to ...". If it errors out, see `troubleshooting.md`.

## 4. Discover the schema

```bash
python3 scripts/submit.py schema --save schema.json
cat schema.json
```

This loads the form page (authenticated) and tries to extract table/column names from the page source. The output also includes a `hardcoded_fallback` block with the best guess for the RBM form's table structure.

## 5. Build your payload

Copy and edit `assets/payload.example.json`:

```bash
cp assets/payload.example.json my-payload.json
$EDITOR my-payload.json
```

See `payload-structure.md` for field-by-field documentation.

## 6. Dry-run, then submit

```bash
python3 scripts/submit.py run --payload my-payload.json --dry-run
python3 scripts/submit.py run --payload my-payload.json
```

Dry-run prints the exact JSON that would be POSTed. Real submission prints the server response.

## Where things live

- Session cookies: `~/.hkust-bpm/session.json` (override with `--session`)
- Schema dump: wherever you point `--save` (default: stdout)
- Payload: your choice of path, passed via `--payload`
