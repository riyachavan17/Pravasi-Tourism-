import os, re, uuid, secrets, sqlite3, datetime as dt
from functools import wraps
from flask import Flask, g, render_template, request, redirect, url_for, session, flash, abort
from werkzeug.security import check_password_hash
from werkzeug.utils import secure_filename
from dotenv import load_dotenv

load_dotenv()
import db as database

BASE = os.path.dirname(os.path.abspath(__file__))
app = Flask(__name__)
app.config.update(SECRET_KEY=os.environ.get("SECRET_KEY", "dev-only-change-me"), MAX_CONTENT_LENGTH=16 * 1024 * 1024,
                  SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Lax")
UPLOADS = os.path.join(BASE, "static", "uploads")
os.makedirs(UPLOADS, exist_ok=True)
WA = os.environ.get("WHATSAPP_NUMBER", "917774879396")

CATS = {  # url slug: (page title, category name stored in database)
    "winter-treks": ("Winter Treks", "Winter Treks"),
    "himalayan-treks": ("Himalayan Treks", "Himalayan Treks"),
    "weekend-getaways": ("Weekend Getaways", "Weekend Treks"),
    "camping": ("Camping Experiences", "Camping"),
    "group-tours": ("Group Tours", "Group Tours"),
}
HOME = ["winter-treks", "himalayan-treks", "weekend-getaways", "camping", "group-tours"]
STATE_ART = {"Maharashtra": "fort", "Goa": "beach", "Jammu and Kashmir": "lake", "Kerala": "lake", "Uttarakhand": "peaks"}  # illustration used when no photo is uploaded
# Wikimedia Commons search phrases used to show a real photo on each trip (see static/js/photos.js). "|" separates fallbacks.
PHOTO_Q = {
    "kedarkantha-winter-trek": "Kedarkantha|Kedarkantha trek|Sankri Uttarakhand|Himalaya snow trek",
    "kashmir-great-lakes-trek": "Vishansar Lake|Krishansar Lake|Gangabal Lake|Sonamarg",
    "kalsubai-sunrise-weekend": "Kalsubai|Bhandardara|Sahyadri trek",
    "pavna-lake-camping": "Pavana Lake|Pawna Lake|Tung fort|Lonavala lake",
    "goa-beach-group-tour": "Baga Beach|Anjuna Beach|Goa beach|Palolem Beach",
    "kerala-backwaters-group-tour": "Alappuzha backwaters|Kerala backwaters houseboat|Munnar tea plantation|Fort Kochi",
}
DIFFICULTY = ["Easy", "Moderate", "Difficult"]

PKG = """SELECT p.*, CASE WHEN p.discount>0 THEN p.discount ELSE p.price END AS now_price,
 (SELECT COALESCE(SUM(seats),0) FROM departures d WHERE d.package_id=p.id AND d.date>=date('now')) AS seats_left,
 (SELECT MIN(date) FROM departures d WHERE d.package_id=p.id AND d.date>=date('now') AND d.seats>0) AS next_date,
 (SELECT image FROM states s WHERE s.name=p.state) AS state_image
 FROM packages p"""

# ---------- database helpers ----------
def get_db():
    if "db" not in g:
        g.db = database.connect()
    return g.db

@app.teardown_appcontext
def close_db(_):
    d = g.pop("db", None)
    if d:
        d.close()

def q(sql, args=(), one=False):
    rows = get_db().execute(sql, args).fetchall()
    return (rows[0] if rows else None) if one else rows

def run(sql, args=()):
    cur = get_db().execute(sql, args)
    get_db().commit()
    return cur

# ---------- security, filters, context ----------
@app.before_request
def csrf_protect():
    if request.method == "POST":
        tok = session.get("csrf")
        if not tok or not secrets.compare_digest(request.form.get("csrf", ""), tok):
            abort(400)

@app.context_processor
def inject():
    if "csrf" not in session:
        session["csrf"] = secrets.token_hex(16)
    return dict(CATS=CATS, ART=STATE_ART, WA=WA, csrf=session["csrf"], year=dt.date.today().year,
                PHONE=os.environ.get("CONTACT_PHONE", "+91 7774879396"),
                EMAIL=os.environ.get("CONTACT_EMAIL", "pravasitourism@gmail.com"))

app.jinja_env.globals["PQ"] = PHOTO_Q  # visible inside imported macros too

@app.template_global("media")
def media(name):
    """Image reference -> URL. Full http(s) links are used as they are; other names live in static/uploads."""
    if not name:
        return ""
    return name if name.startswith(("http://", "https://")) else url_for("static", filename="uploads/" + name)

@app.template_filter("inr")
def inr(n):
    s = str(int(n or 0))
    if len(s) > 3:
        s = re.sub(r"(\d+)(\d{3})$", lambda m: re.sub(r"\B(?=(\d{2})+(?!\d))", ",", m.group(1)) + "," + m.group(2), s)
    return "₹" + s

@app.template_filter("lines")
def lines(s):
    return [l.strip() for l in (s or "").splitlines() if l.strip()]

@app.template_filter("pairs")
def pairs(s):
    return [(l.split("|", 1) + [""])[:2] for l in lines(s)]

@app.template_filter("nice")
def nice(d):
    try:
        return dt.date.fromisoformat(d).strftime("%a, %d %b %Y")
    except (TypeError, ValueError):
        return d or ""

def slugify(s):
    return re.sub(r"[^a-z0-9]+", "-", (s or "").lower()).strip("-")

def save_upload(f):
    if not f or not f.filename:
        return ""
    ext = f.filename.rsplit(".", 1)[-1].lower()
    if ext not in {"jpg", "jpeg", "png", "webp"}:
        return ""
    name = uuid.uuid4().hex[:10] + "-" + secure_filename(f.filename)
    f.save(os.path.join(UPLOADS, name))
    return name

# ---------- public pages ----------
@app.route("/")
def home():
    sections = [(CATS[s][0], s, q(PKG + " WHERE category=? ORDER BY id LIMIT 4", (CATS[s][1],))) for s in HOME]
    return render_template("home.html",
        featured=q(PKG + " WHERE featured=1 ORDER BY id LIMIT 6"), sections=sections,
        upcoming=q("SELECT d.date,d.seats,p.name,p.slug,p.days,p.destination FROM departures d JOIN packages p ON p.id=d.package_id WHERE d.date>=date('now') AND d.seats>0 ORDER BY d.date LIMIT 6"),
        states=q("SELECT s.*, COUNT(p.id) n FROM states s JOIN packages p ON p.state=s.name GROUP BY s.id ORDER BY n DESC, s.name"),
        dests=q("SELECT destination, COUNT(*) n FROM packages GROUP BY destination ORDER BY n DESC, destination LIMIT 8"),
        reviews=q("SELECT * FROM testimonials ORDER BY id DESC LIMIT 6"))

def listing(title, where, args=(), intro="", desc="", state=None):
    diff, sort = request.args.get("difficulty", ""), request.args.get("sort", "")
    sql = PKG + " WHERE " + where
    if diff in DIFFICULTY:
        sql += " AND difficulty=?"; args += (diff,)
    sql += {"price": " ORDER BY now_price", "-price": " ORDER BY now_price DESC", "days": " ORDER BY days"}.get(sort, " ORDER BY id")
    return render_template("listing.html", title=title, intro=intro, desc=desc, items=q(sql, args), diff=diff, sort=sort, state=state)

@app.route("/treks")
def all_treks():
    return listing("All Treks", "kind='trek'", intro="Winter, Himalayan and weekend treks for every fitness level.")

@app.route("/tours")
def all_tours():
    return listing("All Tours", "kind='tour'", intro="Lakeside camping and relaxed group tours.")

@app.route("/category/<slug>")
def category(slug):
    if slug not in CATS:
        abort(404)
    t, c = CATS[slug]
    return listing(t, "category=?", (c,), intro=f"Browse all {t.lower()} from Pravasi Tourism.")

@app.route("/states")
def states():
    return render_template("states.html", rows=q("SELECT s.*, COUNT(p.id) n FROM states s LEFT JOIN packages p ON p.state=s.name GROUP BY s.id HAVING n>0 ORDER BY s.name"))

@app.route("/state/<slug>")
def state_page(slug):
    s = q("SELECT * FROM states WHERE slug=?", (slug,), True) or abort(404)
    return listing(f"Trips in {s['name']}", "state=?", (s["name"],), intro=s["tagline"] or f"Treks and tours in {s['name']}.", state=s)

@app.route("/search")
def search():
    term = request.args.get("q", "").strip()
    like = f"%{term}%"
    return listing(f"Results for “{term}”" if term else "All packages",
                   "(name LIKE ? OR destination LIKE ? OR category LIKE ? OR summary LIKE ?)", (like,) * 4)

def get_package(slug):
    return q(PKG + " WHERE slug=?", (slug,), True) or abort(404)

def open_departures(pid):
    return q("SELECT * FROM departures WHERE package_id=? AND date>=date('now') AND seats>0 ORDER BY date", (pid,))

@app.route("/package/<slug>")
def package(slug):
    p = get_package(slug)
    return render_template("detail.html", p=p, deps=open_departures(p["id"]),
        reviews=q("SELECT * FROM testimonials WHERE package_id=? OR package_id IS NULL ORDER BY package_id IS NULL, id DESC LIMIT 6", (p["id"],)),
        related=q(PKG + " WHERE category=? AND id!=? LIMIT 3", (p["category"], p["id"])), f={}, errors={})

@app.route("/book/<slug>", methods=["GET", "POST"])
def book(slug):
    p = get_package(slug)
    deps = open_departures(p["id"])
    if request.method == "GET":
        return render_template("booking.html", p=p, deps=deps, f=request.args, errors={})
    f, err = request.form, {}
    name = re.sub(r"\s+", " ", f.get("name", "")).strip()
    phone = re.sub(r"^(\+91|91|0)(?=\d{10}$)", "", re.sub(r"[\s\-]", "", f.get("phone", "")))
    email = f.get("email", "").strip()
    try:
        n = int(f.get("travellers", "0"))
    except ValueError:
        n = 0
    dep = q("SELECT * FROM departures WHERE id=? AND package_id=? AND date>=date('now')", (f.get("departure", 0), p["id"]), True)
    if len(name) < 2: err["name"] = "Enter your full name."
    if not re.fullmatch(r"[6-9]\d{9}", phone): err["phone"] = "Enter a valid 10-digit mobile number."
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email): err["email"] = "Enter a valid email address."
    if not dep: err["departure"] = "Choose a departure date."
    elif not 1 <= n <= 10: err["travellers"] = "Choose between 1 and 10 travellers."
    elif n > dep["seats"]: err["travellers"] = f"Only {dep['seats']} seats are left on this date."
    if not err:
        cur = get_db().execute("UPDATE departures SET seats=seats-? WHERE id=? AND seats>=?", (n, dep["id"], n))
        if cur.rowcount == 0:
            err["travellers"] = "Those seats were just taken. Please try again."
    if err:
        return render_template("booking.html", p=p, deps=deps, f=f, errors=err), 400
    ref = "PT-" + secrets.token_hex(3).upper()
    get_db().execute("INSERT INTO bookings(ref,package_id,package_name,date,travellers,name,phone,email,total,created) VALUES(?,?,?,?,?,?,?,?,?,?)",
                     (ref, p["id"], p["name"], dep["date"], n, name, phone, email, p["now_price"] * n, dt.datetime.now().isoformat(timespec="minutes")))
    get_db().commit()
    return redirect(url_for("booking_done", ref=ref))

