"""DailyCart India-wide seed: multiple cities, stores, products, service vendors, demo accounts.
Run: python seed.py [--force]
"""
import asyncio
import random
import sys

from core import db, new_id, now_iso, hash_password

random.seed(42)

IMG = {
    "rice": "https://images.unsplash.com/photo-1586201375761-83865001e31c?w=400&q=60",
    "milk": "https://images.unsplash.com/photo-1550583724-b2692b85b150?w=400&q=60",
    "oil": "https://images.unsplash.com/photo-1474979266404-7eaacbcd87c5?w=400&q=60",
    "atta": "https://images.unsplash.com/photo-1509440159596-0249088772ff?w=400&q=60",
    "curd": "https://images.unsplash.com/photo-1571212515416-fef01fc43637?w=400&q=60",
    "tomato": "https://images.unsplash.com/photo-1592924357228-91a4daadcfea?w=400&q=60",
    "onion": "https://images.unsplash.com/photo-1518977956812-cd3dbadaaf31?w=400&q=60",
    "potato": "https://images.unsplash.com/photo-1518977676601-b53f82aba655?w=400&q=60",
    "banana": "https://images.unsplash.com/photo-1571771894821-ce9b6c11b08e?w=400&q=60",
    "apple": "https://images.unsplash.com/photo-1560806887-1e4cd0b6cbd6?w=400&q=60",
    "bread": "https://images.unsplash.com/photo-1509440159596-0249088772ff?w=400&q=60",
    "eggs": "https://images.unsplash.com/photo-1582722872445-44dc5f7e3c8f?w=400&q=60",
    "tea": "https://images.unsplash.com/photo-1594631252845-29fc4cc8cde9?w=400&q=60",
    "sugar": "https://images.unsplash.com/photo-1581441363689-1f3c3c414635?w=400&q=60",
    "dal": "https://images.unsplash.com/photo-1610725664285-7c57e6eeac3f?w=400&q=60",
    "salt": "https://images.unsplash.com/photo-1518110925495-5fe2fda0442c?w=400&q=60",
    "biscuit": "https://images.unsplash.com/photo-1558961363-fa8fdf82db35?w=400&q=60",
    "soap": "https://images.unsplash.com/photo-1600857544200-b2f666a9a2ec?w=400&q=60",
    "shampoo": "https://images.unsplash.com/photo-1631729371254-42c2892f0e6e?w=400&q=60",
    "detergent": "https://images.unsplash.com/photo-1610557892470-55d9e80c0bce?w=400&q=60",
    "paneer": "https://images.unsplash.com/photo-1631452180519-c014fe946bc7?w=400&q=60",
    "ghee": "https://images.unsplash.com/photo-1631452180775-7c5d29e15b23?w=400&q=60",
    "chilli": "https://images.unsplash.com/photo-1583300347349-8b4d0a4e6d5c?w=400&q=60",
    "turmeric": "https://images.unsplash.com/photo-1615485500704-8e990f9900f7?w=400&q=60",
    "store": "https://images.unsplash.com/photo-1604719312566-8912e9227c6a?w=600&q=60",
    "store2": "https://images.unsplash.com/photo-1578916171728-46686eac8d58?w=600&q=60",
    "store3": "https://images.unsplash.com/photo-1601600576337-c1d8a0d1373c?w=600&q=60",
    "store4": "https://images.unsplash.com/photo-1580913428023-02c695666d61?w=600&q=60",
    "store5": "https://images.unsplash.com/photo-1534723452862-4c874018d66d?w=600&q=60",
    "store6": "https://images.unsplash.com/photo-1588964895597-cfccd6e2dbf9?w=600&q=60",
    "plumber": "https://images.unsplash.com/photo-1621905251189-08b45d6a269e?w=600&q=60",
    "electrician": "https://images.unsplash.com/photo-1621905252507-b35492cc74b4?w=600&q=60",
    "cleaning": "https://images.unsplash.com/photo-1581578731548-c64695cc6952?w=600&q=60",
    "ac": "https://images.unsplash.com/photo-1581094794329-c8112a89af12?w=600&q=60",
    "beauty": "https://images.unsplash.com/photo-1560066984-138dadb4c035?w=600&q=60",
    "appliance": "https://images.unsplash.com/photo-1581092160562-40aa08e78837?w=600&q=60",
}

