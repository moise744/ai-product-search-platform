import re
from typing import List
from sentence_transformers import SentenceTransformer

class EmbeddingService:
    def __init__(self, model_name='all-MiniLM-L6-v2'):
        # We use a robust, fast local model for embeddings
        # This acts as an alternative to OpenAI when API keys aren't present
        self.model = SentenceTransformer(model_name)
    
    def clean_text(self, text: str) -> str:
        """
        Step 2 of the Pipeline: Clean text before embedding.
        Removes special characters, extra spaces, and normalizes text.
        """
        if not text:
            return ""
        # Remove HTML tags if any
        text = re.sub(r'<[^>]+>', '', text)
        # Remove special characters but keep basic punctuation
        text = re.sub(r'[^a-zA-Z0-9\s.,;-]', '', text)
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text).strip()
        return text.lower()

    def generate_embeddings(self, texts: List[str]) -> List[List[float]]:
        """
        Step 3 of the Pipeline: Generate embeddings.
        Returns a list of vectors.
        """
        cleaned_texts = [self.clean_text(t) for t in texts]
        embeddings = self.model.encode(cleaned_texts, convert_to_numpy=True)
        return embeddings.tolist()
    
    def generate_embedding(self, text: str) -> List[float]:
        return self.generate_embeddings([text])[0]
