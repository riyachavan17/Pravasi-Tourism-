import os, re, sqlite3, datetime as dt
from werkzeug.security import generate_password_hash
import seed_data as S

ROOT = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.environ.get("DATABASE_PATH") or os.path.join(ROOT, "database", "pravasi.db")

SCHEMA = """
CREATE TABLE IF NOT EXISTS packages(id INTEGER PRIMARY KEY, slug TEXT UNIQUE NOT NULL, name TEXT NOT NULL, destination TEXT,
 category TEXT, kind TEXT DEFAULT 'trek', price INTEGER DEFAULT 0, discount INTEGER DEFAULT 0, days INTEGER DEFAULT 1,
 difficulty TEXT, altitude TEXT, best_time TEXT, summary TEXT, highlights TEXT, itinerary TEXT, inclusions TEXT, exclusions TEXT,
 carry TEXT, info TEXT, cancellation TEXT, faqs TEXT, image TEXT DEFAULT '', images TEXT DEFAULT '', featured INTEGER DEFAULT 0, state TEXT DEFAULT '');
CREATE TABLE IF NOT EXISTS states(id INTEGER PRIMARY KEY, slug TEXT UNIQUE, name TEXT UNIQUE, image TEXT DEFAULT '', tagline TEXT DEFAULT '');
CREATE TABLE IF NOT EXISTS departures(id INTEGER PRIMARY KEY, package_id INTEGER NOT NULL REFERENCES packages(id) ON DELETE CASCADE, date TEXT NOT NULL, seats INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS bookings(id INTEGER PRIMARY KEY, ref TEXT UNIQUE, package_id INTEGER, package_name TEXT, date TEXT, travellers INTEGER,
 name TEXT, phone TEXT, email TEXT, total INTEGER, status TEXT DEFAULT 'Pending', created TEXT);
CREATE TABLE IF NOT EXISTS enquiries(id INTEGER PRIMARY KEY, kind TEXT, name TEXT, contact TEXT, message TEXT, created TEXT);
CREATE TABLE IF NOT EXISTS testimonials(id INTEGER PRIMARY KEY, name TEXT, text TEXT, rating INTEGER DEFAULT 5, package_id INTEGER);
CREATE TABLE IF NOT EXISTS gallery(id INTEGER PRIMARY KEY, filename TEXT, caption TEXT);
CREATE TABLE IF NOT EXISTS admins(id INTEGER PRIMARY KEY, username TEXT UNIQUE, password_hash TEXT);
"""

STATE_NAMES = ["Jammu and Kashmir", "Himachal Pradesh", "Uttarakhand", "Maharashtra", "Goa", "Kerala"]

def infer_state(dest, cat):
    for s in STATE_NAMES:
        if s.lower() in (dest or "").lower():
            return s
    return "International" if cat == "International Tours" else ""

def connect():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    c = sqlite3.connect(DB_PATH)
    c.row_factory = sqlite3.Row
    c.execute("PRAGMA foreign_keys=ON")
    return c

def init(admin_user, admin_password):
    c = connect()
    c.executescript(SCHEMA)
    if "state" not in [r[1] for r in c.execute("PRAGMA table_info(packages)")]:
        c.execute("ALTER TABLE packages ADD COLUMN state TEXT DEFAULT ''")
    if not c.execute("SELECT 1 FROM packages").fetchone():
        today = dt.date.today()
        sat = today + dt.timedelta(days=(5 - today.weekday()) % 7 or 7)
        for p in S.PACKAGES:
            cols = ",".join(p)
            cur = c.execute(f"INSERT INTO packages({cols}) VALUES({','.join('?'*len(p))})", list(p.values()))
            for k in range(4):
                d = sat + dt.timedelta(days=14 * k + cur.lastrowid % 3)
                c.execute("INSERT INTO departures(package_id,date,seats) VALUES(?,?,?)", (cur.lastrowid, d.isoformat(), 10 + (cur.lastrowid * 3 + k * 2) % 9))
        for n, t, r in S.TESTIMONIALS:
            c.execute("INSERT INTO testimonials(name,text,rating) VALUES(?,?,?)", (n, t, r))
    for r in c.execute("SELECT id,destination,category FROM packages WHERE COALESCE(state,'')=''").fetchall():
        c.execute("UPDATE packages SET state=? WHERE id=?", (infer_state(r[1], r[2]), r[0]))
    for (s,) in c.execute("SELECT DISTINCT state FROM packages WHERE state!=''").fetchall():
        c.execute("INSERT OR IGNORE INTO states(slug,name,image,tagline) VALUES(?,?,?,?)", (re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-"), s, "", S.STATE_TAGLINES.get(s, "")))
    if not c.execute("SELECT 1 FROM admins WHERE username=?", (admin_user,)).fetchone():
        c.execute("INSERT INTO admins(username,password_hash) VALUES(?,?)", (admin_user, generate_password_hash(admin_password)))
    c.commit(); c.close()
