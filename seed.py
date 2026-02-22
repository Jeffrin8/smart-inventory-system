from app import app, db
from models import User, Category, Supplier, Product, StockHistory
from werkzeug.security import generate_password_hash
from datetime import datetime, timedelta
import random

def seed_database():
    with app.app_context():
        # Clear existing data
        db.drop_all()
        db.create_all()

        print("Seeding database...")

        # 1. Create Users
        admin = User(
            username='admin',
            email='admin@example.com',
            password_hash=generate_password_hash('admin123'),
            role='admin'
        )
        staff = User(
            username='staff',
            email='staff@example.com',
            password_hash=generate_password_hash('staff123'),
            role='staff'
        )
        db.session.add_all([admin, staff])
        db.session.commit()
        print("Users created: admin/admin123, staff/staff123")

        # 2. Create Categories
        categories = [
            Category(name="Electronics", description="Gadgets and electronic devices"),
            Category(name="Stationery", description="Office and college supplies"),
            Category(name="Furniture", description="Desks, chairs, and tables")
        ]
        db.session.add_all(categories)
        db.session.commit()

        # 3. Create Suppliers
        suppliers = [
            Supplier(name="TechCorp India", contact_email="contact@techcorp.in", phone="9876543210"),
            Supplier(name="Global Supplies", contact_email="sales@globalsupplies.com", phone="9876543211")
        ]
        db.session.add_all(suppliers)
        db.session.commit()

        # 4. Create Products
        products_data = [
            {"name": "Arduino Uno R3", "cat": 0, "sup": 0, "price": 450.00, "qty": 50, "min": 15},
            {"name": "Raspberry Pi 4", "cat": 0, "sup": 0, "price": 3500.00, "qty": 8, "min": 10}, # Low stock
            {"name": "A4 Print Paper (Ream)", "cat": 1, "sup": 1, "price": 200.00, "qty": 120, "min": 20},
            {"name": "Whiteboard Markers", "cat": 1, "sup": 1, "price": 50.00, "qty": 15, "min": 20}, # Low stock
            {"name": "Lab Stool", "cat": 2, "sup": 1, "price": 850.00, "qty": 0, "min": 5}, # Out of stock
        ]

        products = []
        for p in products_data:
            prod = Product(
                name=p["name"],
                category_id=categories[p["cat"]].id,
                supplier_id=suppliers[p["sup"]].id,
                price=p["price"],
                quantity=p["qty"],
                min_stock=p["min"]
            )
            products.append(prod)
        db.session.add_all(products)
        db.session.commit()
        
        # 5. Create Mock Stock History (crucial for ML testing)
        history_records = []
        today = datetime.utcnow()
        
        for prod in products:
            # Add initial STOCK_IN
            history_records.append(StockHistory(
                product_id=prod.id,
                change_type='STOCK_IN',
                quantity_changed=prod.quantity + 20, # Pretend we had more before
                notes='Initial wholesale purchase',
                timestamp=today - timedelta(days=30),
                user_id=admin.id
            ))
            
            # Add some STOCK_OUT to simulate usage over the last 30 days
            # Specially for Raspberry Pi to trigger ML prediction later
            for i in range(1, 15):
                out_qty = random.randint(1, 3)
                history_records.append(StockHistory(
                    product_id=prod.id,
                    change_type='STOCK_OUT',
                    quantity_changed=-out_qty,
                    notes='Lab usage',
                    timestamp=today - timedelta(days=30 - i*2),
                    user_id=staff.id
                ))
                
        db.session.add_all(history_records)
        db.session.commit()
        
        print("Pre-populated data created successfully!")
        print("Mock stock history generated for ML.")

if __name__ == '__main__':
    seed_database()
