# 🛒 Smart Bazar – Full-Stack Grocery Shopping Platform

A simplified Blinkit / BigBasket clone: **React + FastAPI + SQLAlchemy + MySQL + JWT**.

## Features
- **Users:** register/login (JWT), profile, multiple delivery addresses, order history
- **Products:** listing, live search, category filter, product details
- **Cart:** add, change quantity, remove, totals, free delivery over ₹299, stock checks
- **Orders:** place order, simulated payment with a demo-only UPI preview, COD, automatic 10% first-order WELCOME10 discount (up to ₹100), delivery phone number, and 4-step tracking
- **Recipes:** pick a recipe → ingredients matched to products → add all to cart
- **Admin:** dashboard (revenue, 7-day sales chart, top products), product CRUD, order status updates (cancel restores stock), customer list
- **Settings:** saved light/dark/custom accent themes; checkout requires a payment method choice for every order (COD, UPI, or card simulation)

## Product image credits
Product photos are loaded from Unsplash and Wikimedia Commons. Wikimedia Commons attributions:
- Tomato — [Bright red tomato and cross section02](https://commons.wikimedia.org/wiki/File:Bright_red_tomato_and_cross_section02.jpg), fir0002, GFDL 1.2.
- Paneer — [Pan-Fried Spiced Paneer Cubes](https://commons.wikimedia.org/wiki/File:Pan-Fried_Spiced_Paneer_Cubes.jpg), Sannidhishetty, CC BY-SA 4.0.
- Wheat flour — [Whole wheat grain flour being scooped](https://commons.wikimedia.org/wiki/File:Whole_wheat_grain_flour_being_scooped.jpg), Margaret Hoogstrate, CC BY 3.0.
- Toor dal — [Split pigeon peas](https://commons.wikimedia.org/wiki/File:Split_pigeon_peas.jpg), BaluBFA12, CC0.
- Sunflower oil — [Bottle 1 liter Sunflower refined oil](https://commons.wikimedia.org/wiki/File:Bottle_1_liter_Sunflower_refined_oil.jpg), Exgsp Gmbh LLC, CC BY-SA 4.0.
- Sugar — [Bowl of white sugar](https://commons.wikimedia.org/wiki/File:Bowl_of_white_sugar.jpg), Douglas P Perkins, CC BY 3.0.
- Salt — [Dead Sea salt crystals](https://commons.wikimedia.org/wiki/File:Dead_Sea_salt_crystals.jpg), Petar Milošević, CC BY-SA 4.0.
- Biscuits — [Biscuits perspective](https://commons.wikimedia.org/wiki/File:Biscuits_perspective.jpg), Peter and Maggie Bailey, CC BY 2.0.
- Popcorn — [Bowl of Popcorn (Unsplash)](https://commons.wikimedia.org/wiki/File:Bowl_of_Popcorn_(Unsplash).jpg), Alex Munsell, CC0.
- Mixed nuts — [20130126 Mixed nuts (cropped)](https://commons.wikimedia.org/wiki/File:20130126_Mixed_nuts_(cropped).jpg), TonyTheTiger, CC BY-SA 3.0.
- Tea powder — [Loose Jasmine Tea Leaves](https://commons.wikimedia.org/wiki/File:Loose_Jasmine_Tea_Leaves.jpg), Hayden Soloviev, CC BY 4.0.
- Biryani masala — [Garam masala used for making Biryani and Hyderabadi Haleem](https://commons.wikimedia.org/wiki/File:Garam_masala_used_for_making_Biryani_and_Hyderabadi_Haleem.jpg), Breville USA, CC BY 2.0.
- Soya chunks — [Soja texturiert](https://commons.wikimedia.org/wiki/File:Soja_texturiert.jpg), Elke Wetzig (Elya), CC BY-SA 3.0.
- Soya granules — [Textured vegetable protein](https://commons.wikimedia.org/wiki/File:Textured_vegetable_protein.jpg), public domain.
- Fresh chicken — Licious product photo supplied by the store owner and used with permission.
- Garlic — [Garlic bulbs and cloves](https://commons.wikimedia.org/wiki/File:Garlic_bulbs_and_cloves.jpg), Ivar Leidus, CC BY-SA 4.0.
- Green chilli — [Chilli Peppers, greengrocers display](https://commons.wikimedia.org/wiki/File:Chilli_Peppers,_greengrocers_display,_Redruth,_Cornwall_-_October_2022.jpg), Mutney, CC BY-SA 4.0.
- Coriander leaves — [Coriander Leaves](https://commons.wikimedia.org/wiki/File:Coriander_Leaves.jpg), Rupeshm364, CC BY-SA 4.0.
- Turmeric powder — [Curcuma longa roots](https://commons.wikimedia.org/wiki/File:Curcuma_longa_roots.jpg), Simon A. Eugster, CC BY-SA 3.0.
- Diet Coke — [Diet Coke Can](https://commons.wikimedia.org/wiki/File:Diet_Coke_Can.jpg), Joe Anderson, CC BY-SA 2.0.
- Cadbury Dairy Milk — [Cadbury Dairy Milk Mini Bar](https://commons.wikimedia.org/wiki/File:Cadbury_Dairy_Milk_-Mini_Bar-_(3951105262).jpg), NINXIVI, CC BY 2.0.
- Cadbury Dairy Milk Silk — [Dairy milk silk](https://commons.wikimedia.org/wiki/File:Dairy_milk_silk.jpg), JAYASHREESATHIYAMOORTHY, CC BY-SA 4.0.
- Cadbury Dairy Milk Oreo — [Cadbury Dairy Milk Oreo](https://commons.wikimedia.org/wiki/File:Cadbury_Dairy_Milk_Oreo.jpg), Tiia Monto, CC BY-SA 3.0.
- Cadbury Dairy Milk Caramel — [Cadbury-Dairy-Milk-Caramel-Bar](https://commons.wikimedia.org/wiki/File:Cadbury-Dairy-Milk-Caramel-Bar.jpg), Evan-Amos, public domain.
- KitKat — [Hershey's and KitKat bars](https://commons.wikimedia.org/wiki/File:An_Hershey%E2%80%99s,_Hershey%E2%80%99s_cookies_and_cream,_and_KitKat_bar.jpg), Dancingpolishcow, CC BY-SA 4.0.
- Snickers — [Snickers-broken](https://commons.wikimedia.org/wiki/File:Snickers-broken.JPG), Evan-Amos, public domain.
- Twix White — [Twix white split](https://commons.wikimedia.org/wiki/File:Twix_white_split_(6902053171).jpg), Bodo, CC BY 2.0.
- Ferrero Rocher — [2023 Ferrero Rocher](https://commons.wikimedia.org/wiki/File:2023_Ferrero_Rocher_(1).jpg), Jacek Halicki, CC BY-SA 4.0.
- Chocolate pralines assortment — [Austrian chocolates in Vienna](https://commons.wikimedia.org/wiki/File:013_Austrian_chocolates_in_Vienna_-_assorted_fancy_chocolate_pralines.jpg), Marek Slusarczyk, CC BY 3.0.
- Chocolate sandwich biscuits — [2023 Ciasteczka Oreo](https://commons.wikimedia.org/wiki/File:2023_Ciasteczka_Oreo.jpg), Jacek Halicki, CC BY-SA 4.0.
- Blueberry muffin — [Muffin NIH](https://commons.wikimedia.org/wiki/File:Muffin_NIH.jpg), Renee Comet / National Cancer Institute, public domain.
- Chocolate donut — [Chocolate-Cake-Donut](https://commons.wikimedia.org/wiki/File:Chocolate-Cake-Donut.jpg), Evan-Amos, CC BY-SA 3.0.
- Cinnamon roll — [Cinnamon Bun - Caffè Nero 2026-05-28](https://commons.wikimedia.org/wiki/File:Cinnamon_Bun_-_Caff%C3%A8_Nero_2026-05-28.jpg), Andy Li, CC0.
- Baguette — [Baguette mie](https://commons.wikimedia.org/wiki/File:Baguette_mie.jpg), Popo le Chien, CC BY-SA 4.0.
- Chocolate chip cookies — [Chocolate chip cookies on cutting board](https://commons.wikimedia.org/wiki/File:Chocolate_chip_cookies_on_cutting_board.jpg), Mshuang2, CC0.

## Structure
```
smart-bazar/
├── backend/   FastAPI app (app/main.py, models.py, database.py, recipes.py, seed.py)
└── frontend/  React (Vite) app (src/App.jsx, src/pages/*)
```

## 1. Database (MySQL)
```sql
CREATE DATABASE smartbazar CHARACTER SET utf8mb4;
```
Skip this to use a local SQLite file for quick testing.

## 2. Backend
```bash
cd backend
python -m venv venv && source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env     # then export the variables (or set them in your shell):
export DATABASE_URL="mysql+pymysql://root:PASSWORD@localhost:3306/smartbazar"
export SECRET_KEY="long-random-string"
python seed.py                                       # creates tables, admin, 62 products
uvicorn app.main:app --reload                        # http://localhost:8000/docs
```
Windows PowerShell: `$env:DATABASE_URL="mysql+pymysql://..."`

## 3. Frontend
```bash
cd frontend
npm install
npm run dev                                          # http://localhost:5173
```
If the API is elsewhere, create `frontend/.env` with `VITE_API_URL=https://your-api`.

## Logins
- Admin: `admin@smartbazar.com` / `admin123` (change it!)
- Customer: register on the Login page

## Payment integration
`POST /orders/{id}/pay` is a **simulated gateway**. To go live, create a Razorpay/Stripe order in
`place_order`, verify the signature/webhook in `pay`, and open the gateway checkout in `Cart.jsx`.

## Deployment
- **Backend:** Render / Railway / AWS – `uvicorn app.main:app --host 0.0.0.0 --port $PORT`, set `DATABASE_URL` + `SECRET_KEY`
- **Frontend:** `npm run build`, deploy `dist/` to Netlify / Vercel with `VITE_API_URL`
- Restrict CORS `allow_origins` in `app/main.py` to your frontend domain.

## Phases covered
UI → React components → FastAPI → MySQL → Auth → Cart & Orders → Admin → Payment (simulated) → Deployment guide
