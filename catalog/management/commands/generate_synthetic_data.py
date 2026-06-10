import random
from django.core.management.base import BaseCommand
from catalog.models import Product, Category, Brand

class Command(BaseCommand):
    help = 'Generates 10,000 synthetic products for demonstration purposes'

    def handle(self, *args, **kwargs):
        categories_data = ['Electronics', 'Clothing', 'Home & Garden', 'Sports', 'Toys']
        brands_data = ['Acme Corp', 'Globex', 'Soylent', 'Initech', 'Umbrella']
        
        adjectives = ['Durable', 'Waterproof', 'Ergonomic', 'Wireless', 'Portable', 'Comfortable', 'Lightweight']
        nouns = ['Laptop', 'Sneakers', 'Chair', 'Headphones', 'Backpack', 'Bottle', 'Watch']
        
        self.stdout.write('Creating categories and brands...')
        categories = [Category.objects.get_or_create(name=c)[0] for c in categories_data]
        brands = [Brand.objects.get_or_create(name=b)[0] for b in brands_data]

        products_to_create = []
        
        self.stdout.write('Generating 10,000 products...')
        for i in range(10000):
            cat = random.choice(categories)
            brand = random.choice(brands)
            adj = random.choice(adjectives)
            noun = random.choice(nouns)
            
            name = f"{brand.name} {adj} {noun} {i}"
            desc = f"A very {adj.lower()} {noun.lower()} made by {brand.name}. Perfect for your daily needs."
            
            products_to_create.append(
                Product(
                    name=name,
                    description=desc,
                    category=cat,
                    brand=brand,
                    price=round(random.uniform(10.0, 1000.0), 2),
                    rating=round(random.uniform(1.0, 5.0), 1),
                    inventory_count=random.randint(0, 1000)
                )
            )
            
            # Bulk create in batches to avoid memory issues
            if len(products_to_create) >= 1000:
                Product.objects.bulk_create(products_to_create)
                self.stdout.write(f'Created {i + 1} products...')
                products_to_create = []
                
        if products_to_create:
            Product.objects.bulk_create(products_to_create)
            
        self.stdout.write(self.style.SUCCESS('Successfully generated 10,000 products!'))
