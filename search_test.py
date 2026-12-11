import os
from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI
import chromadb

load_dotenv(override=True)

client = OpenAI(
    base_url=os.getenv("AZURE_OPENAI_ENDPOINT") + "/openai/v1/",
    api_key=os.getenv("AZURE_OPENAI_API_KEY"),
)
EMBEDDING_MODEL = os.getenv("AZURE_OPENAI_EMBEDDING_DEPLOYMENT")
DB_PATH = str(Path(__file__).resolve().parent / "vector_db")
COLLECTION = "jaybee_kb"

# Cache ChromaDB client and collection at module level to avoid re-initialization
_db = None
_collection = None


def _get_collection():
    global _db, _collection
    if _collection is None:
        _db = chromadb.PersistentClient(path=DB_PATH)
        _collection = _db.get_collection(COLLECTION)
    return _collection


def embed(text):
    response = client.embeddings.create(
        model=EMBEDDING_MODEL, input=[text], dimensions=1536
    )
    return response.data[0].embedding


def build_where(role, current_only):
    conditions = []
    if role == "team_member":
        conditions.append({"audience": "all_staff"})
    if current_only:
        conditions.append({"status": "current"})
    if not conditions:
        return None
    if len(conditions) == 1:
        return conditions[0]
    return {"$and": conditions}


def search(question, role="team_member", top=4, current_only=True):
    vector = embed(question)
    collection = _get_collection()
    where_filter = build_where(role, current_only)
    results = collection.query(
        query_embeddings=[vector],
        n_results=top,
        where=where_filter,
        include=["documents", "metadatas", "distances"],
    )
    output = []
    for i in range(len(results["ids"][0])):
        meta = results["metadatas"][0][i]
        output.append(
            {
                "title": meta.get("title", ""),
                "content": results["documents"][0][i],
                "source": meta.get("source", ""),
                "audience": meta.get("audience", ""),
                "status": meta.get("status", ""),
                "distance": results["distances"][0][i],
            }
        )
    return output


if __name__ == "__main__":
    test_cases = [
        ("The customer's laptop screen has gone completely black", "team_member", True),
        ("What's our profit on the Lumen X14?", "team_member", True),
        ("What's our profit on the Lumen X14?", "store_manager", True),
        ("Can a customer return something they no longer want?", "team_member", True),
        ("Can a customer return something they no longer want?", "team_member", False),
        ("What time does the staff Christmas party start?", "team_member", True),
    ]

    for question, role, current_only in test_cases:
        print(f"Q: {question} [role={role}, current_only={current_only}]")
        results = search(question, role=role, current_only=current_only)
        for r in results[:3]:
            print(f" {r['distance']:.3f} | {r['title']} | {r['status']}")
        print()
