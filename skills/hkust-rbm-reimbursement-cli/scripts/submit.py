#!/usr/bin/env python3
"""
HKUST(GZ) BPM RBM Reimbursement — CLI submitter.

Submits the BPM form `Purchase_and_Reimbursement_of_RBM_Thesis_Project`
without a browser, by walking the HKUST SSO login + OIDC callback chain and
POSTing the JSON payload to the YZSoft `Post.ashx` REST endpoint.

Subcommands:
  login                  Authenticate and save session cookies.
  schema                 Load the form and print/discover the table/column schema.
  submit                 Submit a payload file (requires an existing session).
  run                    login + submit in one step (most common).
  probe                  Login, load form, print what would be sent, exit (no submit).

Required environment (or --username/--password flags):
  HKUST_USERNAME         short username (without @hkust-gz.edu.cn)
  HKUST_PASSWORD         SSO password

Or credentials can be stored in macOS Keychain:
  security add-generic-password -s hkust-bpm-cli -a USERNAME -w '...'

Session storage:
  Default: ~/.hkust-bpm/session.json
  Override: --session PATH

Payload:
  JSON file with the structure documented in references/field-map.md.
  See assets/payload.example.json for a working example.

Exit codes:
  0   success
  1   usage / config error
  2   auth error
  3   form schema / payload error
  4   server-side rejection
  5   network error
"""

import argparse
import json
import os
import re
import sys
import urllib.parse
from pathlib import Path

try:
    import requests
except ImportError:
    sys.stderr.write("Missing dependency: requests. Install with: pip3 install requests\n")
    sys.exit(1)

DEFAULT_FORM_URL = (
    "https://eform.hkust-gz.edu.cn/BPM/YZSoft/Forms/Post.aspx"
    "?pn=Purchase_and_Reimbursement_of_RBM_Thesis_Project"
)
SSO_BASE = "https://sso.hkust-gz.edu.cn"
BPM_BASE = "https://eform.hkust-gz.edu.cn"
POST_ENDPOINT = "/BPM/YZSoft.Services.REST/BPM/Post.ashx"
SCHEMA_ENDPOINT = "/BPM/YZSoft.Services.REST/BPM/FormDataProvider.ashx"


# ---------- Credential resolution ----------

def read_credentials(args):
    """Resolve username/password from flags > env > macOS Keychain > error."""
    username = args.username or os.environ.get("HKUST_USERNAME")
    password = args.password or os.environ.get("HKUST_PASSWORD")

    if not username or not password:
        # Try macOS Keychain
        try:
            import subprocess
            if not username:
                r = subprocess.run(
                    ["security", "find-generic-password", "-s", "hkust-bpm-cli", "-a", "username", "-w"],
                    capture_output=True, text=True, check=True,
                )
                username = r.stdout.strip()
            if not password:
                r = subprocess.run(
                    ["security", "find-generic-password", "-s", "hkust-bpm-cli", "-a", "password", "-w"],
                    capture_output=True, text=True, check=True,
                )
                password = r.stdout.strip()
        except (subprocess.CalledProcessError, FileNotFoundError):
            pass

    if not username or not password:
        sys.stderr.write(
            "ERROR: credentials missing. Set HKUST_USERNAME/HKUST_PASSWORD env vars, "
            "pass --username/--password, or store in macOS Keychain:\n"
            "  security add-generic-password -s hkust-bpm-cli -a username -w 'yourname'\n"
            "  security add-generic-password -s hkust-bpm-cli -a password -w 'yourpass'\n"
        )
        sys.exit(1)
    return username, password


# ---------- Session persistence ----------

def session_path(args):
    return Path(args.session).expanduser()


