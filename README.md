# C&R Luxe Designs — Website

A boutique catalogue website built with Django. Customers can browse sarees,
lehengas and accessories with full product details, then enquire directly via
WhatsApp. You manage all products yourself through Django's built-in admin
panel — no coding required for day-to-day updates.

---

## 1. What's included

- **Home, Shop, Product Detail, About, Contact** pages
- **Category filters, search, "New Arrivals" and "Bridal Collection" filters**
- **WhatsApp "Enquire" button** on every product — pre-fills a message with
  the product code and name
- **Contact form** that emails enquiries to you
- **Admin panel** at `/admin/` — add, edit, and organize products, categories,
  and photos
- Sample demo data so you can see the site fully populated right away

---

## 2. Running it locally in VS Code

### One-time setup

1. Open this folder in VS Code.
2. Open a terminal in VS Code (`Terminal` → `New Terminal`) and run:

   ```bash
   python3 -m venv venv
   ```

   **Mac/Linux:**
   ```bash
   source venv/bin/activate
   ```
   **Windows:**
   ```bash
   venv\Scripts\activate
   ```

3. Install the dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Copy the environment file and open it in VS Code to review the values:

   ```bash
   cp .env.example .env
   ```

   You don't need to change anything to run it locally — the defaults work
   out of the box. Later, you'll fill in your real WhatsApp number, email,
   Instagram link, etc.

5. Set up the database:

   ```bash
   python manage.py migrate
   ```

6. (Optional) Load sample products so the site isn't empty:

   ```bash
   python manage.py load_sample_data
   ```

7. Create your admin login:

   ```bash
   python manage.py createsuperuser
   ```

   It will ask for a username, email, and password — use whatever you like.

### Running the site

```bash
python manage.py runserver
```

Then open **http://127.0.0.1:8000/** in your browser to see the site, and
**http://127.0.0.1:8000/admin/** to log in and manage products.

Every time you come back to work on it, you only need to run steps 2 (activate
the virtual environment) and "Running the site" above — not the whole setup.

---

## 3. Managing your products (no code needed)

1. Go to `http://127.0.0.1:8000/admin/` (or your live site + `/admin/`)
   and log in.
2. Click **Categories** to add categories like "Sarees", "Lehengas",
   "Accessories".
3. Click **Products** → **Add Product** to add a new item: name, product
   code, price, fabric, color, size, blouse details, stock status, and
   whether it's a new arrival / bridal / featured piece.
4. Scroll down on the product page to add photos directly — the first one
   marked "primary" becomes the main image.
5. Save. It appears on the site immediately.

---

## 4. Before you go live: things to update

Open **`.env`** and fill in your real details:

- `WHATSAPP_NUMBER` — your business WhatsApp number, country code + number,
  no `+` or spaces (e.g. `919876543210`)
- `BOUTIQUE_OWNER_EMAIL` — where contact form enquiries should be sent
- `INSTAGRAM_URL` — your Instagram profile link

Also personalize:
- `templates/products/about.html` — your real boutique story
- `templates/products/contact.html` — your real address/opening hours

---

## 5. Deploying it live (Render — recommended)

Render offers a simple, low-cost way to host a Django site.

### Step 1 — Push your code to GitHub
```bash
git init
git add .
git commit -m "Initial C&R Luxe Designs website"
```
Create a new repository on GitHub, then follow GitHub's instructions to push
your code to it. (`.env`, `venv/`, and `db.sqlite3` are already excluded via
`.gitignore` so your secrets stay private.)

### Step 2 — Create a Render account
Go to [render.com](https://render.com) and sign up (free).

### Step 3 — Create a new Web Service
1. Click **New +** → **Web Service**
2. Connect your GitHub repository
3. Render will detect `build.sh` and `Procfile` automatically. If asked:
   - **Build Command:** `./build.sh`
   - **Start Command:** `gunicorn crluxe.wsgi`
4. Add your environment variables (from `.env`) under the **Environment**
   tab in Render's dashboard — including a new random `SECRET_KEY`, and set
   `DEBUG=False`.
5. Add a **PostgreSQL** database from Render's dashboard (free tier
   available) — Render will give you a `DATABASE_URL`, add that as an
   environment variable too.
6. Click **Create Web Service**. Render will build and deploy automatically.

### Step 4 — Product images (Cloudinary)
On Render, uploaded files don't persist permanently, so use Cloudinary
(free tier) to store product photos:
1. Sign up at [cloudinary.com](https://cloudinary.com)
2. Copy your **Cloudinary URL** from the dashboard
3. Add it as the `CLOUDINARY_URL` environment variable on Render
4. Re-deploy — new product photos you upload will now be stored on
   Cloudinary automatically.

### Step 5 — Connect your domain
1. Buy a domain (e.g. `crluxedesigns.com`) from Namecheap, GoDaddy, or
   Google Domains (~$10-20/year)
2. In Render, go to your service → **Settings** → **Custom Domain**, and
   follow the instructions to point your domain to Render (this involves
   adding a DNS record with your domain provider)

Your site is now live at your own domain, with free SSL (https) included.

---

## 6. Project structure

```
crluxe/                  → Django project settings
products/                → Main app: models, views, admin, URLs
  management/commands/   → load_sample_data command
templates/products/      → All HTML templates
static/css/              → Site-wide stylesheet
media/                   → Uploaded product photos (local dev only)
requirements.txt         → Python dependencies
.env.example             → Environment variable template
Procfile, build.sh       → Deployment configuration for Render
```

---

## 7. What's next (Phase 2 ideas)

- Shopping cart + Razorpay checkout for direct online payments
- Customer accounts / order history
- Wishlist / "save for later"
- Newsletter signup

These can all be added on top of this project without rebuilding what's
already here.
