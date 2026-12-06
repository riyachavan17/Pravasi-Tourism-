# Pravasi Tourism Website

A trekking and tourism website with online booking and an admin panel. Built with Python (Flask), SQLite, Bootstrap 5 and Jinja templates.

## Quick start

1. Install Python 3.10 or newer from python.org.
2. Open a terminal in this folder and create a virtual environment:
   - Windows: `python -m venv venv` then `venv\Scripts\activate`
   - Mac/Linux: `python3 -m venv venv` then `source venv/bin/activate`
3. Install packages: `pip install -r requirements.txt`
4. Copy `.env.example` to `.env` and edit it (see Environment settings below).
5. Run: `python app.py`
6. Open http://127.0.0.1:5000

The database (`database/pravasi.db`) is created on the first run with 6 packages (Kedarkantha, Kashmir Great Lakes, Kalsubai, Pavna Lake Camping, Goa Beach Group Tour, Kerala Backwaters Group Tour), departure dates and reviews.

If you ran an older version, delete `database/pravasi.db` once so the new 6 packages are loaded.

## Real photos

Cover photos for Kalsubai, Goa and Kerala are linked from Wikimedia Commons. For the other trips run `python scripts/fetch_images.py` once (needs internet): it downloads photos from Wikimedia Commons into `static/uploads/` and links them. You can replace any photo from Admin > Edit package (upload a file), or paste a full `https://` image link into the cover image value in the database. Check photo licences before commercial use.

## Admin panel

Go to http://127.0.0.1:5000/admin/login and log in with `ADMIN_USERNAME` and `ADMIN_PASSWORD` from your `.env` file (default `admin` / `admin12345` if you skipped the `.env` file; change this before going live).

The admin can: see totals, add/edit/delete packages, set prices, departure dates and seats, upload cover and gallery images, manage bookings (Pending, Confirmed, Cancelled; cancelling returns the seats), view enquiries and newsletter signups, manage testimonials and the gallery.

Departure dates are typed one per line as `2027-03-14|15` (date, then seats). Itinerary lines use `Day title|Description`. FAQs use `Question|Answer`.

## Environment settings (`.env`)

| Setting | Meaning |
|---|---|
| SECRET_KEY | Long random text that protects logins. Required for production. |
| ADMIN_USERNAME / ADMIN_PASSWORD | Admin account, created on first run. |
| WHATSAPP_NUMBER | Country code and number, no plus or spaces, e.g. 919876543210 |
| INSTAGRAM_URL, CONTACT_PHONE, CONTACT_EMAIL | Shown on the site. |
| DATABASE_PATH | Optional. Path of the SQLite file. |

If you change the admin password in `.env` after the first run, delete `database/pravasi.db` to reset (this also deletes data), or ask for a password-reset script.

## Project structure

```
app.py            Routes, booking logic, admin panel
db.py             Database schema and first-run setup
seed_data.py      The 6 packages (edit or replace)
scripts/fetch_images.py  Downloads real trip photos
templates/        Jinja HTML pages
static/css, js, images/   Styles and logo
static/uploads/   Images uploaded from the admin panel
database/         SQLite database file
```

## Going live

- Set a strong `SECRET_KEY` and admin password, and set `FLASK_DEBUG=0`.
- Run with a production server: `gunicorn app:app`.
- Use HTTPS and back up `database/pravasi.db` and `static/uploads/`.
- Move to PostgreSQL later by replacing the `sqlite3` calls in `db.py` and `app.py` with a PostgreSQL driver or SQLAlchemy. The tables are simple.
- Online payments: bookings are saved as Pending, and the confirmation page tells customers that your team sends payment details. To add Razorpay, create an order in the booking route, open Razorpay Checkout on the confirmation page, and mark the booking Confirmed only after verifying the payment webhook on the server.
- Replace the demo content, add real photos in the admin panel, and set your real WhatsApp number.
