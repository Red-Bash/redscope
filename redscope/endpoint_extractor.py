import re
from urllib.parse import urljoin, urlparse

# High-confidence patterns
FETCH_WITH_METHOD = re.compile(
    r'''fetch\(\s*["'`]([^"'`]+)["'`]\s*,\s*\{[^}]*method\s*:\s*["'`](GET|POST|PUT|PATCH|DELETE|OPTIONS)["'`]''',
    re.IGNORECASE | re.DOTALL
)
FETCH_SIMPLE = re.compile(r'''fetch\(\s*["'`]([^"'`]+)["'`]''', re.IGNORECASE)

AXIOS_CALL = re.compile(
    r'''axios\.(get|post|put|delete|patch)\(\s*["'`]([^"'`]+)["'`]''',
    re.IGNORECASE
)

XHR_OPEN = re.compile(
    r'''open\(\s*["'`](GET|POST|PUT|PATCH|DELETE|OPTIONS)["'`]\s*,\s*["'`]([^"'`]+)["'`]''',
    re.IGNORECASE
)

# Fallbacks for bundled/minified code
ABS_URL = re.compile(r'''["'`](https?:\/\/[^"'`\s]+)["'`]''', re.IGNORECASE)
REL_PATH = re.compile(r'''["'`](\/[A-Za-z0-9][A-Za-z0-9_\/\-]{2,}(?:\?[A-Za-z0-9=&_%\-\.]+)?)["'`]''')
NEAR_METHOD = re.compile(r'''["'`](GET|POST|PUT|PATCH|DELETE|OPTIONS)["'`]''', re.IGNORECASE)

NOISE_CONTAINS = (
    "schemas.openxmlformats.org",
    "schemas.microsoft.com",
    "docs.oasis-open.org",
    "purl.org",
    "openoffice.org",
    "aka.ms",
    "macvmlschemauri",
    "169.254.169.254",
)
NOISE_EXT = (".js", ".css", ".png", ".jpg", ".jpeg", ".svg", ".woff", ".woff2", ".ico", ".map")


def _is_noise(s: str) -> bool:
    sl = s.lower()
    if any(x in sl for x in NOISE_CONTAINS):
        return True
    if sl.endswith(NOISE_EXT):
        return True
    return False


def _same_host(base_url: str, abs_url: str) -> bool:
    try:
        b = urlparse(base_url)
        u = urlparse(abs_url)
        return (u.scheme in ("http", "https")) and (u.netloc == b.netloc)
    except Exception:
        return False


def _infer_method(js: str, start: int, end: int) -> str:
    window = js[max(0, start - 120): min(len(js), end + 120)]
    m = NEAR_METHOD.search(window)
    return m.group(1).upper() if m else "UNKNOWN"


def _add(out: set, base_url: str, method: str, raw: str):
    if raw.startswith("http://") or raw.startswith("https://"):
        full = raw
    else:
        full = urljoin(base_url.rstrip("/") + "/", raw.lstrip("/"))
    out.add((base_url, method.upper(), raw, full))


def extract_endpoints(js_code: str, base_url: str):
    """
    Returns set of tuples: (base_url, method, raw, full_url)
    """
    out = set()

    # High-confidence
    for path, method in FETCH_WITH_METHOD.findall(js_code):
        if not _is_noise(path):
            _add(out, base_url, method, path)

    for method, path in AXIOS_CALL.findall(js_code):
        if not _is_noise(path):
            _add(out, base_url, method, path)

    for method, path in XHR_OPEN.findall(js_code):
        if not _is_noise(path):
            _add(out, base_url, method, path)

    for path in FETCH_SIMPLE.findall(js_code):
        if not _is_noise(path):
            _add(out, base_url, "UNKNOWN", path)

    # Fallback: absolute URLs (same host only)
    for url in ABS_URL.findall(js_code):
        if _is_noise(url):
            continue
        if _same_host(base_url, url):
            _add(out, base_url, _infer_method(js_code, js_code.find(url), js_code.find(url) + len(url)), url)

    # Fallback: relative paths
    for m in REL_PATH.finditer(js_code):
        raw = m.group(1)
        if _is_noise(raw):
            continue
        _add(out, base_url, _infer_method(js_code, m.start(1), m.end(1)), raw)

    return out

