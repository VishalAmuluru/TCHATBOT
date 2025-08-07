
"""
BERT and Transformer Tools for Product/HTS Classification and Embeddings
"""

from sentence_transformers import SentenceTransformer

# Load embedding model at module import (change model as needed)
model = SentenceTransformer('all-MiniLM-L6-v2')

def encode_text(text):
    """
    Convert text to embedding vector using BERT.
    """
    return model.encode(text)

def classify_product(text):
    """
    Use embedding/classification logic to predict relevant HTS code/category.(i dont have time will do for future scope )
    """
    return "HTS_CODE_PREDICTION"
