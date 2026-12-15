from google import genai
from dotenv import load_dotenv
import os

load_dotenv()

client = genai.Client(
    api_key = os.getenv("GEMINI_API_KEY")
)

def generate_answer(question: str, context: str) -> str:
    prompt = f"""
    Answer the question using only the context provided below.

    If the answer is not available in the context,
    clearly say that the information is not available.

    Context:
    {context}
    
    Question:
    {question}
    
    Answer:
    """

    response = client.models.generate_content(
        model="gemini-3.1-flash-lite",
        contents=[prompt]
    )

    return response.text