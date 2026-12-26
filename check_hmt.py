import os, sys, requests
from bs4 import BeautifulSoup

BASE = "https://www.hmtwatches.in/"
MODELS = [  # men's Gandaberunda
    "product-1178-hmt-mens-gandaberunda-jgsl-01",
    "product-1252-hmt-mens-gandaberunda-jgsl-01-lbs-1",
    "product-1180-hmt-mens-gandaberunda-jgss-01",
    "product-1215-hmt-mens-gandaberunda-jggl-01-lbs-1",
    "product-1249-hmt-mens-gandaberunda-jggl-01-dark-brown-strap",
    "product-1253-hmt-mens-gandaberunda-jggl-01-black",
]

def status(html):
    """Read only the main product block, not the related-products cards."""
    text = " ".join(BeautifulSoup(html, "html.parser").stripped_strings).lower()
    start = text.find("mrp ", text.find("product detail"))
    end = text.find("dial color", start)
    if start < 0 or end < 0:
        return "unknown"
    block = text[start:end]
    return "out" if "out of stock" in block or "coming soon" in block else "in"

def notify(msg, url=BASE):
    requests.post(f"https://ntfy.sh/{os.environ['NTFY_TOPIC']}", data=msg.encode(),
                  headers={"Title": "HMT Gandaberunda", "Priority": "high", "Click": url},
                  timeout=30).raise_for_status()

def main():
    if "--test" in sys.argv:
        return notify("Test alert: notifications work.")
    failed = []
    for slug in MODELS:
        url = BASE + slug
        try:
            r = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=30)
            r.raise_for_status()
            s = status(r.text)
        except requests.RequestException as e:
            s = f"error: {e}"
        print(slug, s)
        if s == "in":
            notify(f"May be IN STOCK: {slug.split('gandaberunda-')[1].upper()}. Tap to buy.", url)
        elif s != "out":
            failed.append(slug)
    if failed:
        sys.exit(f"Could not check: {failed}")  # GitHub emails you about failed runs

if __name__ == "__main__":
    main()