@app.route("/booking/<ref>")
def booking_done(ref):
    b = q("SELECT * FROM bookings WHERE ref=?", (ref,), True) or abort(404)
    return render_template("confirmation.html", b=b)

def add_enquiry(kind, name, contact, message):
    run("INSERT INTO enquiries(kind,name,contact,message,created) VALUES(?,?,?,?,?)", (kind, name, contact, message, dt.datetime.now().isoformat(timespec="minutes")))

@app.route("/contact", methods=["GET", "POST"])
def contact():
    if request.method == "POST":
        n, c, m = (request.form.get(k, "").strip() for k in ("name", "contact", "message"))
        if len(n) < 2 or len(c) < 5 or len(m) < 5:
            flash("Please fill in your name, phone or email, and your question.", "danger")
            return render_template("contact.html", f=request.form), 400
        add_enquiry("Enquiry", n, c, m)
        flash("Thanks. We have your enquiry and will reply the same day.", "success")
        return redirect(url_for("contact"))
    return render_template("contact.html", f={})

@app.route("/newsletter", methods=["POST"])
def newsletter():
    e = request.form.get("email", "").strip()
    if re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", e):
        add_enquiry("Newsletter", "", e, "Newsletter signup")
        flash("You are subscribed. Watch your inbox for new batches.", "success")
    else:
        flash("Enter a valid email address to subscribe.", "danger")
    return redirect(request.referrer or url_for("home"))