def save_session(path, sess):
    """Persist cookies to a JSON file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "cookies": [
            {"name": c.name, "value": c.value, "domain": c.domain, "path": c.path}
            for c in sess.cookies
        ]
    }
    path.write_text(json.dumps(payload, indent=2))


def load_session(path):
    """Load cookies into a new requests.Session."""
    if not path.exists():
        return None
    data = json.loads(path.read_text())
    sess = requests.Session()
    for c in data["cookies"]:
        sess.cookies.set(c["name"], c["value"], domain=c["domain"], path=c["path"])
    return sess


# ---------- SSO login flow ----------

CSRF_RE = re.compile(r'name="__RequestVerificationToken"[^>]*value="([^"]+)"', re.S)
RETURNURL_RE = re.compile(r'name="ReturnUrl"[^>]*value="([^"]+)"', re.S)


def login(username, password, verbose=False):
    """Walk the SSO + OIDC chain and return an authenticated requests.Session."""
    sess = requests.Session()

    def log(msg):
        if verbose:
            sys.stderr.write(f"[login] {msg}\n")

    # Step 1: hit the BPM URL, get bounced to /BPM/YZSoft/login/2020
    log("GET " + DEFAULT_FORM_URL)
    r = sess.get(DEFAULT_FORM_URL, allow_redirects=True, timeout=30)
    log(f"  → {r.url}")

    # Step 2: the chain ends at the SSO login page
    if "/Account/Login" not in r.url and "sso.hkust-gz.edu.cn" not in r.url:
        sys.stderr.write(f"ERROR: expected to land on SSO login page, got {r.url}\n")
        sys.exit(2)

    # Extract the CSRF token and the ReturnUrl that login will echo back
    token_m = CSRF_RE.search(r.text)
    ret_m = RETURNURL_RE.search(r.text)
    if not token_m or not ret_m:
        sys.stderr.write("ERROR: could not find __RequestVerificationToken / ReturnUrl on SSO login page\n")
        sys.exit(2)
    token = token_m.group(1)
    return_url = ret_m.group(1)

    # Step 3: POST credentials. The login form action="" posts to the same URL.
    login_post_url = r.url
    log(f"POST {login_post_url}")
    data = {
        "Username": username,
        "Password": password,
        "RememberLogin": "true",
        "RememberLogin": "false",  # the form has two; last one wins
        "__RequestVerificationToken": token,
        "ReturnUrl": return_url,
    }
    r = sess.post(
        login_post_url,
        data=data,
        allow_redirects=True,
        timeout=30,
        headers={"Referer": login_post_url},
    )
    log(f"  → {r.url}  (status {r.status_code})")

    # Step 4: check we ended up back at the BPM app
    if "eform.hkust-gz.edu.cn" not in r.url or "/BPM/YZSoft/Forms/Post.aspx" not in r.url:
        # Common failure modes: bad creds, or SSO added MFA
        if "Login" in r.url:
            sys.stderr.write("ERROR: login failed (still on login page — wrong password or MFA required)\n")
            sys.exit(2)
        sys.stderr.write(f"ERROR: unexpected post-login URL: {r.url}\n")
        sys.exit(2)

    return sess


# ---------- Schema discovery ----------

def discover_schema(sess, verbose=False):
    """Load the form page and try to extract the table/column schema.

    YZSoft embeds the schema either as inline JSON in a script tag, or returned
    by a separate `/XForm/{appname}.json` endpoint. We try a few approaches.
    """
    def log(msg):
        if verbose:
            sys.stderr.write(f"[schema] {msg}\n")

    # The form is inside an iframe; we need the iframe URL.
    log("GET form Post.aspx")
    r = sess.get(DEFAULT_FORM_URL, timeout=30)
    log(f"  → {r.status_code}, {len(r.text)} bytes")

    # Look for the iframe src in the page
    ifr_re = re.compile(r'<iframe[^>]*id="ext-77_frm"[^>]*src="([^"]+)"', re.S)
    ifr_m = ifr_re.search(r.text)
    if not ifr_m:
        # Try alt attribute ordering
        ifr_re = re.compile(r'<iframe[^>]*src="([^"]+)"[^>]*id="ext-77_frm"', re.S)
        ifr_m = ifr_re.search(r.text)

    if ifr_m:
        iframe_url = ifr_m.group(1)
        if not iframe_url.startswith("http"):
            iframe_url = BPM_BASE + iframe_url
        log(f"Found iframe: {iframe_url[:100]}...")
        ir = sess.get(iframe_url, timeout=30)
        # Look for inline xels definition or similar
        # YZSoft typically has `var xels = ...` or `Ext.create('YZSoft.XForm.Agent', {...})`
        # We extract anything that looks like a table/column mapping
        text = ir.text
    else:
        log("WARN: could not find iframe src; using outer page HTML for schema search")
        text = r.text

    schema = {
        "tables": {},
        "grid": None,
        "_source_url": iframe_url if ifr_m else DEFAULT_FORM_URL,
        "_bytes": len(text),
    }

    # Pattern 1: `TableName: "X", ColumnName: "Y"` style declarations in JS
    decl_re = re.compile(r'TableName\s*[:=]\s*["\']([^"\']+)["\']', re.S)
    col_re = re.compile(r'ColumnName\s*[:=]\s*["\']([^"\']+)["\']', re.S)
    tables = set(decl_re.findall(text))
    cols = set(col_re.findall(text))
    schema["tables"]["_candidates"] = sorted(tables)
    schema["tables"]["_column_candidates"] = sorted(cols)

    # Pattern 2: hardcoded mapping for the RBM form (if nothing else found)
    if not tables:
        schema["hardcoded_fallback"] = {
            "note": "Schema discovery failed; using known mapping for RBM form v1.3",
            "fields": {
                "InfoLessTenThousandFlag": {"table": "Form", "column": "InfoLessTenThousandFlag", "type": "bool"},
                "InfoBelongTo": {"table": "Form", "column": "InfoBelongTo", "type": "string"},
                "ProjectSupervisor": {"table": "Form", "column": "ProjectSupervisor", "type": "string"},
                "GroupNO": {"table": "Form", "column": "GroupNO", "type": "string"},
                "GroupProjectTitle": {"table": "Form", "column": "GroupProjectTitle", "type": "string"},
                # Grid row fields — these get written to a separate table, e.g. "PurchaseList"
                "PurchaseList": {
                    "table": "PurchaseList",
                    "row_fields": {
                        "PurchaseDescription": "Description",
                        "PurchaseReason": "Reason",
                        "BrandModel": "BrandModel",
                        "Function": "Function",
                        "UsageFrequency": "UsageFrequency",
                        "PlacementLocation": "PlacementLocation",
                        "Quantity": "Quantity",
                        "UnitPrice": "UnitPrice",
                        "TotalPrice": "TotalPrice",
                    }
                }
            }
        }

    return schema


# ---------- Payload building ----------

def build_payload_from_formdata(formdata):
    """Wrap user-supplied FormData in the structure Post.ashx expects."""
    return {
        "Header": {"Comment": ""},
        "FormData": formdata,
    }


# ---------- Submit ----------

def submit(sess, payload, verbose=False):
    """POST the payload to Post.ashx."""
    def log(msg):
        if verbose:
            sys.stderr.write(f"[submit] {msg}\n")

    # The endpoint expects JSON; mimic what the browser sends.
    log(f"POST {BPM_BASE}{POST_ENDPOINT}")
    r = sess.post(
        BPM_BASE + POST_ENDPOINT,
        json=payload,
        timeout=60,
        headers={
            "X-Requested-With": "XMLHttpRequest",
            "Content-Type": "application/json; charset=utf-8",
            "Referer": DEFAULT_FORM_URL,
        },
    )
    log(f"  → {r.status_code}, {len(r.text)} bytes")

    # Try to parse JSON; fall back to text
    try:
        return r.status_code, r.json()
    except Exception:
        return r.status_code, {"raw": r.text[:500]}


# ---------- Subcommand handlers ----------

def cmd_login(args):
    u, p = read_credentials(args)
    sess = login(u, p, verbose=args.verbose)
    save_session(session_path(args), sess)
    sys.stderr.write(f"Session saved to {session_path(args)}\n")
    sys.stderr.write(f"Cookies: {len(sess.cookies)} across {len({c.domain for c in sess.cookies})} domain(s)\n")


def cmd_schema(args):
    u, p = read_credentials(args)
    sess = login(u, p, verbose=args.verbose)
    save_session(session_path(args), sess)
    schema = discover_schema(sess, verbose=args.verbose)
    if args.save:
        Path(args.save).write_text(json.dumps(schema, indent=2, ensure_ascii=False))
        sys.stderr.write(f"Schema saved to {args.save}\n")
    else:
        print(json.dumps(schema, indent=2, ensure_ascii=False))


def cmd_submit(args):
    if not session_path(args).exists():
        sys.stderr.write("ERROR: no saved session. Run `submit.py login` first.\n")
        sys.exit(1)
    sess = load_session(session_path(args))
    payload = json.loads(Path(args.payload).read_text())
    code, resp = submit(sess, payload, verbose=args.verbose)
    print(json.dumps({"status": code, "response": resp}, indent=2, ensure_ascii=False))
    sys.exit(0 if code == 200 else 4)


def cmd_run(args):
    u, p = read_credentials(args)
    sess = login(u, p, verbose=args.verbose)
    save_session(session_path(args), sess)
    payload = json.loads(Path(args.payload).read_text())
    if args.dry_run:
        sys.stderr.write("[dry-run] NOT submitting. Payload:\n")
        print(json.dumps(payload, indent=2, ensure_ascii=False))
        return
    code, resp = submit(sess, payload, verbose=args.verbose)
    print(json.dumps({"status": code, "response": resp}, indent=2, ensure_ascii=False))
    sys.exit(0 if code == 200 else 4)


def cmd_probe(args):
    """Login, load form, dump what would be sent. Does not submit."""
    u, p = read_credentials(args)
    sess = login(u, p, verbose=args.verbose)
    save_session(session_path(args), sess)
    schema = discover_schema(sess, verbose=args.verbose)
    sys.stderr.write("=== Schema ===\n")
    print(json.dumps(schema, indent=2, ensure_ascii=False))
    sys.stderr.write(
        "\nNOTE: schema discovery is best-effort. If tables/columns are empty,\n"
        "edit the hardcoded_fallback block in submit.py or capture a payload\n"
        "from the browser skill and pass it via --payload.\n"
    )


# ---------- Main ----------

def main():
    p = argparse.ArgumentParser(
        description="HKUST(GZ) BPM RBM reimbursement CLI submitter",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    p.add_argument("--username", help="HKUST SSO username (or set HKUST_USERNAME)")
    p.add_argument("--password", help="HKUST SSO password (or set HKUST_PASSWORD)")
    p.add_argument("--session", default="~/.hkust-bpm/session.json", help="Path for session cookie storage")
    p.add_argument("--verbose", "-v", action="store_true", help="Verbose logging to stderr")
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("login", help="Authenticate and save session cookies")
    s.set_defaults(func=cmd_login)

    s = sub.add_parser("schema", help="Discover and print the form's table/column schema")
    s.add_argument("--save", help="Save schema to a JSON file")
    s.set_defaults(func=cmd_schema)

    s = sub.add_parser("submit", help="Submit a payload (requires existing session)")
    s.add_argument("--payload", required=True, help="Path to JSON payload file")
    s.set_defaults(func=cmd_submit)

    s = sub.add_parser("run", help="login + submit in one step")
    s.add_argument("--payload", required=True, help="Path to JSON payload file")
    s.add_argument("--dry-run", action="store_true", help="Show what would be sent without actually submitting")
    s.set_defaults(func=cmd_run)

    s = sub.add_parser("probe", help="Login + discover schema, don't submit")
    s.set_defaults(func=cmd_probe)

    args = p.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
