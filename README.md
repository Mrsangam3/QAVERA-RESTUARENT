# QAVÉRA — Restaurant Website & Flask Admin Dashboard

Full-stack responsive website for **QAVÉRA** (*Tiffins • Fast Food • Biryani*), built directly from the QAVÉRA Figma design using:

- **Frontend:** Semantic HTML5 (Jinja2 templates), custom responsive CSS3 (`DM Sans` + `Playfair Display`), and vanilla JavaScript
- **Backend:** Python Flask, Flask-SQLAlchemy, Flask-Login
- **Database:** MySQL (`PyMySQL`)
- **Admin Panel:** Flask-Admin Dashboard (`/admin`)

## Project Structure

- `app.py` — Flask application factory, customer pages (`/`, `/menu`, `/dish/<slug>`), cart/order JSON APIs, and admin auth routes
- `models.py` — SQLAlchemy models (`Category`, `Dish`, `Review`, `SiteSettings`, `Order`, `OrderItem`, `AdminUser`)
- `admin.py` — Protected Flask-Admin dashboard with live KPIs, inline editing, and image previews
- `seed.py` — Initial data seeder (3 categories, 16 dishes, 3 reviews, site settings, and admin user)
- `config.py` — Environment-driven MySQL + Flask configuration
- `schema.sql` — Standalone MySQL schema script
- `templates/` — Jinja2 templates (`base.html`, `home.html`, `menu.html`, `dish_detail.html`, `partials/dish_card.html`, `admin/dashboard.html`, `admin/login.html`)
- `static/css/styles.css` — Responsive design system matching Desktop (`1440px`) and Mobile (`390px`) Figma frames
- `static/js/main.js` — Mobile drawer, menu category/diet filters, dish quantity selector, and interactive cart/order drawer
- `static/images/` — Local high-resolution Figma food photography and brand monogram

## Quick Setup (Next Step)

1. Create a virtual environment and install dependencies:
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```

2. Configure `.env` from `.env.example` with your MySQL credentials, and create the MySQL database:
   ```sql
   CREATE DATABASE qavera_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
   ```
   *(Or run `mysql -u root -p < schema.sql`.)*

3. Initialize tables and seed sample data:
   ```powershell
   flask --app app init-db
   ```

4. Start the server:
   ```powershell
   python app.py
   ```
   - Customer Website: `http://127.0.0.1:5000/`
   - Flask Admin Dashboard: `http://127.0.0.1:5000/admin` (default login: `admin` / `qavera-admin`)