@app.route("/gallery")
def gallery():
    return render_template("gallery.html", photos=q("SELECT * FROM gallery ORDER BY id DESC"), pkgs=q(PKG + " ORDER BY id"))

GENERAL_FAQS = [
    ("How do I book a trek?", "Open any package, choose a date and number of travellers, fill in your details and press Book now. Our team confirms by phone or WhatsApp."),
    ("How do I pay?", "After you book, we share a payment link or bank details. Your seat is confirmed once payment is received."),
    ("Can I cancel or change dates?", "Yes. Refunds follow our cancellation policy, shown on every package page and on the Cancellation Policy page."),
    ("Are your treks safe for beginners?", "Each package shows a difficulty level. Easy treks suit beginners. Our leaders carry first-aid kits and decide on safety first."),
    ("Do you arrange private or corporate groups?", "Yes. Send us an enquiry with your dates and group size and we will prepare a custom quote."),
    ("What should I carry?", "Every package page has a Things to carry list. Always carry a valid photo ID."),
]
PAGES = {
    "about": ("About Pravasi Tourism", "<p>Pravasi means traveller. We run small-group treks, camping trips and tours so more people can discover mountains, forts, beaches and new cultures with people who know the way.</p><p>Our leaders are trained in first aid and mountain safety. We keep groups small, hire local guides and homestays where possible, and follow leave-no-trace rules on every trail.</p><h2 class='h4 mt-4'>What we stand for</h2><ul><li>Safety before summit</li><li>Honest pricing with clear inclusions</li><li>Respect for local communities and nature</li></ul>"),
    "privacy-policy": ("Privacy Policy", "<p>We collect your name, phone number and email only to process bookings and answer enquiries. We do not sell your data. We share it only with the guides, hotels and payment partners needed to run your trip.</p><p>You can ask us to correct or delete your data at any time by contacting us.</p>"),
    "terms-and-conditions": ("Terms and Conditions", "<p>By booking with Pravasi Tourism you agree to follow your trek leader's instructions, carry valid ID, and disclose any medical condition that may affect your safety.</p><p>Itineraries may change because of weather, permits or safety. Prices are per person unless stated. A booking is confirmed only after payment is received.</p><p>Participants join adventure activities at their own risk and must follow safety rules.</p>"),
    "cancellation-policy": ("Cancellation Policy", "<ul><li>30 days or more before departure: 90% refund</li><li>15 to 29 days before departure: 50% refund</li><li>Less than 15 days before departure: no refund</li></ul><p>If we cancel because of weather, safety or low enrolment, you can choose a full refund or move to another date. Refunds are processed within 7 to 10 working days.</p>"),
}
@app.route("/faqs")
def faqs():
    return render_template("page.html", title="Frequently Asked Questions", body=None, faqs=GENERAL_FAQS)

