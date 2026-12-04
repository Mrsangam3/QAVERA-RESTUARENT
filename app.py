import os
import secrets
import threading
from datetime import datetime, timezone
from decimal import Decimal

from flask import (
    Flask,
    abort,
    flash,
    jsonify,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from flask_login import LoginManager, login_user, logout_user

from admin import setup_admin
from config import Config
from models import (
    AdminUser,
    Category,
    Dish,
    Order,
    OrderItem,
    Review,
    SiteSettings,
    db,
)
from seed import seed_database


login_manager = LoginManager()
login_manager.login_view = "admin_login"


@login_manager.user_loader
def load_user(user_id: str):
    return db.session.get(AdminUser, int(user_id))


def _get_cart() -> dict[str, int]:
    raw = session.get("cart", {})
    if not isinstance(raw, dict):
        return {}
    cleaned: dict[str, int] = {}
    for k, v in raw.items():
        try:
            qty = int(v)
            if qty > 0:
                cleaned[str(int(k))] = min(qty, 50)
        except (TypeError, ValueError):
            continue
    return cleaned


def _save_cart(cart: dict[str, int]) -> None:
    session["cart"] = cart
    session.modified = True


def _serialize_cart() -> dict:
    cart = _get_cart()
    if not cart:
        return {"items": [], "total_items": 0, "subtotal": 0.0, "formatted_subtotal": "₹ 0"}

    dish_ids = [int(k) for k in cart.keys()]
    dishes = Dish.query.filter(Dish.id.in_(dish_ids)).all()
    dish_map = {d.id: d for d in dishes}

    items = []
    total_items = 0
    subtotal = Decimal("0.00")

    for dish_id_str, qty in cart.items():
        dish = dish_map.get(int(dish_id_str))
        if not dish or not dish.is_available:
            continue
        unit_price = dish.price or Decimal("0.00")
        line_total = unit_price * qty
        subtotal += line_total
        total_items += qty
        items.append(
            {
                "dish_id": dish.id,
                "slug": dish.slug,
                "name": dish.name,
                "diet_type": dish.diet_type,
                "image_url": dish.image_url,
                "unit_price": float(unit_price),
                "formatted_price": dish.formatted_price,
                "quantity": qty,
                "line_total": float(line_total),
                "formatted_line_total": (
                    f"₹ {int(line_total)}"
                    if float(line_total).is_integer()
                    else f"₹ {float(line_total):.2f}"
                ),
            }
        )

    sub_float = float(subtotal)
    formatted_subtotal = (
        f"₹ {int(sub_float)}" if sub_float.is_integer() else f"₹ {sub_float:.2f}"
    )

    return {
        "items": items,
        "total_items": total_items,
        "subtotal": sub_float,
        "formatted_subtotal": formatted_subtotal,
    }


def create_app() -> Flask:
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    login_manager.init_app(app)
    setup_admin(app)

    init_lock = threading.Lock()
    db_state = {"initialized": False}

    @app.before_request
    def ensure_db_initialized():
        if db_state["initialized"] or request.endpoint == "static":
            return
        with init_lock:
            if not db_state["initialized"]:
                db.create_all()
                seed_database()
                db_state["initialized"] = True

    @app.cli.command("init-db")
    def init_db_command():
        """Create MySQL tables and seed initial QAVÉRA data."""
        with app.app_context():
            db.create_all()
            seed_database()
        print("QAVÉRA database initialized and seeded.")

    @app.context_processor
    def inject_globals():
        settings = SiteSettings.query.first()
        cart_summary = _serialize_cart()
        return {
            "site_settings": settings,
            "cart_count": cart_summary["total_items"],
        }

    @app.route("/")
    def home():
        categories = Category.query.order_by(Category.display_order.asc()).all()
        popular_dishes = (
            Dish.query.filter_by(is_popular=True, is_available=True)
            .order_by(Dish.id.asc())
            .limit(4)
            .all()
        )
        # Preserve exact Figma Popular ordering: Masala Dosa, Chicken Dum Biryani, Idli, Burgers
        preferred_order = ["masala-dosa", "chicken-dum-biryani", "idli", "burgers"]
        order_index = {slug: idx for idx, slug in enumerate(preferred_order)}
        popular_dishes.sort(key=lambda d: order_index.get(d.slug, 99))

        reviews = (
            Review.query.filter_by(is_published=True)
            .order_by(Review.display_order.asc())
            .limit(3)
            .all()
        )
        return render_template(
            "home.html",
            active_page="home",
            categories=categories,
            popular_dishes=popular_dishes,
            reviews=reviews,
        )

    @app.route("/menu")
    def menu():
        selected_category = request.args.get("category", "").strip()
        selected_diet = request.args.get("diet", "").strip().upper()
        categories = Category.query.order_by(Category.display_order.asc()).all()

        category_sections = []
        for cat in categories:
            dishes = [
                d
                for d in cat.dishes
                if d.is_available
                and (selected_diet not in ("VEG", "NON-VEG") or d.diet_type == selected_diet)
            ]
            category_sections.append({"category": cat, "dishes": dishes})

        return render_template(
            "menu.html",
            active_page="menu",
            categories=categories,
            category_sections=category_sections,
            selected_category=selected_category,
            selected_diet=selected_diet,
        )

    @app.route("/dish/<slug>")
    def dish_detail(slug: str):
        dish = Dish.query.filter_by(slug=slug, is_available=True).first()
        if not dish:
            abort(404)

        same_cat_dishes = (
            Dish.query.filter(
                Dish.category_id == dish.category_id,
                Dish.id != dish.id,
                Dish.is_available.is_(True),
            )
            .order_by(Dish.display_order.asc())
            .limit(4)
            .all()
        )
        related_dishes = list(same_cat_dishes)
        if len(related_dishes) < 4:
            existing_ids = {dish.id} | {d.id for d in related_dishes}
            extra = (
                Dish.query.filter(
                    ~Dish.id.in_(existing_ids),
                    Dish.is_available.is_(True),
                )
                .order_by(Dish.is_popular.desc(), Dish.display_order.asc())
                .limit(4 - len(related_dishes))
                .all()
            )
            related_dishes.extend(extra)

        return render_template(
            "dish_detail.html",
            active_page="menu",
            dish=dish,
            related_dishes=related_dishes,
        )

    @app.route("/api/cart", methods=["GET"])
    def api_get_cart():
        return jsonify(_serialize_cart())

    @app.route("/api/cart/add", methods=["POST"])
    def api_add_to_cart():
        payload = request.get_json(silent=True) or {}
        try:
            dish_id = int(payload.get("dish_id"))
            quantity = max(1, min(int(payload.get("quantity", 1)), 25))
        except (TypeError, ValueError):
            return jsonify({"error": "Invalid dish or quantity"}), 400

        dish = db.session.get(Dish, dish_id)
        if not dish or not dish.is_available:
            return jsonify({"error": "Dish not found"}), 404

        cart = _get_cart()
        key = str(dish.id)
        cart[key] = min(cart.get(key, 0) + quantity, 50)
        _save_cart(cart)
        return jsonify({"message": f"Added {dish.name} to cart", "cart": _serialize_cart()})

    @app.route("/api/cart/update", methods=["POST"])
    def api_update_cart():
        payload = request.get_json(silent=True) or {}
        try:
            dish_id = int(payload.get("dish_id"))
            quantity = int(payload.get("quantity", 0))
        except (TypeError, ValueError):
            return jsonify({"error": "Invalid request"}), 400

        cart = _get_cart()
        key = str(dish_id)
        if quantity <= 0:
            cart.pop(key, None)
        else:
            cart[key] = min(quantity, 50)
        _save_cart(cart)
        return jsonify({"cart": _serialize_cart()})

    @app.route("/api/cart/clear", methods=["POST"])
    def api_clear_cart():
        _save_cart({})
        return jsonify({"cart": _serialize_cart()})

    @app.route("/api/orders", methods=["POST"])
    def api_place_order():
        payload = request.get_json(silent=True) or {}
        customer_name = (payload.get("customer_name") or "").strip()
        customer_phone = (payload.get("customer_phone") or "").strip()
        order_type = (payload.get("order_type") or "Takeaway").strip()
        delivery_address = (payload.get("delivery_address") or "").strip()
        notes = (payload.get("notes") or "").strip()

        if not customer_name or not customer_phone:
            return jsonify({"error": "Please enter your name and phone number."}), 400
        if order_type not in ("Dine-in", "Takeaway", "Delivery"):
            order_type = "Takeaway"
        if order_type == "Delivery" and not delivery_address:
            return jsonify({"error": "Please enter a delivery address."}), 400

        cart = _get_cart()
        if not cart:
            return jsonify({"error": "Your cart is empty."}), 400

        dish_ids = [int(k) for k in cart.keys()]
        dishes = Dish.query.filter(Dish.id.in_(dish_ids)).all()
        dish_map = {d.id: d for d in dishes}

        order_items = []
        total_amount = Decimal("0.00")

        for dish_id_str, qty in cart.items():
            dish = dish_map.get(int(dish_id_str))
            if not dish or not dish.is_available:
                continue
            unit_price = dish.price or Decimal("0.00")
            line_total = unit_price * qty
            total_amount += line_total
            order_items.append(
                OrderItem(
                    dish_id=dish.id,
                    dish_name=dish.name,
                    unit_price=unit_price,
                    quantity=qty,
                    line_total=line_total,
                )
            )

        if not order_items:
            return jsonify({"error": "No available items in cart."}), 400

        stamp = datetime.now(timezone.utc).strftime("%y%m%d")
        order_code = f"QVR-{stamp}-{secrets.token_hex(2).upper()}"

        order = Order(
            order_code=order_code,
            customer_name=customer_name,
            customer_phone=customer_phone,
            order_type=order_type,
            delivery_address=delivery_address or None,
            notes=notes or None,
            status="Pending",
            total_amount=total_amount,
            items=order_items,
        )
        db.session.add(order)
        db.session.commit()

        _save_cart({})
        return jsonify(
            {
                "order_code": order.order_code,
                "status": order.status,
                "total_amount": float(order.total_amount),
                "cart": _serialize_cart(),
            }
        ), 201

    @app.route("/admin/login", methods=["GET", "POST"])
    def admin_login():
        if request.method == "POST":
            username = (request.form.get("username") or "").strip()
            password = request.form.get("password") or ""
            user = AdminUser.query.filter_by(username=username).first()
            if user and user.is_active and user.check_password(password):
                login_user(user)
                next_url = request.args.get("next") or url_for("admin.index")
                return redirect(next_url)
            flash("Invalid username or password.", "error")

        return render_template("admin/login.html")

    @app.route("/admin/logout")
    def admin_logout():
        logout_user()
        return redirect(url_for("admin_login"))

    @app.route("/health")
    def health():
        return jsonify({"status": "ok", "service": "qavera"})

    return app


app = create_app()

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
        seed_database()
    app.run(
        host="0.0.0.0",
        port=int(os.getenv("PORT", 5000)),
        debug=os.getenv("FLASK_DEBUG", "true").lower() == "true",
    )
