import uuid
import chromadb
from chromadb.utils import embedding_functions
from app.data_utils import load_hts_data


# Initialize ChromaDB client (currently in-memory)
client = chromadb.Client()


def build_vector_store():
    """
    Prepare the vector database for semantic search.
    This function loads your product data and adds it to ChromaDB as vectors.
    Call this once after loading or updating your dataset.
    """
    # Load product dataset (HTS codes, description, material, etc.)
    df = load_hts_data()

    # Create or get a ChromaDB collection using a sentence transformer embedding function
    embedding_func = embedding_functions.SentenceTransformerEmbeddingFunction(model_name='all-MiniLM-L6-v2')
    collection = client.get_or_create_collection(name='hts_products', embedding_function=embedding_func)

    ids = []
    documents = []
    metadatas = []

    for _, row in df.iterrows():
        # Combine key text fields into one description string for embedding
        product_text = f"{row['HTS_Code']} {row['Description']} {row['Product_Material']}"
        documents.append(product_text)

        # Generate a unique ID for each product entry
        ids.append(str(uuid.uuid4()))

        # Keep all original row information as metadata for retrieval
        metadatas.append(row.to_dict())

    # Add all product documents and metadata to the collection
    # Embeddings are computed automatically by the embedding function
    collection.add(ids=ids, documents=documents, metadatas=metadatas)


def semantic_search(query: str, top_k: int = 3):
    """
    Search for products similar in meaning to the given query string.

    Args:
        query (str): The user search query.
        top_k (int): Number of top similar products to return; default is 3.

    Returns:
        List of tuples: Each tuple contains (similarity_score, product_metadata).
    """
    # Use the same embedding model for consistency
    embedding_func = embedding_functions.SentenceTransformerEmbeddingFunction(model_name='all-MiniLM-L6-v2')
    collection = client.get_or_create_collection(name='hts_products', embedding_function=embedding_func)

    # Perform a similarity search on the vector database
    results = collection.query(query_texts=[query], n_results=top_k)

    # Extract similarity scores and metadata for each matched product
    scores = results.get('distances', [[]])[0]
    metadatas = results.get('metadatas', [[]])[0]

    # Return the results as a list of (score, metadata) pairs
    return list(zip(scores, metadatas))