CITIES = [
    {"name": "Hyderabad", "state": "Telangana", "lat": 17.3850, "lng": 78.4867},
    {"name": "Bangalore", "state": "Karnataka", "lat": 12.9716, "lng": 77.5946},
    {"name": "Visakhapatnam", "state": "Andhra Pradesh", "lat": 17.6868, "lng": 83.2185},
    {"name": "Bhimavaram", "state": "Andhra Pradesh", "lat": 16.5449, "lng": 81.5212},
    {"name": "Pune", "state": "Maharashtra", "lat": 18.5204, "lng": 73.8567},
    {"name": "Delhi", "state": "Delhi", "lat": 28.6139, "lng": 77.2090},
    {"name": "Mumbai", "state": "Maharashtra", "lat": 19.0760, "lng": 72.8777},
    {"name": "Chennai", "state": "Tamil Nadu", "lat": 13.0827, "lng": 80.2707},
]
# Cities with seeded supply (first 6)
SUPPLY_CITIES = CITIES[:6]

CATEGORIES = [
    {"slug": "grocery", "name": "Grocery & Staples", "kind": "product", "icon": "shopping-basket"},
    {"slug": "dairy", "name": "Dairy & Eggs", "kind": "product", "icon": "milk"},
    {"slug": "fruits-veg", "name": "Fruits & Vegetables", "kind": "product", "icon": "apple"},
    {"slug": "snacks", "name": "Snacks & Beverages", "kind": "product", "icon": "cookie"},
    {"slug": "household", "name": "Household & Personal Care", "kind": "product", "icon": "spray-can"},
    {"slug": "plumber", "name": "Plumbing", "kind": "service", "icon": "wrench"},
    {"slug": "electrician", "name": "Electrical", "kind": "service", "icon": "zap"},
    {"slug": "cleaning", "name": "Home Cleaning", "kind": "service", "icon": "sparkles"},
    {"slug": "ac-repair", "name": "AC Repair", "kind": "service", "icon": "snowflake"},
    {"slug": "beauty", "name": "Salon & Beauty", "kind": "service", "icon": "scissors"},
    {"slug": "appliance", "name": "Appliance Repair", "kind": "service", "icon": "settings"},
]

MASTER_PRODUCTS = [
    ("Sona Masoori Rice", "grocery", 68, 75, "1 kg", "rice"),
    ("Basmati Rice Premium", "grocery", 145, 160, "1 kg", "rice"),
    ("Whole Wheat Atta", "grocery", 260, 285, "5 kg", "atta"),
    ("Toor Dal", "grocery", 155, 170, "1 kg", "dal"),
    ("Moong Dal", "grocery", 130, 142, "1 kg", "dal"),
    ("Sunflower Oil", "grocery", 145, 158, "1 L", "oil"),
    ("Groundnut Oil", "grocery", 210, 230, "1 L", "oil"),
    ("Iodised Salt", "grocery", 24, 28, "1 kg", "salt"),
    ("Sugar", "grocery", 46, 52, "1 kg", "sugar"),
    ("Red Chilli Powder", "grocery", 88, 95, "200 g", "chilli"),
    ("Turmeric Powder", "grocery", 52, 58, "200 g", "turmeric"),
    ("Assam Tea", "snacks", 140, 155, "250 g", "tea"),
    ("Marie Biscuits", "snacks", 30, 35, "250 g", "biscuit"),
    ("Fresh Milk", "dairy", 28, 30, "500 ml", "milk"),
    ("Full Cream Milk", "dairy", 33, 36, "500 ml", "milk"),
    ("Fresh Curd", "dairy", 35, 40, "400 g", "curd"),
    ("Paneer", "dairy", 90, 99, "200 g", "paneer"),
    ("Pure Cow Ghee", "dairy", 320, 350, "500 ml", "ghee"),
    ("Farm Eggs", "dairy", 84, 90, "12 pcs", "eggs"),
    ("Tomatoes", "fruits-veg", 32, 38, "1 kg", "tomato"),
    ("Onions", "fruits-veg", 35, 42, "1 kg", "onion"),
    ("Potatoes", "fruits-veg", 28, 34, "1 kg", "potato"),
    ("Bananas", "fruits-veg", 48, 55, "1 dozen", "banana"),
    ("Apples Shimla", "fruits-veg", 160, 180, "1 kg", "apple"),
    ("Bath Soap", "household", 38, 42, "100 g", "soap"),
    ("Shampoo", "household", 185, 199, "340 ml", "shampoo"),
    ("Detergent Powder", "household", 115, 125, "1 kg", "detergent"),
    ("Brown Bread", "snacks", 45, 50, "400 g", "bread"),
]

