
import os
import logging
import pandas as pd
from sentence_transformers import SentenceTransformer
from sentence_transformers.util import semantic_search as s_search

logger = logging.getLogger(__name__)

# Load the embedding model once
try:
    model = SentenceTransformer("all-MiniLM-L6-v2")
    logger.info("Embedding model loaded")
except Exception as e:
    logger.error(f"Failed to load embedding model: {e}")
    model = None

# Cache for embeddings to avoid needless recomputation
_cache = {"data_hash": None, "embeddings": None}

def load_trade_data():
    """Load product data CSV from data directory."""
    path = os.path.join(os.path.dirname(__file__), '..', 'data', 'sample_hts.csv')
    if not os.path.exists(path):
        logger.warning(f"CSV not found at {path}")
        return pd.DataFrame()
    try:
        data = pd.read_csv(path)
        logger.info(f"Loaded {len(data)} products")
        return data
    except Exception as e:
        logger.error(f"Error loading CSV: {e}")
        return pd.DataFrame()

def search_products_by_keywords(df, text):
    """Keyword search supporting plurals and partial matches."""
    if df.empty or not text:
        return pd.DataFrame()
    text = text.lower().strip()
    variations = [text, text.rstrip('s'), text + 's']
    for term in variations:
        matches = df[
            df['HTS_Code'].astype(str).str.lower().str.contains(term, na=False) |
            df['Description'].astype(str).str.lower().str.contains(term, na=False) |
            df['Product_Material'].astype(str).str.lower().str.contains(term, na=False)
        ]
        if not matches.empty:
            logger.info(f"Found {len(matches)} keyword matches for '{term}'")
            return matches
    return pd.DataFrame()

def create_embeddings(df):
    """Generate embeddings for products; cache results to save time."""
    if model is None or df.empty:
        logger.warning("No model or empty dataset")
        return None
    curr_hash = hash(df.values.tobytes())
    if _cache["data_hash"] == curr_hash:
        logger.info("Using cached embeddings")
        return _cache["embeddings"]

    texts = df.apply(lambda r: " ".join([str(r[c]) for c in ['HTS_Code', 'Description', 'Product_Material'] if pd.notna(r[c])]), axis=1).tolist()
    
    try:
        emb = model.encode(texts, convert_to_tensor=True)
        _cache.update({"data_hash": curr_hash, "embeddings": emb})
        logger.info(f"Created embeddings for {len(texts)} products")
        return emb
    except Exception as e:
        logger.error(f"Embedding creation failed: {e}")
        return None

def find_similar_products(df, query_text, threshold=0.3, top_k=3):
    """Semantic search for similar products above similarity threshold."""
    if df.empty or not query_text or model is None:
        return None, 0.0

    try:
        emb = create_embeddings(df)
        if emb is None:
            return None, 0.0
        
        query_emb = model.encode([query_text], convert_to_tensor=True)
        results = s_search(query_emb, emb, top_k=top_k)

        if results and results[0]:
            top = results[0][0]
            if top["score"] >= threshold:
                logger.info(f"Semantic match found with score {top['score']:.3f}")
                return df.iloc[top["corpus_id"]], top["score"]
        logger.info(f"No semantic match above threshold {threshold}")
        return None, 0.0
    except Exception as e:
        logger.error(f"Semantic search error: {e}")
        return None, 0.0

# Aliases for backward compatibility
load_hts_data = load_trade_data
find_records = search_products_by_keywords
semantic_search = find_similar_products
