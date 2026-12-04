from datetime import datetime, timezone
from decimal import Decimal
from flask_login import UserMixin
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import check_password_hash, generate_password_hash

db = SQLAlchemy()


class AdminUser(UserMixin, db.Model):
    __tablename__ = "admin_users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    active = db.Column("is_active", db.Boolean, default=True, nullable=False)
    created_at = db.Column(
        db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False
    )

    @property
    def is_active(self) -> bool:
        return bool(self.active)

    def set_password(self, raw_password: str) -> None:
        self.password_hash = generate_password_hash(raw_password)

    def check_password(self, raw_password: str) -> bool:
        return check_password_hash(self.password_hash, raw_password)

    def __str__(self) -> str:
        return self.username


class Category(db.Model):
    __tablename__ = "categories"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    menu_title = db.Column(db.String(150), nullable=False)
    slug = db.Column(db.String(120), unique=True, nullable=False)
    eyebrow = db.Column(db.String(80), nullable=False)
    tagline = db.Column(db.String(255), nullable=False)
    menu_subtitle = db.Column(db.String(255), nullable=False)
    image_url = db.Column(db.String(255), nullable=False)
    display_order = db.Column(db.Integer, default=0, nullable=False)

    dishes = db.relationship(
        "Dish",
        back_populates="category",
        order_by="Dish.display_order.asc(), Dish.id.asc()",
        lazy="select",
    )

    def __str__(self) -> str:
        return self.name


class Dish(db.Model):
    __tablename__ = "dishes"

    id = db.Column(db.Integer, primary_key=True)
    category_id = db.Column(db.Integer, db.ForeignKey("categories.id"), nullable=False)
    name = db.Column(db.String(150), nullable=False)
    slug = db.Column(db.String(150), unique=True, nullable=False)
    diet_type = db.Column(
        db.Enum("VEG", "NON-VEG", name="diet_type_enum"),
        default="VEG",
        nullable=False,
    )
    short_description = db.Column(db.String(255), nullable=False)
    full_description = db.Column(db.Text, nullable=False)
    detail_caption = db.Column(db.String(255), nullable=False)
    price = db.Column(db.Numeric(10, 2), default=Decimal("0.00"), nullable=False)
    image_url = db.Column(db.String(255), nullable=False)
    popular_image_url = db.Column(db.String(255), nullable=True)
    is_popular = db.Column(db.Boolean, default=False, nullable=False)
    is_available = db.Column(db.Boolean, default=True, nullable=False)
    display_order = db.Column(db.Integer, default=0, nullable=False)

    category = db.relationship("Category", back_populates="dishes")

    @property
    def formatted_price(self) -> str:
        val = float(self.price or 0)
        if val <= 0:
            return "₹ —"
        if val.is_integer():
            return f"₹ {int(val)}"
        return f"₹ {val:.2f}"

    @property
    def numeric_price(self) -> float:
        return float(self.price or 0)

    def __str__(self) -> str:
        return self.name


class Review(db.Model):
    __tablename__ = "reviews"

    id = db.Column(db.Integer, primary_key=True)
    author_label = db.Column(db.String(150), nullable=False)
    quote = db.Column(db.Text, nullable=False)
    rating = db.Column(db.Integer, default=5, nullable=False)
    is_published = db.Column(db.Boolean, default=True, nullable=False)
    display_order = db.Column(db.Integer, default=0, nullable=False)

    def __str__(self) -> str:
        return f"{self.author_label} ({self.rating}★)"


class SiteSettings(db.Model):
    __tablename__ = "site_settings"

    id = db.Column(db.Integer, primary_key=True)
    morning_hours = db.Column(db.String(120), nullable=False)
    afternoon_evening_hours = db.Column(db.String(120), nullable=False)
    weekly_days = db.Column(db.String(120), nullable=False)
    hours_note = db.Column(db.String(255), nullable=False)
    address_line1 = db.Column(db.String(255), nullable=False)
    address_line2 = db.Column(db.String(255), nullable=False)
    phone = db.Column(db.String(60), nullable=False)
    email = db.Column(db.String(120), nullable=False)
    instagram_url = db.Column(db.String(255), nullable=False)
    facebook_url = db.Column(db.String(255), nullable=False)

    def __str__(self) -> str:
        return "QAVÉRA Site Settings"


class Order(db.Model):
    __tablename__ = "orders"

    id = db.Column(db.Integer, primary_key=True)
    order_code = db.Column(db.String(32), unique=True, nullable=False)
    customer_name = db.Column(db.String(120), nullable=False)
    customer_phone = db.Column(db.String(40), nullable=False)
    order_type = db.Column(
        db.Enum("Dine-in", "Takeaway", "Delivery", name="order_type_enum"),
        default="Takeaway",
        nullable=False,
    )
    delivery_address = db.Column(db.String(255), nullable=True)
    notes = db.Column(db.Text, nullable=True)
    status = db.Column(
        db.Enum(
            "Pending",
            "Confirmed",
            "Preparing",
            "Ready",
            "Completed",
            "Cancelled",
            name="order_status_enum",
        ),
        default="Pending",
        nullable=False,
    )
    total_amount = db.Column(db.Numeric(10, 2), default=Decimal("0.00"), nullable=False)
    created_at = db.Column(
        db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False
    )

    items = db.relationship(
        "OrderItem", back_populates="order", cascade="all, delete-orphan"
    )

    def __str__(self) -> str:
        return f"{self.order_code} · {self.customer_name}"


class OrderItem(db.Model):
    __tablename__ = "order_items"

    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey("orders.id"), nullable=False)
    dish_id = db.Column(db.Integer, db.ForeignKey("dishes.id"), nullable=False)
    dish_name = db.Column(db.String(150), nullable=False)
    unit_price = db.Column(db.Numeric(10, 2), nullable=False)
    quantity = db.Column(db.Integer, default=1, nullable=False)
    line_total = db.Column(db.Numeric(10, 2), nullable=False)

    order = db.relationship("Order", back_populates="items")
    dish = db.relationship("Dish")

    def __str__(self) -> str:
        return f"{self.dish_name} × {self.quantity}"
