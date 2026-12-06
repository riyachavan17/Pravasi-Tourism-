"""Download real photos for every trip that has no cover image yet.

Run on a computer with internet access, from the project folder:
    python scripts/fetch_images.py

Photos come from Wikimedia Commons (free licences), searched by trip place name.
They are saved to static/uploads/ and linked to the package in the database.
Check each licence/credit on https://commons.wikimedia.org before using photos commercially,
or replace any photo later from Admin > Edit package.
"""
import json, os, sqlite3, ssl, sys, urllib.parse, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from dotenv import load_dotenv  # noqa: E402
load_dotenv(os.path.join(ROOT, ".env"))  # same settings (DATABASE_PATH) as app.py
import db  # noqa: E402
db.init(os.environ.get("ADMIN_USERNAME", "admin"), os.environ.get("ADMIN_PASSWORD", "admin12345"))  # make sure tables exist

API = "https://commons.wikimedia.org/w/api.php"
UA = {"User-Agent": "PravasiTourismImageFetcher/1.0 (local setup script)"}
QUERIES = {  # slug -> Commons search phrases, tried in order
    "kedarkantha-winter-trek": ["Kedarkantha", "Kedarkantha trek snow", "Sankri Uttarakhand"],
    "kashmir-great-lakes-trek": ["Vishansar Lake", "Krishansar Lake", "Gangabal Lake", "Gadsar Lake"],
    "kalsubai-sunrise-weekend": ["Kalsubai"],
    "pavna-lake-camping": ["Pavana Lake", "Pawna Lake Lonavala", "Tung fort Pawna"],
    "goa-beach-group-tour": ["Baga Beach Goa", "Anjuna Beach Goa", "Palolem Beach"],
    "kerala-backwaters-group-tour": ["Alappuzha backwaters houseboat", "Kerala backwaters", "Munnar tea plantation"],
}

try:  # certifi has up-to-date root certificates (fixes "certificate has expired" on some Windows PCs)
    import certifi
    CTX = ssl.create_default_context(cafile=certifi.where())
except ImportError:
    sys.exit("Run this once first:  pip install certifi   then run the script again.")

def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30, context=CTX) as r:
        return r.read()

def find(term):
    qs = urllib.parse.urlencode(dict(action="query", format="json", generator="search", gsrsearch=term + " filetype:bitmap",
        gsrnamespace=6, gsrlimit=8, prop="imageinfo", iiprop="url|mime|size", iiurlwidth=1400))
    pages = json.loads(get(API + "?" + qs)).get("query", {}).get("pages", {})
    for p in sorted(pages.values(), key=lambda x: x.get("index", 99)):
        ii = (p.get("imageinfo") or [{}])[0]
        if ii.get("mime") == "image/jpeg" and ii.get("width", 0) >= 1000 and ii.get("width", 0) > ii.get("height", 1):
            return ii.get("thumburl") or ii["url"], p["title"]
    return None, None

def main():
    os.makedirs(os.path.join(ROOT, "static", "uploads"), exist_ok=True)
    c = db.connect()
    print("Database:", db.DB_PATH)
    for slug, terms in QUERIES.items():
        row = c.execute("SELECT id, image FROM packages WHERE slug=?", (slug,)).fetchone()
        if not row or row["image"]:
            continue
        for t in terms:
            try:
                url, title = find(t)
                if not url:
                    continue
                name = slug + ".jpg"
                with open(os.path.join(ROOT, "static", "uploads", name), "wb") as f:
                    f.write(get(url))
                c.execute("UPDATE packages SET image=? WHERE id=?", (name, row["id"]))
                c.commit()
                print(f"OK   {slug}: {title}")
                break
            except Exception as e:  # network hiccup: try the next phrase
                print(f"warn {slug} ({t}): {e}")
        else:
            print(f"MISS {slug}: add a photo from Admin > Edit package")
    c.close()

if __name__ == "__main__":
    main()
