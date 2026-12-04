import os
from decimal import Decimal
from models import AdminUser, Category, Dish, Review, SiteSettings, db


CATEGORIES_DATA = [
    {
        "name": "Morning Tiffins",
        "menu_title": "Morning Tiffins",
        "slug": "morning-tiffins",
        "eyebrow": "01 / MORNING",
        "tagline": "A warm, familiar start to your day.",
        "menu_subtitle": "Start your day the South Indian way.",
        "image_url": "/static/images/cat-morning-tiffins.png",
        "display_order": 1,
    },
    {
        "name": "Fast Food",
        "menu_title": "Afternoon & Evening Fast Food",
        "slug": "fast-food",
        "eyebrow": "02 / AFTERNOON & EVENING",
        "tagline": "A quick bite. A happy little break.",
        "menu_subtitle": "Big on flavour. Just right for your cravings.",
        "image_url": "/static/images/cat-fast-food.png",
        "display_order": 2,
    },
    {
        "name": "Biryani Specials",
        "menu_title": "Biryani Specials",
        "slug": "biryani-specials",
        "eyebrow": "03 / ALL-DAY CRAVINGS",
        "tagline": "Big flavours, one comforting bowl.",
        "menu_subtitle": "Slow-cooked comfort, full of flavour.",
        "image_url": "/static/images/cat-biryani-specials.png",
        "display_order": 3,
    },
]


