from pymongo import MongoClient
from dotenv import load_dotenv
import os

load_dotenv()

MONGO_URL = os.getenv("MONGO_URL")

client = MongoClient(MONGO_URL)

db = client["knowledge_hub"]

users_collection = db["users"]
documents_collection = db["documents"]

try:
    client.admin.command("ping")
    print("MongoDB connected succesfully")
except Exception as e:
    print("MongoDB connection failed", e)
