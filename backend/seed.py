"""Run once:  python seed.py   (creates admin + sample products)"""
from app.database import SessionLocal, Base, engine
from app import models as m
from app.main import hash_pw

P = [
 ("Banana","Fruits","https://images.unsplash.com/photo-1571771894821-ce9b6c11b08e?auto=format&fit=crop&w=500&q=85",45,"1 dozen"),
 ("Apple","Fruits","https://images.unsplash.com/photo-1560806887-1e4cd0b6cbd6?auto=format&fit=crop&w=500&q=85",180,"1 kg"),
 ("Orange","Fruits","https://images.unsplash.com/photo-1547514701-42782101795e?auto=format&fit=crop&w=500&q=85",90,"1 kg"),
 ("Grapes","Fruits","https://images.unsplash.com/photo-1537640538966-79f369143f8f?auto=format&fit=crop&w=500&q=85",120,"500 g"),
 ("Strawberry","Fruits","https://images.unsplash.com/photo-1464965911861-746a04b4bca6?auto=format&fit=crop&w=500&q=85",220,"250 g"),
 ("Pineapple","Fruits","https://images.unsplash.com/photo-1550258987-190a2d41a8ba?auto=format&fit=crop&w=500&q=85",110,"1 pc"),
 ("Tomato","Vegetables","https://thumb.wikimedia.org/wikipedia/commons/thumb/8/88/Bright_red_tomato_and_cross_section02.jpg/500px-Bright_red_tomato_and_cross_section02.jpg",30,"500 g"),
 ("Onion","Vegetables","https://images.unsplash.com/photo-1508747703725-719777637510?auto=format&fit=crop&w=500&q=85",40,"1 kg"),
 ("Garlic","Vegetables","https://thumb.wikimedia.org/wikipedia/commons/thumb/9/9a/Garlic_bulbs_and_cloves.jpg/500px-Garlic_bulbs_and_cloves.jpg",35,"250 g"),
 ("Green Chilli","Vegetables","https://thumb.wikimedia.org/wikipedia/commons/thumb/2/23/Chilli_Peppers%2C_greengrocers_display%2C_Redruth%2C_Cornwall_-_October_2022.jpg/500px-Chilli_Peppers%2C_greengrocers_display%2C_Redruth%2C_Cornwall_-_October_2022.jpg",15,"100 g"),
 ("Coriander Leaves","Vegetables","https://thumb.wikimedia.org/wikipedia/commons/thumb/c/c2/Coriander_Leaves.jpg/500px-Coriander_Leaves.jpg",20,"1 bunch"),
 ("Potato","Vegetables","https://images.unsplash.com/photo-1518977676601-b53f82aba655?auto=format&fit=crop&w=500&q=85",35,"1 kg"),
 ("Carrot","Vegetables","https://images.unsplash.com/photo-1445282768818-728615cc910a?auto=format&fit=crop&w=500&q=85",50,"500 g"),
 ("Spinach","Vegetables","https://images.unsplash.com/photo-1576045057995-568f588f82fb?auto=format&fit=crop&w=500&q=85",25,"250 g"),
 ("Capsicum","Vegetables","https://images.unsplash.com/photo-1563565375-f3fdfdbefa83?auto=format&fit=crop&w=500&q=85",60,"500 g"),
 ("Cucumber","Vegetables","https://images.unsplash.com/photo-1449300079323-02e209d9d3a6?auto=format&fit=crop&w=500&q=85",35,"500 g"),
 ("Broccoli","Vegetables","https://images.unsplash.com/photo-1459411621453-7b03977f4bfc?auto=format&fit=crop&w=500&q=85",80,"1 pc"),
 ("Milk","Dairy","https://images.unsplash.com/photo-1550583724-b2692b85b150?auto=format&fit=crop&w=500&q=85",60,"1 L"),
 ("Paneer","Dairy","https://thumb.wikimedia.org/wikipedia/commons/thumb/a/a4/Pan-Fried_Spiced_Paneer_Cubes.jpg/500px-Pan-Fried_Spiced_Paneer_Cubes.jpg",95,"200 g"),
 ("Curd","Dairy","https://images.unsplash.com/photo-1488477181946-6428a0291777?auto=format&fit=crop&w=500&q=85",45,"400 g"),
 ("Butter","Dairy","https://images.unsplash.com/photo-1589985270826-4b7bb135bc9d?auto=format&fit=crop&w=500&q=85",58,"100 g"),
 ("Eggs","Dairy","https://images.unsplash.com/photo-1587486913049-53fc88980cfc?auto=format&fit=crop&w=500&q=85",84,"12 pcs"),
 ("Cheddar Cheese","Dairy","https://images.unsplash.com/photo-1486297678162-eb2a19b0a32d?auto=format&fit=crop&w=500&q=85",150,"200 g"),
 ("Bread","Bakery","https://images.unsplash.com/photo-1509440159596-0249088772ff?auto=format&fit=crop&w=500&q=85",40,"400 g"),
 ("Croissant","Bakery","https://images.unsplash.com/photo-1555507036-ab1f4038808a?auto=format&fit=crop&w=500&q=85",55,"2 pcs"),
 ("Chocolate Cake","Bakery","https://images.unsplash.com/photo-1578985545062-69928b1d9587?auto=format&fit=crop&w=500&q=85",380,"500 g"),
 ("Blueberry Muffin","Bakery","https://thumb.wikimedia.org/wikipedia/commons/thumb/8/8a/Muffin_NIH.jpg/500px-Muffin_NIH.jpg",65,"2 pcs"),
 ("Chocolate Donut","Bakery","https://thumb.wikimedia.org/wikipedia/commons/thumb/9/97/Chocolate-Cake-Donut.jpg/500px-Chocolate-Cake-Donut.jpg",55,"1 pc"),
 ("Cinnamon Roll","Bakery","https://thumb.wikimedia.org/wikipedia/commons/thumb/8/80/Cinnamon_Bun_-_Caff%C3%A8_Nero_2026-05-28.jpg/500px-Cinnamon_Bun_-_Caff%C3%A8_Nero_2026-05-28.jpg",70,"1 pc"),
 ("Baguette","Bakery","https://thumb.wikimedia.org/wikipedia/commons/thumb/1/12/Baguette_mie.jpg/500px-Baguette_mie.jpg",55,"1 pc"),
 ("Chocolate Chip Cookies","Bakery","https://thumb.wikimedia.org/wikipedia/commons/thumb/a/ae/Chocolate_chip_cookies_on_cutting_board.jpg/500px-Chocolate_chip_cookies_on_cutting_board.jpg",60,"1 pack"),
 ("Basmati Rice","Staples","https://images.unsplash.com/photo-1586201375761-83865001e31c?auto=format&fit=crop&w=500&q=85",150,"1 kg"),
 ("Turmeric Powder","Staples","https://thumb.wikimedia.org/wikipedia/commons/thumb/5/5b/Curcuma_longa_roots.jpg/500px-Curcuma_longa_roots.jpg",35,"100 g"),
 ("Biryani Masala","Staples","https://thumb.wikimedia.org/wikipedia/commons/thumb/9/9c/Garam_masala_used_for_making_Biryani_and_Hyderabadi_Haleem.jpg/500px-Garam_masala_used_for_making_Biryani_and_Hyderabadi_Haleem.jpg",45,"50 g"),
 ("Atta (Wheat Flour)","Staples","https://thumb.wikimedia.org/wikipedia/commons/thumb/6/66/Whole_wheat_grain_flour_being_scooped.jpg/500px-Whole_wheat_grain_flour_being_scooped.jpg",58,"1 kg"),
 ("Toor Dal","Staples","https://thumb.wikimedia.org/wikipedia/commons/thumb/4/46/Split_pigeon_peas.jpg/500px-Split_pigeon_peas.jpg",160,"1 kg"),
 ("Sunflower Oil","Staples","https://thumb.wikimedia.org/wikipedia/commons/thumb/3/33/Bottle_1_liter_Sunflower_refined_oil.jpg/500px-Bottle_1_liter_Sunflower_refined_oil.jpg",155,"1 L"),
 ("Soya Chunks","Staples","https://thumb.wikimedia.org/wikipedia/commons/thumb/2/2d/Soja_texturiert.jpg/500px-Soja_texturiert.jpg",60,"200 g"),
 ("Soya Granules","Staples","https://thumb.wikimedia.org/wikipedia/commons/thumb/5/5e/Textured_vegetable_protein.jpg/500px-Textured_vegetable_protein.jpg",55,"200 g"),
 ("Sugar","Staples","https://thumb.wikimedia.org/wikipedia/commons/thumb/9/99/Bowl_of_white_sugar.jpg/500px-Bowl_of_white_sugar.jpg",48,"1 kg"),
 ("Salt","Staples","https://thumb.wikimedia.org/wikipedia/commons/thumb/c/c6/Dead_Sea_salt_crystals.jpg/500px-Dead_Sea_salt_crystals.jpg",25,"1 kg"),
 ("Potato Chips","Snacks","https://images.unsplash.com/photo-1566478989037-eec170784d0b?auto=format&fit=crop&w=500&q=85",20,"1 pack"),
 ("Biscuits","Snacks","https://thumb.wikimedia.org/wikipedia/commons/thumb/1/16/Biscuits_perspective.jpg/500px-Biscuits_perspective.jpg",30,"1 pack"),
 ("Chocolate Sandwich Biscuits","Snacks","https://thumb.wikimedia.org/wikipedia/commons/thumb/2/2c/2023_Ciasteczka_Oreo.jpg/500px-2023_Ciasteczka_Oreo.jpg",50,"1 pack"),
 ("Cadbury Dairy Milk","Snacks","https://thumb.wikimedia.org/wikipedia/commons/thumb/d/db/Cadbury_Dairy_Milk_-Mini_Bar-_%283951105262%29.jpg/500px-Cadbury_Dairy_Milk_-Mini_Bar-_%283951105262%29.jpg",45,"40 g"),
 ("Cadbury Dairy Milk Silk","Snacks","https://thumb.wikimedia.org/wikipedia/commons/thumb/7/7c/Dairy_milk_silk.jpg/500px-Dairy_milk_silk.jpg",80,"60 g"),
 ("Cadbury Dairy Milk Oreo","Snacks","https://thumb.wikimedia.org/wikipedia/commons/thumb/5/5d/Cadbury_Dairy_Milk_Oreo.jpg/500px-Cadbury_Dairy_Milk_Oreo.jpg",55,"50 g"),
 ("Cadbury Dairy Milk Caramel","Snacks","https://thumb.wikimedia.org/wikipedia/commons/thumb/5/5e/Cadbury-Dairy-Milk-Caramel-Bar.jpg/500px-Cadbury-Dairy-Milk-Caramel-Bar.jpg",50,"38 g"),
 ("KitKat 4 Finger","Snacks","https://thumb.wikimedia.org/wikipedia/commons/thumb/d/d2/An_Hershey%E2%80%99s%2C_Hershey%E2%80%99s_cookies_and_cream%2C_and_KitKat_bar.jpg/500px-An_Hershey%E2%80%99s%2C_Hershey%E2%80%99s_cookies_and_cream%2C_and_KitKat_bar.jpg",25,"38.5 g"),
 ("Snickers","Snacks","https://thumb.wikimedia.org/wikipedia/commons/thumb/5/57/Snickers-broken.JPG/500px-Snickers-broken.JPG",50,"45 g"),
 ("Twix White","Snacks","https://thumb.wikimedia.org/wikipedia/commons/thumb/0/01/Twix_white_split_%286902053171%29.jpg/500px-Twix_white_split_%286902053171%29.jpg",60,"46 g"),
 ("Ferrero Rocher","Snacks","https://thumb.wikimedia.org/wikipedia/commons/thumb/9/9f/2023_Ferrero_Rocher_%281%29.jpg/500px-2023_Ferrero_Rocher_%281%29.jpg",150,"3 pcs"),
 ("Chocolate Pralines Assortment","Snacks","https://thumb.wikimedia.org/wikipedia/commons/thumb/9/91/013_Austrian_chocolates_in_Vienna_-_assorted_fancy_chocolate_pralines.jpg/500px-013_Austrian_chocolates_in_Vienna_-_assorted_fancy_chocolate_pralines.jpg",180,"6 pcs"),
 ("Popcorn","Snacks","https://thumb.wikimedia.org/wikipedia/commons/thumb/c/c7/Bowl_of_Popcorn_%28Unsplash%29.jpg/500px-Bowl_of_Popcorn_%28Unsplash%29.jpg",45,"100 g"),
 ("Mixed Nuts","Snacks","https://thumb.wikimedia.org/wikipedia/commons/thumb/d/d9/20130126_Mixed_nuts_%28cropped%29.jpg/500px-20130126_Mixed_nuts_%28cropped%29.jpg",220,"250 g"),
 ("Orange Juice","Beverages","https://images.unsplash.com/photo-1600271886742-f049cd451bba?auto=format&fit=crop&w=500&q=85",99,"1 L"),
 ("Tea Powder","Beverages","https://thumb.wikimedia.org/wikipedia/commons/thumb/1/16/Loose_Jasmine_Tea_Leaves.jpg/500px-Loose_Jasmine_Tea_Leaves.jpg",130,"250 g"),
 ("Coffee","Beverages","https://images.unsplash.com/photo-1495474472287-4d71bcdd2085?auto=format&fit=crop&w=500&q=85",240,"100 g"),
 ("Cold Drink","Beverages","https://images.unsplash.com/photo-1629203849820-fdd70d49c38e?auto=format&fit=crop&w=500&q=85",55,"750 ml"),
 ("Diet Coke","Beverages","https://thumb.wikimedia.org/wikipedia/commons/thumb/8/89/Diet_Coke_Can.jpg/500px-Diet_Coke_Can.jpg",40,"300 ml"),
 ("Fresh Chicken","Meat","https://www.licious.in/_next/image?url=https%3A%2F%2Fassets.licious.in%2Foms%2F96ecb596-ea81-db8d-5085-84b530beccd6%2Foriginal%2F1792049382430.webp&w=1920&q=75",220,"500 g"),
 ("Fresh Mutton","Meat","https://images.unsplash.com/photo-1602470520998-f4a52199a3d6?auto=format&fit=crop&w=500&q=85",349,"500 g"),
]
Base.metadata.create_all(engine)
db = SessionLocal()
if not db.query(m.User).filter_by(email="admin@smartbazar.com").first():
    db.add(m.User(name="Smart Bazar Admin", email="admin@smartbazar.com", password_hash=hash_pw("admin123"), is_admin=True))
for n, c, image, pr, u in P:
    product = db.query(m.Product).filter_by(name=n).first()
    if product:
        product.category = c
        product.image = image
        product.price = pr
        product.unit = u
    else:
        db.add(m.Product(name=n, category=c, image=image, price=pr, unit=u, stock=100, description=f"Fresh {n.lower()} delivered to your door."))
db.commit(); print(f"Seeded {len(P)} products. Admin: admin@smartbazar.com / admin123")
