from django.core.management.base import BaseCommand
from django.db import transaction

from models import Category, Product, Customer, Supplier


class Command(BaseCommand):
    help = 'Seed database with sample Category, Product, Customer, Supplier data (5 each). Then delete 3rd and update 4th of each model.'

    SAMPLE_CATEGORIES = [
        {"name": "Electronics", "description": "Electronics and gadgets."},
        {"name": "Books", "description": "Books and stationery."},
        {"name": "Clothing", "description": "Men and Women clothes."},
        {"name": "Home", "description": "Home and kitchen."},
        {"name": "Toys", "description": "Kids toys."},
    ]

    SAMPLE_SUPPLIERS = [
        {"name": "Acme Supplies", "contact_email": "sales@acme.example"},
        {"name": "Global Traders", "contact_email": "contact@global.example"},
        {"name": "FreshStock", "contact_email": "info@fresh.example"},
        {"name": "Omega Co", "contact_email": "hello@omega.example"},
        {"name": "PrimeGoods", "contact_email": "prime@goods.example"},
    ]

    SAMPLE_CUSTOMERS = [
        {"name": "Ali Karimov", "email": "ali@example.com"},
        {"name": "Madina Rustamova", "email": "madina@example.com"},
        {"name": "Bekzod Ergashev", "email": "bekzod@example.com"},
        {"name": "Laylo Xasanova", "email": "laylo@example.com"},
        {"name": "Javlon Mirzayev", "email": "javlon@example.com"},
    ]

    SAMPLE_PRODUCTS = [
        {"name": "Smartphone", "price": 299.99, "stock": 50},
        {"name": "Notebook", "price": 5.50, "stock": 200},
        {"name": "Jeans", "price": 39.99, "stock": 80},
        {"name": "Blender", "price": 49.90, "stock": 30},
        {"name": "Toy Car", "price": 9.99, "stock": 150},
    ]

    @transaction.atomic
    def handle(self, *args, **options):
        self.stdout.write('Seeding categories...')
        categories = []
        for c in self.SAMPLE_CATEGORIES:
            obj, created = Category.objects.get_or_create(
                name=c['name'],
                defaults={'description': c.get('description', '')}
            )
            categories.append(obj)

        self.stdout.write('Seeding suppliers...')
        suppliers = []
        for s in self.SAMPLE_SUPPLIERS:
            obj, created = Supplier.objects.get_or_create(
                name=s['name'],
                defaults={'contact_email': s.get('contact_email', '')}
            )
            suppliers.append(obj)

        self.stdout.write('Seeding customers...')
        customers = []
        for cust in self.SAMPLE_CUSTOMERS:
            obj, created = Customer.objects.get_or_create(
                name=cust['name'],
                defaults={'email': cust.get('email', '')}
            )
            customers.append(obj)

        self.stdout.write('Seeding products...')
        products = []
        for i, p in enumerate(self.SAMPLE_PRODUCTS):
            category = categories[i % len(categories)]
            supplier = suppliers[i % len(suppliers)]
            obj, created = Product.objects.get_or_create(
                name=p['name'],
                defaults={
                    'category': category,
                    'supplier': supplier,
                    'price': p['price'],
                    'stock': p['stock']
                }
            )
            obj.category = category
            obj.supplier = supplier
            obj.price = p['price']
            obj.stock = p['stock']
            obj.save()
            products.append(obj)

        def delete_third_and_update_fourth(queryset, name):
            objs = list(queryset.order_by('id'))
            if len(objs) >= 3:
                objs[2].delete()
            objs = list(queryset.order_by('id'))
            if len(objs) >= 4:
                fourth = objs[3]
                fourth.name = f"{fourth.name} (updated)"
                if hasattr(fourth, 'price'):
                    fourth.price += 1
                fourth.save()

        delete_third_and_update_fourth(Category.objects.all(), 'Category')
        delete_third_and_update_fourth(Supplier.objects.all(), 'Supplier')
        delete_third_and_update_fourth(Customer.objects.all(), 'Customer')
        delete_third_and_update_fourth(Product.objects.all(), 'Product')

        self.stdout.write(self.style.SUCCESS('Seeding finished.'))
