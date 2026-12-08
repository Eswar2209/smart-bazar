import secrets
from sqlalchemy import select
from .config import settings
from .models import Category, Outlet, Product, User
from .security import hash_password


def img(keywords: str, lock: int, w=480, h=480) -> str:
    return f"https://loremflickr.com/{w}/{h}/{keywords}?lock={lock}"


CATEGORIES = [("Fruits", "fruits", "fruit,basket"), ("Vegetables", "vegetables", "vegetables,market"), ("Dairy Products", "dairy", "dairy,milk"),
              ("Bakery", "bakery", "bakery,bread"), ("Rice and Grains", "rice-grains", "rice,grain"), ("Pulses and Dal", "pulses-dal", "lentils,dal"),
              ("Snacks", "snacks", "snacks,chips"), ("Biscuits", "biscuits", "biscuits,cookies"), ("Beverages", "beverages", "juice,beverage"),
              ("Personal Care", "personal-care", "soap,shampoo"), ("Household Essentials", "household", "cleaning,detergent")]

OUTLETS = [
    ("Smart Daily Needs", "Alkapuri Main Road, Alkapuri", "Vadodara", "07:00", "22:30", 25, 4.5, 218, "Everyday essentials, dairy and staples."),
    ("Fresh Mart", "Race Course Circle, Race Course", "Vadodara", "06:30", "22:00", 30, 4.3, 164, "Farm-fresh fruit and vegetables delivered daily."),
    ("Green Basket", "Satellite Road, Satellite", "Ahmedabad", "08:00", "23:00", 35, 4.6, 302, "Organic produce, grains and pulses."),
    ("Daily Fresh Store", "Sector 11, Gandhinagar", "Gandhinagar", "07:00", "21:30", 40, 4.1, 97, "Bakery, snacks and beverages for the whole family."),
    ("Smart Bazar Supermarket", "Ring Road, Adajan", "Surat", "08:00", "23:00", 45, 4.7, 455, "Full-range supermarket: groceries, personal care and household."),
]

