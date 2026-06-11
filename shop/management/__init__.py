"""
Management command to seed the database with sample products.
Usage: python manage.py seed_data
"""
from django.core.management.base import BaseCommand
from shop.models import Category, Product


class Command(BaseCommand):
    help = 'Seed database with sample electronics products'

    def handle(self, *args, **options):
        # Categories
        cats = {
            'smartphones': Category.objects.get_or_create(name='Smartphones', slug='smartphones')[0],
            'laptops': Category.objects.get_or_create(name='Laptops', slug='laptops')[0],
            'audio': Category.objects.get_or_create(name='Audio', slug='audio')[0],
            'cameras': Category.objects.get_or_create(name='Cameras', slug='cameras')[0],
            'gaming': Category.objects.get_or_create(name='Gaming', slug='gaming')[0],
            'tvs': Category.objects.get_or_create(name='TVs & Displays', slug='tvs')[0],
        }

        products = [
            dict(name='ProMax X15 Smartphone', slug='promax-x15', category=cats['smartphones'],
                 price='899.99', old_price='1099.99', stock=25, is_featured=True, is_bestseller=True,
                 description='The latest flagship smartphone with 6.7" OLED display, 200MP camera, 5000mAh battery.'),
            dict(name='UltraBook Pro 14"', slug='ultrabook-pro-14', category=cats['laptops'],
                 price='1199.00', old_price='1499.00', stock=15, is_featured=True, is_bestseller=False,
                 description='Thin and light laptop with Intel Core i7, 16GB RAM, 512GB SSD.'),
            dict(name='SoundMax Wireless Headphones', slug='soundmax-wireless', category=cats['audio'],
                 price='149.99', old_price='199.99', stock=50, is_featured=True, is_bestseller=True,
                 description='Premium noise-cancelling wireless headphones with 30-hour battery life.'),
            dict(name='4K Action Camera Pro', slug='4k-action-camera-pro', category=cats['cameras'],
                 price='349.99', old_price='449.99', stock=20, is_featured=False, is_bestseller=True,
                 description='Waterproof 4K action camera with image stabilization and WiFi connectivity.'),
            dict(name='GameZone Controller Elite', slug='gamezone-controller-elite', category=cats['gaming'],
                 price='79.99', old_price=None, stock=100, is_featured=True, is_bestseller=False,
                 description='Professional gaming controller with haptic feedback and 40-hour battery.'),
            dict(name='CrystalView 55" 4K TV', slug='crystalview-55-4k', category=cats['tvs'],
                 price='699.00', old_price='899.00', stock=10, is_featured=True, is_bestseller=True,
                 description='55-inch 4K QLED Smart TV with HDR10+, built-in Alexa, and 120Hz refresh rate.'),
            dict(name='EarPods Ultra Wireless', slug='earpods-ultra-wireless', category=cats['audio'],
                 price='89.99', old_price='129.99', stock=75, is_featured=False, is_bestseller=True,
                 description='True wireless earbuds with active noise cancellation and 8-hour playtime.'),
            dict(name='SlimBook Air 13"', slug='slimbook-air-13', category=cats['laptops'],
                 price='799.00', old_price=None, stock=30, is_featured=True, is_bestseller=False,
                 description='Ultra-slim 13" laptop ideal for students and professionals on the go.'),
        ]

        for p in products:
            obj, created = Product.objects.get_or_create(slug=p['slug'], defaults=p)
            status = 'Created' if created else 'Already exists'
            self.stdout.write(f'{status}: {obj.name}')

        self.stdout.write(self.style.SUCCESS('\n✓ Sample data seeded successfully!'))
        self.stdout.write('Now run: python manage.py runserver')