@app.route("/<page>")
def static_page(page):
    if page not in PAGES:
        abort(404)
    return render_template("page.html", title=PAGES[page][0], body=PAGES[page][1], faqs=None)

@app.errorhandler(404)
def not_found(_):
    return render_template("page.html", title="Page not found", body="<p>We could not find that page. Try the <a href='/treks'>treks</a> or go back <a href='/'>home</a>.</p>", faqs=None), 404

# ---------- admin ----------
def admin_required(fn):
    @wraps(fn)
    def w(*a, **k):
        if not session.get("admin"):
            return redirect(url_for("admin_login"))
        return fn(*a, **k)
    return w

@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        u = q("SELECT * FROM admins WHERE username=?", (request.form.get("username", "").strip(),), True)
        if u and check_password_hash(u["password_hash"], request.form.get("password", "")):
            session.clear(); session["admin"] = True
            return redirect(url_for("admin_dashboard"))
        flash("Wrong username or password.", "danger")
    return render_template("admin_login.html")

@app.route("/admin/logout", methods=["POST"])
def admin_logout():
    session.clear()
    return redirect(url_for("admin_login"))

def count(sql):
    return q(sql, one=True)[0]

@app.route("/admin")
@admin_required
def admin_dashboard():
    stats = dict(bookings=count("SELECT COUNT(*) FROM bookings"), pending=count("SELECT COUNT(*) FROM bookings WHERE status='Pending'"),
                 enquiries=count("SELECT COUNT(*) FROM enquiries"), packages=count("SELECT COUNT(*) FROM packages"),
                 revenue=count("SELECT COALESCE(SUM(total),0) FROM bookings WHERE status='Confirmed'"))
    return render_template("admin.html", view="dashboard", stats=stats, rows=q("SELECT * FROM bookings ORDER BY id DESC LIMIT 8"))