# name, category slug, price, discount, unit, outlet idx, image keywords, stock, description
PRODUCTS = [
    ("Apples (Shimla)", "fruits", 180, 159, "1 kg", 1, "apple,fruit", 60, "Crisp, juicy Shimla apples, hand-picked and sorted."),
    ("Bananas (Robusta)", "fruits", 60, None, "1 dozen", 1, "banana,fruit", 80, "Naturally ripened bananas, rich in potassium."),
    ("Pomegranate", "fruits", 220, 199, "1 kg", 2, "pomegranate,fruit", 35, "Sweet red pomegranates with deep ruby seeds."),
    ("Tomatoes", "vegetables", 40, 35, "1 kg", 1, "tomato,vegetable", 120, "Fresh, firm tomatoes for curries and salads."),
    ("Potatoes", "vegetables", 35, None, "1 kg", 1, "potato,vegetable", 150, "Farm potatoes, ideal for everyday cooking."),
    ("Onions", "vegetables", 38, 32, "1 kg", 0, "onion,vegetable", 140, "Medium red onions with a strong flavour."),
    ("Spinach (Palak)", "vegetables", 25, None, "250 g", 2, "spinach,leaves", 40, "Tender fresh spinach leaves, washed and trimmed."),
    ("Full Cream Milk", "dairy", 33, None, "500 ml", 0, "milk,bottle", 200, "Pasteurised full cream milk, delivered chilled."),
    ("Salted Butter", "dairy", 58, 54, "100 g", 0, "butter,dairy", 90, "Creamy salted table butter."),
    ("Farm Eggs", "dairy", 84, 78, "12 pcs", 0, "eggs,carton", 70, "Fresh white eggs, graded and packed."),
    ("Paneer", "dairy", 95, None, "200 g", 4, "paneer,cheese", 45, "Soft, fresh cottage cheese."),
    ("Sandwich Bread", "bakery", 45, None, "400 g", 3, "bread,loaf", 55, "Soft white sandwich bread, baked this morning."),
    ("Whole Wheat Bread", "bakery", 55, 50, "400 g", 3, "wholewheat,bread", 40, "High-fibre whole wheat bread."),
    ("Basmati Rice", "rice-grains", 620, 565, "5 kg", 4, "basmati,rice", 50, "Long-grain aged basmati with a fragrant aroma."),
    ("Wheat Flour (Atta)", "rice-grains", 280, 260, "5 kg", 2, "flour,wheat", 65, "Stone-ground chakki atta for soft rotis."),
    ("Toor Dal", "pulses-dal", 165, 149, "1 kg", 2, "toor,lentils", 75, "Polished toor dal, protein-rich and quick to cook."),
    ("Moong Dal", "pulses-dal", 140, None, "1 kg", 4, "moong,lentils", 60, "Split yellow moong dal."),
    ("Chana Dal", "pulses-dal", 110, 99, "1 kg", 4, "chickpea,lentils", 55, "Split chickpeas for dal and snacks."),
    ("Potato Chips (Classic Salted)", "snacks", 20, None, "52 g", 3, "potato,chips", 150, "Thin, crunchy salted chips."),
    ("Masala Peanuts", "snacks", 35, 30, "150 g", 3, "peanuts,snack", 80, "Crunchy peanuts with spicy masala coating."),
    ("Glucose Biscuits", "biscuits", 10, None, "100 g", 0, "biscuits,tea", 200, "Classic glucose biscuits for tea time."),
    ("Chocolate Cookies", "biscuits", 40, 35, "150 g", 3, "chocolate,cookies", 90, "Cookies loaded with chocolate chips."),
    ("Dark Chocolate Bar", "snacks", 120, 105, "100 g", 4, "dark,chocolate", 60, "55% cocoa dark chocolate."),
    ("Mixed Fruit Juice", "beverages", 110, 99, "1 L", 3, "fruit,juice", 70, "Real fruit juice with no added colours."),
    ("Orange Juice", "beverages", 95, None, "1 L", 4, "orange,juice", 50, "Refreshing orange juice, ready to drink."),
    ("Instant Coffee", "beverages", 245, 225, "100 g", 4, "coffee,jar", 45, "Rich instant coffee granules."),
    ("Assam Tea", "beverages", 130, None, "250 g", 0, "tea,leaves", 85, "Strong Assam CTC tea."),
    ("Bathing Soap (Pack of 4)", "personal-care", 160, 140, "4 x 100 g", 4, "soap,bar", 80, "Gentle moisturising bathing soap."),
    ("Shampoo", "personal-care", 190, 170, "340 ml", 4, "shampoo,bottle", 55, "Daily care shampoo for all hair types."),
    ("Toothpaste", "personal-care", 98, None, "200 g", 0, "toothpaste,toothbrush", 100, "Fluoride toothpaste for complete protection."),
    ("Dishwashing Liquid", "household", 99, 89, "500 ml", 4, "dishwashing,liquid", 90, "Lemon dishwash liquid that cuts grease fast."),
    ("Laundry Detergent Powder", "household", 235, 215, "2 kg", 0, "laundry,detergent", 60, "Powerful stain removal for everyday laundry."),
    ("Floor Cleaner", "household", 130, 115, "1 L", 4, "floor,cleaner", 70, "Disinfectant floor cleaner with a fresh scent."),
    ("Cauliflower", "vegetables", 45, None, "1 pc", 2, "cauliflower,vegetable", 3, "Fresh white cauliflower."),
    ("Sunflower Oil", "household", 175, 160, "1 L", 0, "cooking,oil", 0, "Refined sunflower cooking oil (restocking soon)."),
]


def seed(db):
    if not db.scalar(select(Category.id).limit(1)):
        cats = {}
        for n, (name, slug, kw) in enumerate(CATEGORIES, 1):
            c = Category(name=name, slug=slug, image=img(kw, 100 + n, 300, 300)); db.add(c); cats[slug] = c
        outs = []
        for n, (name, addr, city, o, c, mins, rating, rc, desc) in enumerate(OUTLETS, 1):
            ot = Outlet(name=name, address=addr, city=city, opens_at=o, closes_at=c, delivery_minutes=mins, rating=rating, review_count=rc,
                        description=desc, phone=f"+91 98250 0{n}{n}{n}{n}0", image=img("grocery,store,market", 200 + n, 640, 400)); db.add(ot); outs.append(ot)
        db.flush()
        for n, (name, cat, price, disc, unit, oi, kw, stock, desc) in enumerate(PRODUCTS, 1):
            db.add(Product(name=name, description=desc, price=price, discount_price=disc, unit=unit, stock=stock, sold_count=(n * 37) % 90,
                           category_id=cats[cat].id, outlet_id=outs[oi].id, image=img(kw, 300 + n)))
        db.commit()
    # Admin accounts are created only here (backend seeding) - there is no public admin registration.
    if not db.scalar(select(User.id).where(User.role == "admin")):
        pw = settings.ADMIN_PASSWORD
        if not pw:
            pw = secrets.token_urlsafe(10)
            print(f"\n[SETUP] Admin created: {settings.ADMIN_EMAIL}  password: {pw}  (set ADMIN_PASSWORD in .env to choose your own)\n")
        db.add(User(name=settings.ADMIN_NAME, email=settings.ADMIN_EMAIL, phone="9000000000", password_hash=hash_password(pw), role="admin"))
        db.commit()