DISHES_DATA = [
    # Morning Tiffins
    {
        "category_slug": "morning-tiffins",
        "name": "Idli",
        "slug": "idli",
        "diet_type": "VEG",
        "short_description": "Soft steamed rice cakes with sambar & chutneys.",
        "full_description": "Pillow-soft steamed rice and lentil cakes served piping hot with aromatic vegetable sambar, fresh coconut chutney, and tangy tomato chutney.",
        "detail_caption": "Steamed fresh. Light, warm and comforting.",
        "price": Decimal("60.00"),
        "image_url": "/static/images/menu-idli.png",
        "popular_image_url": "/static/images/dish-idli.png",
        "is_popular": True,
        "display_order": 1,
    },
    {
        "category_slug": "morning-tiffins",
        "name": "Masala Dosa",
        "slug": "masala-dosa",
        "diet_type": "VEG",
        "short_description": "Golden crisp dosa with a spiced potato filling.",
        "full_description": "Crisp, golden fermented rice crepe roasted to perfection and filled with tempered spiced potatoes, curry leaves, and onions. Served with sambar and fresh chutneys.",
        "detail_caption": "Crisp edges. Warm spiced potato heart.",
        "price": Decimal("95.00"),
        "image_url": "/static/images/cat-morning-tiffins.png",
        "popular_image_url": "/static/images/dish-masala-dosa.png",
        "is_popular": True,
        "display_order": 2,
    },
    {
        "category_slug": "morning-tiffins",
        "name": "Plain Dosa",
        "slug": "plain-dosa",
        "diet_type": "VEG",
        "short_description": "Crisp, golden and made fresh on the griddle.",
        "full_description": "Classic thin and lacy South Indian dosa cooked fresh on a seasoned tawa until golden brown, accompanied by rich sambar and chilled coconut chutney.",
        "detail_caption": "Light, crisp and freshly griddled to order.",
        "price": Decimal("70.00"),
        "image_url": "/static/images/menu-plain-dosa.png",
        "popular_image_url": None,
        "is_popular": False,
        "display_order": 3,
    },
    {
        "category_slug": "morning-tiffins",
        "name": "Vada",
        "slug": "vada",
        "diet_type": "VEG",
        "short_description": "Crispy lentil doughnuts, soft and fluffy inside.",
        "full_description": "Traditional urad dal medu vadas fried until golden and crunchy on the outside while staying airy inside, studded with black pepper and curry leaves.",
        "detail_caption": "Crunchy outside, cloud-soft inside.",
        "price": Decimal("65.00"),
        "image_url": "/static/images/menu-vada.png",
        "popular_image_url": None,
        "is_popular": False,
        "display_order": 4,
    },
    {
        "category_slug": "morning-tiffins",
        "name": "Poori",
        "slug": "poori",
        "diet_type": "VEG",
        "short_description": "Puffed golden pooris with comforting potato curry.",
        "full_description": "Warm, puffed whole-wheat pooris paired with gently spiced homestyle potato bhaji simmered with mustard seeds, turmeric, and fresh coriander.",
        "detail_caption": "Puffed golden wheat with homestyle bhaji.",
        "price": Decimal("85.00"),
        "image_url": "/static/images/menu-poori.png",
        "popular_image_url": None,
        "is_popular": False,
        "display_order": 5,
    },
    {
        "category_slug": "morning-tiffins",
        "name": "Upma",
        "slug": "upma",
        "diet_type": "VEG",
        "short_description": "Warm semolina, tempered spices & vegetables.",
        "full_description": "Fragrant roasted rava cooked slowly with cashews, mustard seeds, ginger, curry leaves, and tender seasonal vegetables for a wholesome breakfast.",
        "detail_caption": "Fragrant roasted semolina with tempered spices.",
        "price": Decimal("65.00"),
        "image_url": "/static/images/menu-upma.png",
        "popular_image_url": None,
        "is_popular": False,
        "display_order": 6,
    },
    # Afternoon & Evening Fast Food
    {
        "category_slug": "fast-food",
        "name": "Burgers",
        "slug": "burgers",
        "diet_type": "VEG",
        "short_description": "A hearty veg patty, crisp greens & house sauce.",
        "full_description": "A toasted sesame brioche bun stacked with a spiced crispy herb-and-vegetable patty, ripe tomatoes, fresh lettuce, onions, and our creamy house dressing.",
        "detail_caption": "Hearty crunch. Fresh greens. House-made sauce.",
        "price": Decimal("130.00"),
        "image_url": "/static/images/cat-fast-food.png",
        "popular_image_url": "/static/images/dish-burgers.png",
        "is_popular": True,
        "display_order": 1,
    },
    {
        "category_slug": "fast-food",
        "name": "Sandwiches",
        "slug": "sandwiches",
        "diet_type": "VEG",
        "short_description": "Toasted bread with a fresh vegetable filling.",
        "full_description": "Golden grilled multi-layer club sandwich packed with crisp cucumber, vine tomatoes, green chutney, melted cheese, and a light sprinkle of chaat masala.",
        "detail_caption": "Golden toasted layers with crisp garden fillings.",
        "price": Decimal("110.00"),
        "image_url": "/static/images/menu-sandwiches.png",
        "popular_image_url": None,
        "is_popular": False,
        "display_order": 2,
    },
    {
        "category_slug": "fast-food",
        "name": "French Fries",
        "slug": "french-fries",
        "diet_type": "VEG",
        "short_description": "Golden potato fries with a light, savoury crunch.",
        "full_description": "Hand-cut golden potato fries fried crisp, lightly tossed with sea salt and house seasoning, and served with classic tomato ketchup.",
        "detail_caption": "Crisp, hot and perfect for sharing.",
        "price": Decimal("90.00"),
        "image_url": "/static/images/menu-french-fries.png",
        "popular_image_url": None,
        "is_popular": False,
        "display_order": 3,
    },
    {
        "category_slug": "fast-food",
        "name": "Fried Rice",
        "slug": "fried-rice",
        "diet_type": "VEG",
        "short_description": "Wok-tossed rice with colourful vegetables.",
        "full_description": "High-flame wok-tossed long-grain rice with crunchy carrots, bell peppers, spring onions, garlic, and savoury soy seasoning.",
        "detail_caption": "Smoky wok flavour in every spoonful.",
        "price": Decimal("150.00"),
        "image_url": "/static/images/menu-fried-rice.png",
        "popular_image_url": None,
        "is_popular": False,
        "display_order": 4,
    },
    {
        "category_slug": "fast-food",
        "name": "Noodles",
        "slug": "noodles",
        "diet_type": "VEG",
        "short_description": "Wok-tossed noodles with crunchy vegetables.",
        "full_description": "Street-style hakka noodles tossed on high heat with shredded cabbage, crisp capsicum, carrots, spring onions, and toasted garlic.",
        "detail_caption": "Wok-seared noodles with fresh crunch.",
        "price": Decimal("150.00"),
        "image_url": "/static/images/menu-noodles.png",
        "popular_image_url": None,
        "is_popular": False,
        "display_order": 5,
    },
    {
        "category_slug": "fast-food",
        "name": "Chicken Starters",
        "slug": "chicken-starters",
        "diet_type": "NON-VEG",
        "short_description": "Tender chicken bites tossed in bold spices.",
        "full_description": "Juicy boneless chicken morsels marinated in ginger, garlic, and red chillies, crisped up and tossed with curry leaves, sliced onions, and fresh lime.",
        "detail_caption": "Bold spices. Crispy sear. Juicy inside.",
        "price": Decimal("210.00"),
        "image_url": "/static/images/menu-chicken-starters.png",
        "popular_image_url": None,
        "is_popular": False,
        "display_order": 6,
    },
    # Biryani Specials
    {
        "category_slug": "biryani-specials",
        "name": "Chicken Dum Biryani",
        "slug": "chicken-dum-biryani",
        "diet_type": "NON-VEG",
        "short_description": "Fragrant basmati, tender chicken & warming spices.",
        "full_description": "Fragrant basmati rice and tender chicken, layered with aromatic spices and slow-cooked dum-style. A hearty, comforting favourite for your everyday cravings.",
        "detail_caption": "Slow-cooked. Spice-layered. Full of comfort.",
        "price": Decimal("240.00"),
        "image_url": "/static/images/cat-biryani-specials.png",
        "popular_image_url": "/static/images/dish-chicken-dum-biryani.png",
        "is_popular": True,
        "display_order": 1,
    },
    {
        "category_slug": "biryani-specials",
        "name": "Chicken Fry Piece Biryani",
        "slug": "chicken-fry-piece-biryani",
        "diet_type": "NON-VEG",
        "short_description": "Aromatic biryani topped with spiced fried chicken.",
        "full_description": "Spiced basmati rice crowned with pan-roasted, peppery fry-piece chicken, caramelized onions, fresh mint, and cool onion raita.",
        "detail_caption": "Rich masala fry pieces over fragrant basmati.",
        "price": Decimal("260.00"),
        "image_url": "/static/images/menu-chicken-fry-piece-biryani.png",
        "popular_image_url": None,
        "is_popular": False,
        "display_order": 2,
    },
    {
        "category_slug": "biryani-specials",
        "name": "Egg Biryani",
        "slug": "egg-biryani",
        "diet_type": "NON-VEG",
        "short_description": "Aromatic basmati layered with perfectly cooked eggs.",
        "full_description": "Fluffy saffron-kissed basmati rice layered with spiced, pan-seared boiled eggs, fried shallots, and warming whole garam masala.",
        "detail_caption": "Wholesome, aromatic and richly spiced.",
        "price": Decimal("190.00"),
        "image_url": "/static/images/menu-egg-biryani.png",
        "popular_image_url": None,
        "is_popular": False,
        "display_order": 3,
    },
    {
        "category_slug": "biryani-specials",
        "name": "Veg Biryani",
        "slug": "veg-biryani",
        "diet_type": "VEG",
        "short_description": "Seasonal vegetables, basmati rice & whole spices.",
        "full_description": "Long-grain basmati rice slow-steamed with garden carrots, cauliflower, green peas, mint, and toasted whole spices, served with fresh raita.",
        "detail_caption": "Garden vegetables steamed with fragrant whole spices.",
        "price": Decimal("170.00"),
        "image_url": "/static/images/menu-veg-biryani.png",
        "popular_image_url": None,
        "is_popular": False,
        "display_order": 4,
    },
]


