#!/usr/bin/env python3
"""
RedScope v1.0.0

Passive CLI tool for frontend reconnaissance.

RedScope analyzes publicly accessible frontend assets (HTML, JavaScript, headers)
to identify potential HTTP endpoints and exposed secrets.

This tool does NOT:
- Execute JavaScript
- Bypass authentication
- Perform exploitation

Intended for authorized security testing and educational purposes.
"""

import argparse
import os

from redscope.banner import show_banner
from redscope.http_fetcher import fetch_html
from redscope.headers_collector import collect_headers
from redscope.javascript_extractor import collect_javascript
from redscope.endpoint_extractor import extract_endpoints
from redscope.secret_finder import find_secrets

OUTPUT_DIR = "output"


def ensure_dirs() -> None:
    """Ensure output directories exist."""
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    os.makedirs(os.path.join(OUTPUT_DIR, "js"), exist_ok=True)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="RedScope v1.0.0 | Passive Frontend Recon"
    )
    parser.add_argument(
        "-u",
        "--url",
        required=True,
        help="Target base URL (e.g., https://target.example)",
    )
    args = parser.parse_args()
    base_url = args.url.rstrip("/")

    show_banner()
    ensure_dirs()

    print(f"[+] Target set to: {base_url}")

    # 1) Fetch landing HTML
    print("[*] Fetching landing HTML...")
    html, final_url, status = fetch_html(base_url)

    if not html:
        print("[!] Failed to retrieve HTML. Aborting.")
        return

    with open(os.path.join(OUTPUT_DIR, "landing.html"), "w", encoding="utf-8", errors="ignore") as f:
        f.write(html)

    print(f"    -> Status: {status}")
    print(f"    -> Final URL: {final_url}")
    print(f"    -> HTML size: {len(html)} bytes")

    # 2) Collect headers
    print("[*] Collecting HTTP headers...")
    headers = collect_headers(final_url)
    with open(os.path.join(OUTPUT_DIR, "headers.txt"), "w", encoding="utf-8", errors="ignore") as f:
        for k, v in headers.items():
            f.write(f"{k}: {v}\n")

    # 3) Collect JavaScript
    print("[*] Collecting JavaScript files...")
    js_blobs = collect_javascript(html, final_url, out_dir=os.path.join(OUTPUT_DIR, "js"))
    print(f"    -> {len(js_blobs)} JavaScript blobs collected")

    # 4) Analyze
    print("[*] Analyzing JavaScript content...")
    all_endpoints = set()
    all_secrets = set()

    for name, code in js_blobs.items():
        if not code:
            continue

        eps = extract_endpoints(code, base_url=final_url)
        all_endpoints.update(eps)

        secs = find_secrets(code)
        for stype, val in secs:
            all_secrets.add((name, stype, val))

    # 5) Write endpoints
    with open(os.path.join(OUTPUT_DIR, "endpoints.txt"), "w", encoding="utf-8", errors="ignore") as f:
        for base, method, raw, full in sorted(all_endpoints):
            f.write(f"{base} | {method:7} | {raw} | {full}\n")
    print(f"[+] Endpoints found: {len(all_endpoints)}")

    # 6) Write secrets
    with open(os.path.join(OUTPUT_DIR, "secrets.txt"), "w", encoding="utf-8", errors="ignore") as f:
        for src, stype, val in sorted(all_secrets):
            f.write(f"[{stype}] {val}  (source: {src})\n")
    print(f"[+] Secret candidates found: {len(all_secrets)}")

    print("\n[✓] Analysis complete. Results saved under ./output/")


if __name__ == "__main__":
    main()

