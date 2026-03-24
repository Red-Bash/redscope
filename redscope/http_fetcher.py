import requests

DEFAULT_UA = "RedScope/1.0 (Passive Recon)"


def fetch_html(url: str):
    """
    Fetch landing HTML from a target URL.

    Returns:
        (html_text: str, final_url: str, status_code: int)

    Notes:
    - Follows redirects
    - Does NOT execute JavaScript
    """
    try:
        resp = requests.get(
            url,
            timeout=20,
            allow_redirects=True,
            headers={
                "User-Agent": DEFAULT_UA,
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            },
        )
        return resp.text or "", str(resp.url), int(resp.status_code)
    except requests.RequestException:
        return "", url, 0

