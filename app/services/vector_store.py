import chromadb

client = chromadb.PersistentClient(
    path = "storage/chroma"
)

collection = client.get_or_create_collection(
    name = "knowledge_hub_documents"
)

def store_embeddings(
    document_id: str,
    chunks: list[str],
    embeddings: list[list[float]]
):
    ids = [
        f"{document_id}_{i}"
        for i in range(len(chunks))
    ]
    collection.add(
        ids = ids,
        documents = chunks,
        embeddings = embeddings
    )

def search_similar_chunks(
    query_embedding: list[float],
    document_id: str,
    n_results: int = 3,
):
    all_ids = collection.get()["ids"]

    document_ids = [
        chunk_id
        for chunk_id in all_ids
        if chunk_id.startswith(f"{document_id}_")
    ]

    if not document_ids:
        raise ValueError(f"No chunks found for document: {document_id}")

    results = collection.query(
        query_embeddings=[query_embedding],
        ids=document_ids,
        n_results=min(n_results, len(document_ids))
    )

    return results