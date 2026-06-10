import time
from django.core.management.base import BaseCommand
from catalog.models import Product
from search.embeddings import EmbeddingService
from search.vector_store import VectorStore

class Command(BaseCommand):
    help = 'Indexes products into ChromaDB for semantic search'

    def handle(self, *args, **kwargs):
        self.stdout.write('Initializing Embedding Service & Vector Store...')
        embedding_service = EmbeddingService()
        vector_store = VectorStore()
        
        products = Product.objects.all()
        total = products.count()
        self.stdout.write(f'Found {total} products to index.')
        
        batch_size = 500
        
        for i in range(0, total, batch_size):
            batch = products[i:i+batch_size]
            
            texts = []
            ids = []
            metadatas = []
            
            for p in batch:
                # Step 1: Receive Product Data & Prepare Text representation
                # We concatenate name, description, brand, and category for a rich semantic representation
                category_name = p.category.name if p.category else ""
                brand_name = p.brand.name if p.brand else ""
                
                text_repr = f"{p.name}. {p.description}. Brand: {brand_name}. Category: {category_name}."
                texts.append(text_repr)
                ids.append(str(p.id))
                
                # Metadata is essential for filtering (e.g., price < 50, or specific category)
                metadatas.append({
                    "product_id": p.id,
                    "name": p.name,
                    "price": float(p.price),
                    "category": category_name,
                    "brand": brand_name,
                    "rating": p.rating,
                    "inventory": p.inventory_count
                })
            
            self.stdout.write(f'Processing batch {i//batch_size + 1}...')
            
            # Step 2 & 3 happens inside generate_embeddings
            start_time = time.time()
            embeddings = embedding_service.generate_embeddings(texts)
            
            # Step 4 & 5 happens inside add_products
            vector_store.add_products(ids, embeddings, metadatas)
            
            elapsed = time.time() - start_time
            self.stdout.write(self.style.SUCCESS(f'Indexed {len(batch)} products in {elapsed:.2f} seconds.'))

        self.stdout.write(self.style.SUCCESS('Successfully completed indexing pipeline!'))
