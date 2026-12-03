# Static HTML OG/Twitter meta + openapi reachability for the Vihaan & Tara invite
import os
import re
import requests

BASE_URL = os.environ.get("REACT_APP_BACKEND_URL").rstrip("/")


def _meta(html, key):
    m = re.search(r'<meta[^>]+(?:property|name)="' + re.escape(key) + r'"[^>]+content="([^"]+)"', html)
    return m.group(1) if m else None


def test_og_meta():
    html = requests.get(f"{BASE_URL}/?guest=Priya", timeout=20).text
    assert _meta(html, "og:title") == "Vihaan &amp; Tara · 12-14 Feb 2027 · Udaipur"
    assert _meta(html, "og:description") == "You're invited to three days of colour, music and celebration by the lake."
    assert _meta(html, "twitter:card") == "summary_large_image"
    img = _meta(html, "og:image")
    assert img.startswith("http") and img.endswith("/og/og-image.jpg")
    r = requests.get(img, timeout=20)
    assert r.status_code == 200 and r.headers["content-type"].startswith("image/jpeg")
    # JPEG SOF0 dimensions
    i = r.content.find(b"\xff\xc0")
    h = int.from_bytes(r.content[i + 5:i + 7], "big")
    w = int.from_bytes(r.content[i + 7:i + 9], "big")
    assert (w, h) == (1200, 630)


def test_openapi_reachable():
    assert requests.get(f"{BASE_URL}/api/openapi.json", timeout=20).status_code == 200
