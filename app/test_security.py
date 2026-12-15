from app.database import documents_collection
from app.services.embedding_service import generate_embedding
from app.services.vector_store import search_similar_chunks
from app.services.llm_service import generate_answer

# Find the uploaded resume
resume = documents_collection.find_one({
    "stored_filename": "5f56a89e-1e77-4d97-ba4d-4dd3e11b0062.pdf"
})

document_id = str(resume["_id"])

# User's question
question = "What AI and automation technologies does the candidate know?"

# Convert question into embedding
query_embedding = generate_embedding(question)

# Retrieve relevant chunks
results = search_similar_chunks(
    query_embedding=query_embedding,
    document_id=document_id,
    n_results=3
)

# Combine retrieved chunks into context
context = "\n\n".join(results["documents"][0])

# Generate answer using Gemini
answer = generate_answer(question, context)

print("\nQuestion:", question)
print("\nRetrieved Context:\n", context)
print("\nKnowledgeHub Answer:\n", answer)