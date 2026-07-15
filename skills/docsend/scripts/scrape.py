#!/usr/bin/env -S uv run --script
# /// script
# dependencies = ["requests", "PyMuPDF"]
# ///
"""Download a DocSend document as a PDF by scraping the viewer directly.

Works for both plain links (docsend.com/view/<id>) and dataroom document
links (docsend.com/view/<room>/d/<doc>), which the docsend2pdf.com API
cannot handle. Keeps a persistent cookie jar so email verification for a
dataroom carries across documents and sessions.

Usage:
  scrape.py <doc-url> [--out PATH]                 try download with saved session
  scrape.py <doc-url> --request-email ADDR         submit the email gate (sends
                                                   DocSend verification email if
                                                   the link requires one, else
                                                   grants access immediately)
  scrape.py <doc-url> --verify-link URL [--out P]  visit one-time emailed link,
                                                   then download

Exit codes: 0 = PDF saved; 2 = still gated (needs email verification);
3 = could not parse viewer page (HTML dumped next to --out path).
"""

import argparse
import http.cookiejar
import re
import sys
from pathlib import Path

import fitz  # PyMuPDF
import requests

COOKIES = Path.home() / ".cache" / "docsend" / "cookies.txt"
UA = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
)


def make_session():
    COOKIES.parent.mkdir(parents=True, exist_ok=True)
    jar = http.cookiejar.MozillaCookieJar(str(COOKIES))
    if COOKIES.exists():
        jar.load(ignore_discard=True, ignore_expires=True)
    s = requests.Session()
    s.cookies = jar
    s.headers["User-Agent"] = UA
    return s, jar


def save(jar):
    jar.save(ignore_discard=True, ignore_expires=True)


def request_email(s, jar, url, email):
    r = s.get(url, timeout=60)
    m = re.search(r'name="authenticity_token" value="([^"]+)"', r.text)
    if not m:
        if "link_auth_form" not in r.text:
            print("No email gate on this link — try downloading directly.")
            return
        sys.exit("Auth form present but no authenticity_token found.")
    r = s.post(
        url,
        data={
            "_method": "patch",
            "authenticity_token": m.group(1),
            "link_auth_form[email]": email,
            "link_auth_form[timezone_offset]": "240",
        },
        timeout=60,
    )
    save(jar)
    if "emailed a link" in r.text.lower():
        print(f"VERIFICATION EMAIL SENT to {email} — get the link and rerun with --verify-link.")
    else:
        print(f"Gate response HTTP {r.status_code}: {r.text[:200]}")
        print("No verification email mentioned — access may have been granted; try downloading.")


def download(s, jar, url, out):
    r = s.get(url, timeout=60)
    if "link_auth_form" in r.text:
        print("GATED — email verification required. Run with --request-email, then --verify-link.")
        sys.exit(2)
    nums = [int(n) for n in re.findall(r'data-pagenum="(\d+)"', r.text)]
    if not nums:
        dump = Path(out).with_suffix(".html")
        dump.write_text(r.text)
        print(f"Could not find pages in viewer HTML; dumped to {dump}")
        sys.exit(3)
    pages = max(nums)
    print(f"{pages} pages")

    doc = fitz.open()
    for i in range(1, pages + 1):
        meta = s.get(
            f"{url}/page_data/{i}",
            timeout=60,
            headers={"X-Requested-With": "XMLHttpRequest", "Accept": "application/json"},
        )
        meta.raise_for_status()
        img = s.get(meta.json()["imageUrl"], timeout=120)
        img.raise_for_status()
        pix = fitz.Pixmap(img.content)
        page = doc.new_page(width=pix.width, height=pix.height)
        page.insert_image(page.rect, pixmap=pix)
        print(f"  page {i}/{pages}", flush=True)

    doc.save(out, deflate=True)
    save(jar)
    print(f"SAVED {out} ({pages} pages)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("url")
    ap.add_argument("--out", default="/tmp/docsend_download.pdf")
    ap.add_argument("--request-email")
    ap.add_argument("--verify-link")
    args = ap.parse_args()

    url = args.url.rstrip("/").split("?")[0]
    s, jar = make_session()

    if args.request_email:
        request_email(s, jar, url, args.request_email)
        return

    if args.verify_link:
        r = s.get(args.verify_link, timeout=60, allow_redirects=True)
        save(jar)
        print(f"verify visit: HTTP {r.status_code} -> {r.url}")
        if "token_expired=true" in r.url or "reverify=true" in r.url:
            print("Verification link expired or already used — request a fresh email.")
            sys.exit(2)

    download(s, jar, url, args.out)


if __name__ == "__main__":
    main()
