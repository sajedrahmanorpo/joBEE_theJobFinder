#!/usr/bin/env python3
"""joBEE standalone backup — runs on GitHub Actions every Sunday.

No AI, no Muse: fetches a curated list of official Teletalk recruitment
portals, looks for IT-related posts, deduplicates against state/seen.json,
and emails a minimal Bangla digest via Gmail SMTP.

Secrets (GitHub repo Settings -> Secrets and variables -> Actions):
  JOBEE_SMTP_USER   sender Gmail address
  JOBEE_SMTP_PASS   Gmail app password (16 chars, needs 2-Step Verification)
  JOBEE_RECIPIENTS  comma-separated recipient emails

Dry run:  python3 src/standalone.py --dry-run   (prints email, sends nothing)
"""
import argparse
import hashlib
import html
import json
import os
import re
import smtplib
import ssl
import sys
import urllib.parse
import urllib.request
from datetime import date
from email.message import EmailMessage
from pathlib import Path

# Official Teletalk recruitment portals checked every run.
# Add a portal here when a new organisation starts recruiting via Teletalk.
PORTALS = [
    "bpsc", "bpc", "ndr", "acc", "rda", "bcc", "bb", "nsi", "dghs",
    "dpe", "mopa", "moedu", "mohfw", "railway", "btcl", "desco",
    "dpdc", "wzpdcl", "nesco", "pgcb", "bakhrabad", "titasgas",
    "petrobangla", "bff", "bcb", "buet", "du", "ru", "cu", "ku",
    "sust", "just", "pust", "hstu", "nubtkhulna", "tax23", "rrfrangpur",
]

IT_KEYWORDS = [
    "programmer", "software", "android developer", "web developer",
    "it officer", "ict officer", "computer operator", "data entry",
    "ict instructor", "network", "system administrator", "database",
    "sub-assistant engineer (computer)", "maintenance engineer",
    "কম্পিউটার অপারেটর", "প্রোগ্রামার", "ডাটা এন্ট্রি",
]

STATE = Path(__file__).resolve().parent.parent / "state" / "seen.json"
UA = {"User-Agent": "Mozilla/5.0 (joBEE standalone job checker)"}


def fetch(url: str) -> str:
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=6) as r:
        return r.read(3000000).decode("utf-8", "ignore")


def clean_text(raw_html: str) -> str:
    text = re.sub(r"(?is)<(script|style).*?</\1>", " ", raw_html)
    text = re.sub(r"(?s)<[^>]+>", " ", text)
    return re.sub(r"\s+", " ", html.unescape(text)).strip()


def find_it_posts(portal: str) -> list[dict]:
    """Check one Teletalk portal: homepage -> ongoing circular sub-pages
    -> circular PDF. A portal only resolves while a circular is open."""
    base = f"https://{portal}.teletalk.com.bd/"
    try:
        home = fetch(base)
    except Exception as e:  # no open circular / portal down
        return [{"portal": portal, "error": str(e)[:80], "url": base}]
    posts = []
    # sub-directory links like bpc2026_officer/ (skip assets/external)
    subs = [s for s in re.findall(r'href="([a-zA-Z0-9_]+/)"', home)
            if s not in ("css/", "js/", "images/")]
    for sub in dict.fromkeys(subs):
        page_url = base + sub
        try:
            page = fetch(page_url)
        except Exception:
            continue
        text = clean_text(page)
        deadline = ""
        m = re.search(r"Deadline:?\s*([^\]]{0,60})", text)
        if m:
            deadline = m.group(1).split("Online")[0].strip(" ,")
            years = re.findall(r"20\d\d", deadline)
            if years and int(years[0]) < date.today().year:
                continue  # old circular sub-page, already closed
        # Circular PDFs are usually scanned images, so we cannot reliably
        # read post names. Alert on every NEW circular on a watched portal
        # and let the reader check for IT posts in the official PDF.
        hits = [kw for kw in IT_KEYWORDS if kw in text.lower()]
        snippet = (f"{portal.upper()} — নতুন বিজ্ঞপ্তি"
                   + (f", শেষ তারিখ: {deadline}" if deadline else "")
                   + (f" (IT পদ উল্লেখ আছে: {', '.join(hits[:3])})" if hits
                      else " (IT পদ আছে কিনা PDF দেখে যাচাই করুন)"))
        key = hashlib.sha1(f"{portal}|{sub}|{deadline}".encode()).hexdigest()
        posts.append({"portal": portal, "snippet": snippet,
                      "url": page_url, "key": key})
    return posts


def load_seen() -> set:
    if STATE.exists():
        return set(json.loads(STATE.read_text()).get("seen", []))
    return set()


def save_seen(seen: set) -> None:
    STATE.parent.mkdir(parents=True, exist_ok=True)
    STATE.write_text(json.dumps(
        {"seen": sorted(seen), "updated": str(date.today())},
        ensure_ascii=False, indent=1))


def build_email(new_posts: list[dict], errors: list[dict]) -> tuple[str, str]:
    today = date.today().strftime("%d %B %Y")
    subject = f"joBEE: IT সরকারি চাকরি — {len(new_posts)}টি নতুন বিজ্ঞপ্তি ({today})"
    lines = [
        "আসসালামু আলাইকুম,",
        "",
        "নিচের অফিসিয়াল Teletalk পোর্টালগুলোতে নতুন বিজ্ঞপ্তি পাওয়া গেছে।",
        "এটি joBEE-এর স্বয়ংক্রিয় ব্যাকআপ মেইল — আবেদনের আগে অফিসিয়াল বিজ্ঞপ্তি পড়ে",
        "যোগ্যতা, জেলার স্থায়ী বাসিন্দার শর্ত ও শেষ তারিখ যাচাই করে নিন।",
        "",
    ]
    for p in new_posts:
        lines.append(f"- {p['snippet']}")
        lines.append(f"  লিংক: {p['url']}")
    # unreachable portals simply have no open circular — not worth listing
    lines += ["", "— joBEE"]
    return subject, "\n".join(lines)


def send(subject: str, body: str) -> None:
    user = os.environ["JOBEE_SMTP_USER"]
    password = os.environ["JOBEE_SMTP_PASS"].replace(" ", "")
    recipients = [r.strip() for r in os.environ["JOBEE_RECIPIENTS"].split(",")
                  if r.strip()]
    msg = EmailMessage()
    msg["From"] = f"joBEE <{user}>"
    msg["To"] = ", ".join(recipients)
    msg["Subject"] = subject
    msg.set_content(body)
    ctx = ssl.create_default_context()
    with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=ctx) as s:
        s.login(user, password)
        s.send_message(msg)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true",
                    help="print the email instead of sending")
    args = ap.parse_args()

    seen = load_seen()
    new_posts, errors = [], []
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(max_workers=20) as pool:
        results = pool.map(find_it_posts, PORTALS)
    for portal_posts in results:
        for p in portal_posts:
            if "error" in p:
                errors.append(p)
            elif p["key"] not in seen:
                new_posts.append(p)

    print(f"checked {len(PORTALS)} portals, "
          f"{len(new_posts)} new IT posts, {len(errors)} portals unreachable")
    if not new_posts:
        print("nothing new — no email")
        return 0

    subject, body = build_email(new_posts, errors)
    if args.dry_run:
        print(subject)
        print(body)
        return 0

    send(subject, body)
    seen.update(p["key"] for p in new_posts)
    save_seen(seen)
    print("email sent, state updated")
    return 0


if __name__ == "__main__":
    sys.exit(main())