STORE_NAMES = [
    ("Sri Lakshmi Kirana", "store"), ("Green Valley Mart", "store2"),
    ("Annapurna Super Store", "store"), ("Daily Fresh Kirana", "store2"),
    ("Balaji General Stores", "store"), ("New Bharat Provision", "store2"),
    ("Om Sai Kirana & General", "store"), ("City Fresh Mart", "store2"),
    ("Sri Venkateswara Stores", "store"), ("Apna Bazaar Kirana", "store2"),
    ("Gokul Dairy & Grocery", "store"), ("Metro Kirana Corner", "store2"),
]

SERVICE_ARCHETYPES = [
    {"name": "{first} Home Services", "cats": ["plumber", "cleaning"], "img": "plumber",
     "services": [("Tap & Pipe Leak Repair", "plumber", 299, 45), ("Bathroom Fitting Install", "plumber", 549, 90),
                  ("2BHK Deep Cleaning", "cleaning", 1499, 180), ("Kitchen Deep Clean", "cleaning", 899, 120)]},
    {"name": "{first} Electricals", "cats": ["electrician", "ac-repair"], "img": "electrician",
     "services": [("Switchboard & Wiring Fix", "electrician", 399, 60), ("Fan Installation", "electrician", 249, 45),
                  ("AC Gas Refill & Service", "ac-repair", 899, 90), ("AC Deep Service (Split)", "ac-repair", 649, 75)]},
    {"name": "{first} Beauty At Home", "cats": ["beauty"], "img": "beauty",
     "services": [("Salon at Home - Haircut", "beauty", 349, 45), ("Facial & Cleanup", "beauty", 799, 75),
                  ("Bridal Makeup Trial", "beauty", 2499, 120)]},
    {"name": "{first} Appliance Care", "cats": ["appliance", "ac-repair"], "img": "appliance",
     "services": [("Washing Machine Repair", "appliance", 449, 60), ("Refrigerator Repair", "appliance", 499, 60),
                  ("Microwave Repair", "appliance", 349, 45)]},
]

FIRST_NAMES = ["Ravi", "Suresh", "Anand", "Kiran", "Mohan", "Prakash", "Deepa", "Sunita", "Rajesh", "Venkat", "Arjun", "Meena"]


def jitter(base, spread=0.02):
    return base + random.uniform(-spread, spread)


async def ensure_indexes():
    await db.vendors.create_index([("location", "2dsphere")])
    await db.vendors.create_index("user_id")
    await db.products.create_index("vendor_id")
    await db.services.create_index("vendor_id")
    await db.orders.create_index("customer_id")
    await db.orders.create_index("vendor_id")
    await db.bookings.create_index("customer_id")
    await db.bookings.create_index("vendor_id")
    await db.users.create_index("email")
    await db.users.create_index("phone")


