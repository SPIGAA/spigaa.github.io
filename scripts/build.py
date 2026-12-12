#!/usr/bin/env python3
"""Build the site into dist/ by filling {{VARIABLES}} in index.html.

Values come from environment variables. In GitHub Actions they come from
Settings > Secrets and variables > Actions > Variables (see README).
To test locally, copy .env.example to .env and run:

    python3 scripts/build.py
"""
import html
import os
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"


def load_env_file(path):
    """Lê um arquivo .env simples (CHAVE=valor), sem sobrescrever o ambiente."""
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


def env(name, default=""):
    return (os.environ.get(name) or "").strip() or default


def fail(msg):
    sys.exit(f"ERROR: {msg}")


load_env_file(ROOT / ".env")

email = env("CONTACT_EMAIL")
repo = env("REPO_URL").rstrip("/")
missing = [n for n, v in (("CONTACT_EMAIL", email), ("REPO_URL", repo)) if not v]
if missing:
    fail("set the following variable(s): " + ", ".join(missing) +
         " (Settings > Secrets and variables > Actions > Variables).")

releases = env("RELEASES_URL", repo + "/releases/latest")
values = {
    "CONTACT_EMAIL": email,
    "REPO_URL": repo,
    "INSTAGRAM_URL": env("INSTAGRAM_URL"),  # optional: if empty, button is omitted
    "RELEASES_URL": releases,
    "DOWNLOAD_BASE_URL": env("DOWNLOAD_BASE_URL", repo + "/releases/latest/download/").rstrip("/") + "/",
    "WINDOWS_URL": env("WINDOWS_URL", releases),
    "WINDOWS_PORTABLE_URL": env("WINDOWS_PORTABLE_URL", env("WINDOWS_URL", releases)),
    "LINUX_URL": env("LINUX_URL", releases),
    "LINUX_TARGZ_URL": env("LINUX_TARGZ_URL", env("LINUX_URL", releases)),
    "IOS_URL": env("IOS_URL", releases),
    "MAC_URL": env("MAC_URL", releases),
}

if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
    fail(f"CONTACT_EMAIL does not look like a valid email: {email!r}")
for name, value in values.items():
    if name.endswith("_URL") and value and not value.startswith(("https://", "http://")):
        fail(f"{name} must start with https:// (current value: {value!r})")

if DIST.exists():
    shutil.rmtree(DIST)
DIST.mkdir()
shutil.copytree(ROOT / "assets", DIST / "assets")

page = (ROOT / "index.html").read_text(encoding="utf-8")

# Optional blocks: <!-- if:NAME --> ... <!-- endif --> (removed if NAME is empty)
page = re.sub(
    r"<!--\s*if:(\w+)\s*-->(.*?)<!--\s*endif\s*-->",
    lambda m: m.group(2) if values.get(m.group(1)) else "",
    page,
    flags=re.S,
)


def fill(m):
    name = m.group(1)
    if name not in values:
        fail(f"unknown variable in index.html: {{{{{name}}}}}")
    return html.escape(values[name], quote=True)


page = re.sub(r"\{\{\s*(\w+)\s*\}\}", fill, page)
(DIST / "index.html").write_text(page, encoding="utf-8")
print(f"Site built at {DIST}")