def num(v):
    try:
        return max(int(float(v)), 0)
    except (TypeError, ValueError):
        return 0

TEXT = ["state", "name", "destination", "altitude", "best_time", "summary", "highlights", "itinerary", "inclusions", "exclusions", "carry", "info", "cancellation", "faqs"]

def parse_departures(raw):
    out = []
    for l in lines(raw):
        d, _, s = l.partition("|")
        out.append((dt.date.fromisoformat(d.strip()).isoformat(), num(s)))
    return out

@app.route("/admin/packages")
@admin_required
def admin_packages():
    return render_template("admin.html", view="packages", rows=q(PKG + " ORDER BY id DESC"))

@app.route("/admin/packages/new", methods=["GET", "POST"])
@app.route("/admin/packages/<int:pid>", methods=["GET", "POST"])
@admin_required
def admin_package_form(pid=None):
    p = q("SELECT * FROM packages WHERE id=?", (pid,), True) if pid else None
    if pid and not p:
        abort(404)
    deps = "\n".join(f"{d['date']}|{d['seats']}" for d in q("SELECT * FROM departures WHERE package_id=? ORDER BY date", (pid,))) if pid else ""
    if request.method == "POST":
        f = request.form
        v = {k: f.get(k, "").strip() for k in TEXT}
        v.update(category=f.get("category", ""), kind=f.get("kind", "trek"), difficulty=f.get("difficulty", "Easy"),
                 price=num(f.get("price")), discount=num(f.get("discount")), days=max(num(f.get("days")), 1),
                 featured=1 if f.get("featured") else 0, slug=slugify(f.get("slug") or f.get("name")))
        v["images"] = ",".join(x.strip() for x in f.get("images", "").split(",") if x.strip())
        try:
            dep_rows = parse_departures(f.get("departures", ""))
            if not v["name"] or not v["slug"]: raise ValueError("Name is required.")
        except ValueError as e:
            flash(f"Check the form: {e} Dates must look like 2027-03-14|15 (date|seats).", "danger")
            return render_template("admin.html", view="form", p=dict(v, id=pid, image=p["image"] if p else ""), deps=f.get("departures", ""), cats=CATS, states=q("SELECT name FROM states ORDER BY name")), 400
        v["image"] = save_upload(request.files.get("image")) or (p["image"] if p else "")
        added = [save_upload(x) for x in request.files.getlist("gallery")]
        v["images"] = ",".join([x for x in v["images"].split(",") if x] + [a for a in added if a])
        try:
            if pid:
                run("UPDATE packages SET " + ",".join(f"{k}=?" for k in v) + " WHERE id=?", list(v.values()) + [pid])
            else:
                pid = run(f"INSERT INTO packages({','.join(v)}) VALUES({','.join('?'*len(v))})", list(v.values())).lastrowid
        except sqlite3.IntegrityError:
            flash("Another package already uses that URL name. Change the URL name and save again.", "danger")
            return render_template("admin.html", view="form", p=dict(v, id=p["id"] if p else None), deps=f.get("departures", ""), cats=CATS, states=q("SELECT name FROM states ORDER BY name")), 400
        if v["state"]:
            run("INSERT OR IGNORE INTO states(slug,name,tagline) VALUES(?,?,?)", (slugify(v["state"]), v["state"], ""))
        run("DELETE FROM departures WHERE package_id=?", (pid,))
        for d, s in dep_rows:
            run("INSERT INTO departures(package_id,date,seats) VALUES(?,?,?)", (pid, d, s))
        flash("Package saved.", "success")
        return redirect(url_for("admin_packages"))
    return render_template("admin.html", view="form", p=p or dict(kind="trek", difficulty="Easy", days=1, price=0, discount=0, featured=0), deps=deps, cats=CATS, states=q("SELECT name FROM states ORDER BY name"))