async def seed(force=False):
    existing = await db.vendors.count_documents({})
    if existing > 0 and not force:
        print(f"Seed skipped: {existing} vendors already present. Use --force to reseed.")
        await ensure_indexes()
        return

    if force:
        for col in ("users", "vendors", "products", "services", "categories", "cities",
                    "orders", "bookings", "reviews", "disputes", "otps", "audit_log"):
            await db[col].delete_many({})

    await ensure_indexes()

    await db.cities.insert_many([dict(c, id=new_id()) for c in CITIES])
    await db.categories.insert_many([dict(c, id=new_id()) for c in CATEGORIES])

    pw = hash_password("Demo@123")
    demo_users = [
        {"id": "usr-demo-customer", "name": "Lakshmi Devi", "email": "customer@dailycart.in",
         "phone": "9999900001", "password_hash": pw, "capabilities": ["customer"], "created_at": now_iso()},
        {"id": "usr-demo-admin", "name": "Ops Admin", "email": "admin@dailycart.in",
         "phone": "9999900099", "password_hash": hash_password("Admin@123"),
         "capabilities": ["admin", "customer"], "created_at": now_iso()},
    ]
    await db.users.insert_many([dict(u) for u in demo_users])

    stores_created = 0
    vendors_created = 0
    store_idx = 0
    name_idx = 0

    for ci, city in enumerate(SUPPLY_CITIES):
        # 2 stores per city
        for s in range(2):
            store_name, img_key = STORE_NAMES[store_idx % len(STORE_NAMES)]
            store_idx += 1
            owner_email = f"store{store_idx}@dailycart.in"
            demo_owner = ci == 0 and s == 0
            owner = {
                "id": new_id() if not demo_owner else "usr-demo-mart",
                "name": f"{store_name} Owner",
                "email": "vendor.mart@dailycart.in" if demo_owner else owner_email,
                "phone": "9999900004" if demo_owner else f"98{random.randint(10000000, 99999999)}",
                "password_hash": pw, "capabilities": ["customer", "mart_vendor"], "created_at": now_iso(),
            }
            await db.users.insert_one(dict(owner))
            vendor = {
                "id": new_id(),
                "user_id": owner["id"],
                "type": "mart",
                "name": store_name if store_idx <= len(STORE_NAMES) else f"{store_name} {city['name']}",
                "description": "Your neighbourhood kirana for daily essentials, fresh stock every morning.",
                "category_slugs": ["grocery", "dairy", "fruits-veg", "snacks", "household"],
                "address": f"{random.randint(1, 99)}, Main Road, {city['name']}",
                "city": city["name"],
                "location": {"type": "Point", "coordinates": [jitter(city["lng"]), jitter(city["lat"])]},
                "image": IMG[img_key],
                "rating": round(random.uniform(3.9, 4.8), 1),
                "review_count": random.randint(12, 80),
                "min_order": random.choice([0, 99, 149]),
                "delivery_fee": random.choice([15, 20, 25, 30]),
                "kyc_status": "approved",
                "kyc": {"id_type": "gstin", "id_number": f"36AA{random.randint(10000, 99999)}C1Z{random.randint(0, 9)}",
                        "submitted_at": now_iso(), "decided_at": now_iso()},
                "is_active": True, "is_open": True, "availability": None,
                "created_at": now_iso(),
            }
            await db.vendors.insert_one(dict(vendor))
            stores_created += 1
            # products subset
            picks = random.sample(MASTER_PRODUCTS, k=random.randint(14, 20))
            for (pname, cat, price, mrp, unit, img) in picks:
                await db.products.insert_one({
                    "id": new_id(), "vendor_id": vendor["id"], "name": pname, "category_slug": cat,
                    "price": float(price + random.choice([-2, 0, 0, 2, 3])), "mrp": float(mrp),
                    "unit": unit, "stock_qty": random.randint(15, 120),
                    "image": IMG[img], "is_available": True, "created_at": now_iso(),
                })

        # 2 service vendors per city
        for s in range(2):
            arch = SERVICE_ARCHETYPES[(ci * 2 + s) % len(SERVICE_ARCHETYPES)]
            first = FIRST_NAMES[name_idx % len(FIRST_NAMES)]
            name_idx += 1
            v_name = arch["name"].format(first=first)
            demo_owner = ci == 0 and s == 0
            owner = {
                "id": new_id() if not demo_owner else "usr-demo-service",
                "name": f"{first} Kumar",
                "email": "vendor.service@dailycart.in" if demo_owner else f"pro{ci}{s}@dailycart.in",
                "phone": "9999900003" if demo_owner else f"97{random.randint(10000000, 99999999)}",
                "password_hash": pw, "capabilities": ["customer", "service_vendor"], "created_at": now_iso(),
            }
            await db.users.insert_one(dict(owner))
            vendor = {
                "id": new_id(),
                "user_id": owner["id"],
                "type": "service",
                "name": v_name,
                "description": "Verified local professional. On-time service with upfront pricing.",
                "category_slugs": arch["cats"],
                "address": f"{random.randint(1, 99)}, Service Lane, {city['name']}",
                "city": city["name"],
                "location": {"type": "Point", "coordinates": [jitter(city["lng"]), jitter(city["lat"])]},
                "image": IMG[arch["img"]],
                "rating": round(random.uniform(4.0, 4.9), 1),
                "review_count": random.randint(8, 60),
                "min_order": 0, "delivery_fee": 0,
                "kyc_status": "approved",
                "kyc": {"id_type": "aadhaar", "id_number": f"XXXX-XXXX-{random.randint(1000, 9999)}",
                        "submitted_at": now_iso(), "decided_at": now_iso()},
                "is_active": True, "is_open": True,
                "availability": {d: ["09:00", "10:00", "11:00", "12:00", "14:00", "15:00", "16:00", "17:00", "18:00"]
                                 for d in ("mon", "tue", "wed", "thu", "fri", "sat", "sun")},
                "created_at": now_iso(),
            }
            await db.vendors.insert_one(dict(vendor))
            vendors_created += 1
            for (sname, cat, price, dur) in arch["services"]:
                await db.services.insert_one({
                    "id": new_id(), "vendor_id": vendor["id"], "name": sname, "category_slug": cat,
                    "description": f"{sname} by {v_name}. Includes inspection and standard materials.",
                    "base_price": float(price), "duration_minutes": dur,
                    "image": IMG[arch["img"]], "is_available": True, "created_at": now_iso(),
                })

    # One pending-KYC vendor for admin demo (in Hyderabad)
    hyd = SUPPLY_CITIES[0]
    pending_owner = {"id": new_id(), "name": "New Vendor Demo", "email": "pending.vendor@dailycart.in",
                     "phone": f"96{random.randint(10000000, 99999999)}", "password_hash": pw,
                     "capabilities": ["customer", "mart_vendor"], "created_at": now_iso()}
    await db.users.insert_one(dict(pending_owner))
    await db.vendors.insert_one({
        "id": new_id(), "user_id": pending_owner["id"], "type": "mart",
        "name": "Fresh Start Kirana (New)", "description": "Newly registered store awaiting verification.",
        "category_slugs": ["grocery"], "address": "12, New Colony", "city": hyd["name"],
        "location": {"type": "Point", "coordinates": [jitter(hyd["lng"]), jitter(hyd["lat"])]},
        "image": IMG["store"], "rating": 0, "review_count": 0, "min_order": 0, "delivery_fee": 25,
        "kyc_status": "pending",
        "kyc": {"id_type": "gstin", "id_number": "36ZZ99999Z1Z9", "submitted_at": now_iso()},
        "is_active": True, "is_open": True, "availability": None, "created_at": now_iso(),
    })

    total_products = await db.products.count_documents({})
    total_services = await db.services.count_documents({})
    print(f"Seeded: {len(CITIES)} cities, {stores_created} stores, {vendors_created} service vendors, "
          f"{total_products} products, {total_services} services + demo accounts")


if __name__ == "__main__":
    asyncio.run(seed(force="--force" in sys.argv))
