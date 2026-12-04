from flask import redirect, request, url_for
from flask_admin import Admin, AdminIndexView, expose
from flask_admin.contrib.sqla import ModelView
from flask_admin.theme import Bootstrap4Theme
from flask_login import current_user
from markupsafe import Markup
from sqlalchemy import func
from wtforms import PasswordField

from models import AdminUser, Category, Dish, Order, OrderItem, Review, SiteSettings, db


class QaveraAdminIndexView(AdminIndexView):
    def is_accessible(self):
        return current_user.is_authenticated

    def inaccessible_callback(self, name, **kwargs):
        return redirect(url_for("admin_login", next=request.url))

    @expose("/")
    def index(self):
        total_dishes = Dish.query.count()
        available_dishes = Dish.query.filter_by(is_available=True).count()
        total_categories = Category.query.count()
        total_orders = Order.query.count()
        pending_orders = Order.query.filter(
            Order.status.in_(["Pending", "Confirmed", "Preparing"])
        ).count()
        total_revenue = (
            db.session.query(func.coalesce(func.sum(Order.total_amount), 0))
            .filter(Order.status != "Cancelled")
            .scalar()
        )
        recent_orders = (
            Order.query.order_by(Order.created_at.desc()).limit(8).all()
        )
        published_reviews = Review.query.filter_by(is_published=True).count()

        return self.render(
            "admin/dashboard.html",
            total_dishes=total_dishes,
            available_dishes=available_dishes,
            total_categories=total_categories,
            total_orders=total_orders,
            pending_orders=pending_orders,
            total_revenue=float(total_revenue or 0),
            recent_orders=recent_orders,
            published_reviews=published_reviews,
        )


class SecuredModelView(ModelView):
    page_size = 25
    can_view_details = True

    def is_accessible(self):
        return current_user.is_authenticated

    def inaccessible_callback(self, name, **kwargs):
        return redirect(url_for("admin_login", next=request.url))


class CategoryAdmin(SecuredModelView):
    column_list = ("display_order", "name", "menu_title", "eyebrow", "slug")
    column_editable_list = ("display_order", "name", "menu_title")
    column_default_sort = ("display_order", False)
    form_excluded_columns = ("dishes",)


class DishAdmin(SecuredModelView):
    column_list = (
        "image_preview",
        "name",
        "category",
        "diet_type",
        "price",
        "is_popular",
        "is_available",
        "display_order",
    )
    column_searchable_list = ("name", "slug", "short_description")
    column_filters = ("category.name", "diet_type", "is_popular", "is_available")
    column_editable_list = ("price", "is_popular", "is_available", "display_order")
    column_default_sort = ("category_id", False)

    def _image_formatter(view, context, model, name):
        if not model.image_url:
            return ""
        return Markup(
            f'<img src="{model.image_url}" alt="{model.name}" '
            'style="width:48px;height:36px;object-fit:cover;border-radius:6px;border:1px solid #e9dfd2;" />'
        )

    column_formatters = {"image_preview": _image_formatter}
    column_labels = {
        "image_preview": "Photo",
        "diet_type": "Diet",
        "is_popular": "Popular (Home)",
        "is_available": "Available",
    }


class ReviewAdmin(SecuredModelView):
    column_list = ("display_order", "author_label", "rating", "quote", "is_published")
    column_editable_list = ("rating", "is_published", "display_order")
    column_default_sort = ("display_order", False)


class OrderAdmin(SecuredModelView):
    can_create = False
    column_list = (
        "order_code",
        "customer_name",
        "customer_phone",
        "order_type",
        "status",
        "total_amount",
        "created_at",
    )
    column_searchable_list = ("order_code", "customer_name", "customer_phone")
    column_filters = ("status", "order_type", "created_at")
    column_editable_list = ("status",)
    column_default_sort = ("created_at", True)
    inline_models = (OrderItem,)


class SiteSettingsAdmin(SecuredModelView):
    can_create = False
    can_delete = False
    column_list = (
        "morning_hours",
        "afternoon_evening_hours",
        "weekly_days",
        "phone",
        "email",
    )


class AdminUserAdmin(SecuredModelView):
    column_list = ("username", "active", "created_at")
    form_excluded_columns = ("password_hash", "created_at")
    form_extra_fields = {"new_password": PasswordField("New Password")}

    def on_model_change(self, form, model, is_created):
        raw_pw = form.new_password.data if hasattr(form, "new_password") else None
        if raw_pw:
            model.set_password(raw_pw)
        elif is_created and not model.password_hash:
            model.set_password("qavera-admin")


def setup_admin(app) -> Admin:
    admin = Admin(
        app,
        name="QAVÉRA Admin",
        theme=Bootstrap4Theme(swatch="sandstone", fluid=True),
        index_view=QaveraAdminIndexView(name="Dashboard", url="/admin"),
    )
    admin.add_view(DishAdmin(Dish, db.session, name="Dishes", category="Menu"))
    admin.add_view(CategoryAdmin(Category, db.session, name="Categories", category="Menu"))
    admin.add_view(OrderAdmin(Order, db.session, name="Orders"))
    admin.add_view(ReviewAdmin(Review, db.session, name="Reviews"))
    admin.add_view(SiteSettingsAdmin(SiteSettings, db.session, name="Site Settings"))
    admin.add_view(AdminUserAdmin(AdminUser, db.session, name="Admin Users"))
    return admin