@app.route("/admin/packages/<int:pid>/delete", methods=["POST"])
@admin_required
def admin_package_delete(pid):
    run("DELETE FROM packages WHERE id=?", (pid,))
    flash("Package deleted.", "success")
    return redirect(url_for("admin_packages"))

@app.route("/admin/<section>", methods=["GET", "POST"])
@admin_required
def admin_section(section):
    f = request.form
    if section == "bookings":
        if request.method == "POST":
            b = q("SELECT * FROM bookings WHERE id=?", (f.get("id"),), True)
            if b and f.get("action") == "delete":
                run("DELETE FROM bookings WHERE id=?", (b["id"],))
            elif b and f.get("status") in ("Pending", "Confirmed", "Cancelled"):
                if f["status"] == "Cancelled" and b["status"] != "Cancelled":
                    run("UPDATE departures SET seats=seats+? WHERE package_id=? AND date=?", (b["travellers"], b["package_id"], b["date"]))
                elif b["status"] == "Cancelled" and f["status"] != "Cancelled":
                    run("UPDATE departures SET seats=MAX(seats-?,0) WHERE package_id=? AND date=?", (b["travellers"], b["package_id"], b["date"]))
                run("UPDATE bookings SET status=? WHERE id=?", (f["status"], b["id"]))
            return redirect(url_for("admin_section", section=section))
        return render_template("admin.html", view=section, rows=q("SELECT * FROM bookings ORDER BY id DESC"))
    if section == "enquiries":
        if request.method == "POST":
            run("DELETE FROM enquiries WHERE id=?", (f.get("id"),))
            return redirect(url_for("admin_section", section=section))
        return render_template("admin.html", view=section, rows=q("SELECT * FROM enquiries ORDER BY id DESC"))
    if section == "states":
        if request.method == "POST":
            st = q("SELECT * FROM states WHERE id=?", (f.get("id"),), True)
            if st:
                img = save_upload(request.files.get("image"))
                if f.get("action") == "remove":
                    img = ""
                elif not img:
                    img = st["image"]
                run("UPDATE states SET tagline=?, image=? WHERE id=?", (f.get("tagline", "").strip(), img, st["id"]))
                flash(f"{st['name']} saved.", "success")
            return redirect(url_for("admin_section", section=section))
        return render_template("admin.html", view=section, rows=q("SELECT * FROM states ORDER BY name"))
    if section == "testimonials":
        if request.method == "POST":
            if f.get("action") == "delete":
                run("DELETE FROM testimonials WHERE id=?", (f.get("id"),))
            elif f.get("name", "").strip() and f.get("text", "").strip():
                run("INSERT INTO testimonials(name,text,rating) VALUES(?,?,?)", (f["name"].strip(), f["text"].strip(), min(max(num(f.get("rating")), 1), 5)))
            return redirect(url_for("admin_section", section=section))
        return render_template("admin.html", view=section, rows=q("SELECT * FROM testimonials ORDER BY id DESC"))
    if section == "gallery":
        if request.method == "POST":
            if f.get("action") == "delete":
                run("DELETE FROM gallery WHERE id=?", (f.get("id"),))
            else:
                for x in request.files.getlist("photos"):
                    n = save_upload(x)
                    if n: run("INSERT INTO gallery(filename,caption) VALUES(?,?)", (n, f.get("caption", "").strip()))
            return redirect(url_for("admin_section", section=section))
        return render_template("admin.html", view=section, rows=q("SELECT * FROM gallery ORDER BY id DESC"))
    abort(404)

database.init(os.environ.get("ADMIN_USERNAME", "admin"), os.environ.get("ADMIN_PASSWORD", "admin12345"))

if __name__ == "__main__":
    app.run(debug=os.environ.get("FLASK_DEBUG", "1") == "1", port=int(os.environ.get("PORT", 5000)))
