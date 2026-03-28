"""Seed database with realistic test data."""

import asyncio
import random
from datetime import datetime, timedelta, timezone

from passlib.hash import bcrypt

from src.database import async_session
from src.models import AdminUser, Business, Contact, Invoice, Product, Transaction


async def seed():
    async with async_session() as db:
        # Create admin
        admin = AdminUser(
            username="admin",
            password_hash=bcrypt.hash("admin123"),
            name="Platform Admin",
            role="super_admin",
        )
        db.add(admin)

        # Create sample businesses
        businesses_data = [
            ("Ramesh General Store", "Ramesh Kumar", "+919876543210"),
            ("Gupta Electronics", "Suresh Gupta", "+919876543211"),
            ("Priya Beauty Parlour", "Priya Sharma", "+919876543212"),
            ("Raj Hardware", "Rajesh Singh", "+919876543213"),
            ("Mahalaxmi Kirana", "Lakshmi Devi", "+919876543214"),
        ]

        businesses = []
        for name, owner, phone in businesses_data:
            biz = Business(
                phone_number=phone,
                business_name=name,
                owner_name=owner,
                language="hinglish",
                subscription_plan=random.choice(["free", "basic", "pro"]),
                onboarded_at=datetime.now(timezone.utc) - timedelta(days=random.randint(7, 90)),
                last_active_at=datetime.now(timezone.utc) - timedelta(hours=random.randint(0, 48)),
            )
            db.add(biz)
            businesses.append(biz)

        await db.flush()

        # Add contacts and transactions for each business
        customer_names = [
            "Sharma ji", "Rajesh Verma", "Mohan Gupta", "Amit Kumar", "Sanjay Patel",
            "Ravi Shankar", "Delhi Wholesale", "Mumbai Traders", "Vikas Enterprises",
            "Ramesh Chauhan", "Sunita Devi", "Deepak Jain",
        ]
        product_names = [
            ("Cement", 40000, "bag"), ("Sand", 5000, "kg"), ("Paint", 25000, "litre"),
            ("Wire", 8000, "metre"), ("Steel Rod", 6500, "kg"), ("Brick", 800, "piece"),
        ]

        for biz in businesses:
            contacts = []
            for i, cname in enumerate(random.sample(customer_names, min(8, len(customer_names)))):
                c = Contact(
                    business_id=biz.id,
                    name=cname,
                    name_normalized=cname.lower().replace(" ji", "").strip(),
                    phone_number=f"+91987654{random.randint(1000, 9999)}" if random.random() > 0.3 else None,
                    contact_type="supplier" if "Wholesale" in cname or "Traders" in cname else "customer",
                    running_balance=random.randint(-500000, 2000000),
                )
                db.add(c)
                contacts.append(c)

            await db.flush()

            # Products
            for pname, price, unit in random.sample(product_names, min(4, len(product_names))):
                p = Product(
                    business_id=biz.id,
                    name=pname,
                    name_normalized=pname.lower(),
                    selling_price=price,
                    purchase_price=int(price * 0.7),
                    unit=unit,
                    current_stock=random.randint(5, 200),
                    low_stock_threshold=10,
                    gst_rate=random.choice([5, 12, 18]),
                )
                db.add(p)

            # Transactions (last 30 days)
            types = ["SALE", "PURCHASE", "PAYMENT_IN", "PAYMENT_OUT", "EXPENSE"]
            for _ in range(random.randint(30, 100)):
                txn_type = random.choices(types, weights=[40, 15, 20, 10, 15])[0]
                contact = random.choice(contacts) if txn_type != "EXPENSE" else None
                txn = Transaction(
                    business_id=biz.id,
                    contact_id=contact.id if contact else None,
                    type=txn_type,
                    amount=random.randint(10000, 5000000),
                    payment_mode=random.choice(["cash", "credit", "upi"]),
                    description=f"Sample {txn_type.lower()} transaction",
                    transaction_date=datetime.now(timezone.utc) - timedelta(
                        days=random.randint(0, 30),
                        hours=random.randint(8, 20),
                    ),
                )
                db.add(txn)

        await db.commit()
        print("Database seeded successfully!")
        print(f"  - 1 admin user (admin / admin123)")
        print(f"  - {len(businesses)} businesses with contacts, products, and transactions")


if __name__ == "__main__":
    asyncio.run(seed())
