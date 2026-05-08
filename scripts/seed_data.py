#!/usr/bin/env python
"""
Seed sample data for development and testing.
Usage: python manage.py shell < scripts/seed_data.py
"""

from apps.accounts.models import User
from apps.catalog.models import Category, Product
from apps.orders.models import Order, OrderItem
from decimal import Decimal
import random

print("🌱 Seeding database with sample data...")

# Clear existing data (optional)
# User.objects.all().delete()
# Category.objects.all().delete()
# Product.objects.all().delete()
# Order.objects.all().delete()

# Create users
print("👥 Creating users...")
admin_user, _ = User.objects.get_or_create(
    username='admin',
    defaults={
        'email': 'admin@example.com',
        'is_staff': True,
        'is_superuser': True,
        'first_name': 'Admin',
    }
)
admin_user.set_password('admin123')
admin_user.save()

regular_user, _ = User.objects.get_or_create(
    username='john',
    defaults={
        'email': 'john@example.com',
        'first_name': 'John',
        'last_name': 'Doe',
    }
)
regular_user.set_password('john123')
regular_user.save()

# Create categories
print("📂 Creating categories...")
categories_data = [
    {'name': 'Electronics', 'description': 'Electronic devices and gadgets'},
    {'name': 'Clothing', 'description': 'Apparel and fashion items'},
    {'name': 'Books', 'description': 'Books and reading materials'},
    {'name': 'Home & Garden', 'description': 'Home and garden products'},
    {'name': 'Sports', 'description': 'Sports equipment and gear'},
]

categories = []
for cat_data in categories_data:
    category, _ = Category.objects.get_or_create(
        name=cat_data['name'],
        defaults={'description': cat_data['description']}
    )
    categories.append(category)

# Create products
print("🛍️  Creating products...")
products_data = [
    # Electronics
    ('Laptop Pro', 'High-performance laptop for professionals', 1299.99, 'electronics', 15),
    ('Wireless Mouse', 'Ergonomic wireless mouse with 2.4GHz connection', 29.99, 'electronics', 50),
    ('USB-C Hub', 'Multi-port USB-C hub with HDMI and SD reader', 49.99, 'electronics', 30),
    ('Monitor 4K', '27-inch 4K UHD monitor for creative work', 399.99, 'electronics', 10),
    
    # Clothing
    ('Cotton T-Shirt', 'Comfortable 100% cotton t-shirt', 19.99, 'clothing', 100),
    ('Jeans Blue', 'Classic fit denim jeans', 59.99, 'clothing', 80),
    ('Running Shoes', 'Professional running shoes with cushioning', 129.99, 'clothing', 40),
    
    # Books
    ('Clean Code', 'A Handbook of Agile Software Craftsmanship', 34.99, 'books', 25),
    ('Design Patterns', 'Elements of Reusable Object-Oriented Software', 44.99, 'books', 20),
    
    # Home & Garden
    ('Coffee Maker', 'Programmable coffee maker with timer', 79.99, 'home & garden', 15),
    ('Plant Pot', 'Ceramic plant pot with drainage', 14.99, 'home & garden', 100),
    
    # Sports
    ('Yoga Mat', 'Non-slip yoga mat with carrying strap', 39.99, 'sports', 50),
    ('Running Belt', 'Waist belt for carrying phone and keys', 19.99, 'sports', 70),
]

products = []
for name, description, price, category_name, inventory in products_data:
    category = next((c for c in categories if c.name.lower() == category_name), categories[0])
    product, _ = Product.objects.get_or_create(
        name=name,
        defaults={
            'description': description,
            'price': Decimal(str(price)),
            'category': category,
            'inventory_count': inventory,
            'active': True,
        }
    )
    products.append(product)

# Create orders
print("📦 Creating orders...")
for i in range(5):
    reference = f"ORD-{1000 + i}"
    order, created = Order.objects.get_or_create(
        reference=reference,
        defaults={
            'user': regular_user,
            'status': random.choice(['pending', 'processing', 'completed']),
        }
    )
    
    if created:
        # Add random items to order
        for _ in range(random.randint(1, 3)):
            product = random.choice(products)
            quantity = random.randint(1, 5)
            unit_price = product.price
            
            OrderItem.objects.create(
                order=order,
                product=product,
                quantity=quantity,
                unit_price=unit_price,
            )
        
        # Calculate total
        total = sum(item.quantity * item.unit_price for item in order.items.all())
        order.total_amount = total
        order.save()

print("\n✅ Database seeding completed!")
print(f"✓ Users: {User.objects.count()}")
print(f"✓ Categories: {Category.objects.count()}")
print(f"✓ Products: {Product.objects.count()}")
print(f"✓ Orders: {Order.objects.count()}")
print(f"✓ Order Items: {OrderItem.objects.count()}")

print("\n🎯 Quick start:")
print("  - Admin: username='admin', password='admin123'")
print("  - User: username='john', password='john123'")
print("  - API: http://localhost:8000/api/")
print("  - Admin Panel: http://localhost:8000/admin/")
