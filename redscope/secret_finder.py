import re

HEADER_KV = re.compile(
    r'''["']([^"']+)["']\s*:\s*["']([^"']{6,500})["']'''
)

FUNCTIONS_CODE = re.compile(
    r'''[\?&]code=([A-Za-z0-9%/_\-=]{6,500})'''
)

JWT = re.compile(
    r'eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9._-]{20,}\.[A-Za-z0-9._-]{20,}'
)

def find_secrets(text: str):
    out = set()
    if not text:
        return out

    for key, val in HEADER_KV.findall(text):
        k = key.lower().replace("_", "-")
        if "api-key" in k or "apikey" in k or "subscription-key" in k or "x-api-key" in k:
            out.add(("API_KEY", val.strip()))
        elif "x-functions-key" in k:
            out.add(("AZURE_FUNCTIONS_KEY", val.strip()))
        elif k == "authorization" and val.lower().startswith("bearer "):
            out.add(("BEARER_TOKEN", val[7:].strip()))

    for v in FUNCTIONS_CODE.findall(text):
        out.add(("AZURE_FUNCTIONS_CODE", v.strip()))

    for v in JWT.findall(text):
        out.add(("JWT", v.strip()))

    return out


