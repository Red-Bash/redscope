import requests

DEFAULT_UA = "RedScope/1.0 (Passive Recon)"


def collect_headers(url: str) -> dict:
    """
    Collect HTTP response headers in a passive way.
    Returns a dict of {header: value}.
    """
    try:
        resp = requests.get(
            url,
            timeout=20,
            allow_redirects=True,
            headers={"User-Agent": DEFAULT_UA, "Accept": "*/*"},
        )
        return dict(resp.headers)
    except requests.RequestException:
        return {}