REVIEWS_DATA = [
    {
        "author_label": "Breakfast guest  ·  Morning regular",
        "quote": "“The kind of crispy dosa that makes a morning better.”",
        "rating": 5,
        "display_order": 1,
    },
    {
        "author_label": "Biryani lover  ·  Weekend favourite",
        "quote": "“A comforting bowl of biryani, full of flavour.”",
        "rating": 5,
        "display_order": 2,
    },
    {
        "author_label": "Neighbourhood guest  ·  Evening hangout",
        "quote": "“A lovely spot for a quick bite with friends.”",
        "rating": 5,
        "display_order": 3,
    },
]


def seed_database() -> None:
    """Populate initial QAVÉRA records if tables are empty."""
    admin_username = os.getenv("ADMIN_USERNAME", "admin")
    admin_password = os.getenv("ADMIN_PASSWORD", "qavera-admin")
    if not AdminUser.query.filter_by(username=admin_username).first():
        admin = AdminUser(username=admin_username, active=True)
        admin.set_password(admin_password)
        db.session.add(admin)

    if Category.query.count() == 0:
        for cat_data in CATEGORIES_DATA:
            db.session.add(Category(**cat_data))
        db.session.flush()

    categories_by_slug = {c.slug: c for c in Category.query.all()}

    if Dish.query.count() == 0:
        for dish_data in DISHES_DATA:
            data = dict(dish_data)
            cat_slug = data.pop("category_slug")
            category = categories_by_slug.get(cat_slug)
            if category:
                db.session.add(Dish(category_id=category.id, **data))

    if Review.query.count() == 0:
        for rev in REVIEWS_DATA:
            db.session.add(Review(**rev))

    if SiteSettings.query.count() == 0:
        db.session.add(
            SiteSettings(
                morning_hours="7:00 AM – 11:30 AM",
                afternoon_evening_hours="12:00 PM – 10:30 PM",
                weekly_days="Monday – Sunday (Open all days)",
                hours_note="Fresh tiffins served all morning; fast food & biryani through evening.",
                address_line1="1-10, Hi-Tech City, Gachibowli",
                address_line2="Hyderabad, Telangana – 500032",
                phone="+91 80 4123 7890",
                email="hello@qavera.in",
                instagram_url="https://instagram.com",
                facebook_url="https://facebook.com",
            )
        )

    db.session.commit()
