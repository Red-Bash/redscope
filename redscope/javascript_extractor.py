import os
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse

DEFAULT_UA = "RedScope/1.0 (Passive Recon)"


def _safe_filename(url: str) -> str:
    parsed = urlparse(url)
    name = os.path.basename(parsed.path) or "script.js"
    return name.split("?")[0]


def collect_javascript(html: str, base_url: str, out_dir: str = "output/js") -> dict:
    """
    Extract JavaScript exposed by the landing HTML.

    - Captures inline <script> blocks
    - Downloads external <script src="..."> files

    Returns:
        dict(filename -> javascript_source)

    Also writes collected JS into out_dir for transparency/debugging.
    """
    os.makedirs(out_dir, exist_ok=True)

    soup = BeautifulSoup(html or "", "html.parser")
    collected = {}

    # Inline scripts
    for idx, script in enumerate(soup.find_all("script")):
        if script.string and script.string.strip():
            name = f"inline_{idx}.js"
            code = script.string.strip()
            collected[name] = code
            with open(os.path.join(out_dir, name), "w", encoding="utf-8", errors="ignore") as f:
                f.write(code)

    # External scripts
    for script in soup.find_all("script", src=True):
        src = script.get("src")
        if not src:
            continue

        full_url = urljoin(base_url if base_url.endswith("/") else base_url + "/", src)

        try:
            resp = requests.get(
                full_url,
                timeout=25,
                allow_redirects=True,
                headers={"User-Agent": DEFAULT_UA, "Accept": "*/*"},
            )
            if resp.status_code == 200 and resp.text:
                name = _safe_filename(full_url)
                collected[name] = resp.text
                with open(os.path.join(out_dir, name), "w", encoding="utf-8", errors="ignore") as f:
                    f.write(resp.text)
        except requests.RequestException:
            continue

    return collected

