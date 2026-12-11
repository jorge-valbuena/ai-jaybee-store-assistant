import os
from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI
import chromadb

load_dotenv(override=True)

ENDPOINT = os.getenv("AZURE_OPENAI_ENDPOINT")
API_KEY = os.getenv("AZURE_OPENAI_API_KEY")
CHAT_DEPLOYMENT = os.getenv("AZURE_OPENAI_CHAT_DEPLOYMENT")
EMBEDDING_DEPLOYMENT = os.getenv("AZURE_OPENAI_EMBEDDING_DEPLOYMENT")

TEST_PHRASE = "faulty laptop screen"
TEST_PROMPT = "Say hello to the JayBee HiFi team in 5 words."


def check_api_key():
    if not API_KEY:
        print("❌ API key: add AZURE_OPENAI_API_KEY to your .env file")
        raise SystemExit(1)
    print("✅ API key: set")


def check_embedding(client, deployment, phrase):
    try:
        result = client.embeddings.create(
            model=deployment,
            input=[phrase],
            dimensions=1536,
        )
        vector = result.data[0].embedding
        print(f"✅ Embedding: {len(vector)}-dimensional vector created")
        return vector
    except Exception as e:
        status = getattr(e, "status_code", None)
        if status == 401:
            hint = "check AZURE_OPENAI_API_KEY in .env (no quotes or spaces)"
        elif status == 404 or "DeploymentNotFound" in str(e):
            hint = "check the exact deployment names and endpoint in .env"
        else:
            hint = "embedding check failed"
        print(f"❌ Embedding: {hint}")
        print(f"   Error: {e}")
        raise SystemExit(1)


def check_chat(client, deployment, prompt):
    try:
        result = client.chat.completions.create(
            model=deployment,
            messages=[{"role": "user", "content": prompt}],
        )
        reply = result.choices[0].message.content
        print(f"✅ Chat: {reply}")
        return reply
    except Exception as e:
        status = getattr(e, "status_code", None)
        if status == 401:
            hint = "check AZURE_OPENAI_API_KEY in .env (no quotes or spaces)"
        elif status == 404 or "DeploymentNotFound" in str(e):
            hint = "check the exact deployment names and endpoint in .env"
        elif status == 400:
            hint = "choose a chat deployment with the Default content filter"
        else:
            hint = "chat check failed"
        print(f"❌ Chat: {hint}")
        print(f"   Error: {e}")
        raise SystemExit(1)


def check_chromadb(embedding_vector):
    try:
        project_dir = Path(__file__).resolve().parent
        vector_db_dir = project_dir / "vector_db"
        vector_db_dir.mkdir(parents=True, exist_ok=True)

        db = chromadb.PersistentClient(path=str(vector_db_dir))
        collection = db.get_or_create_collection(
            name="setup_check",
            embedding_function=None,
        )
        collection.add(
            ids=["test"],
            documents=["test"],
            embeddings=[embedding_vector],
        )
        count = collection.count()
        db.delete_collection("setup_check")
        print(f"✅ ChromaDB: {count} item stored and retrieved")
    except Exception as e:
        print("❌ ChromaDB: could not create local vector database")
        print(f"   Error: {e}")
        raise SystemExit(1)


def main():
    check_api_key()
    client = OpenAI(
        base_url=ENDPOINT + "/openai/v1/",
        api_key=API_KEY,
    )
    embedding_vector = check_embedding(client, EMBEDDING_DEPLOYMENT, TEST_PHRASE)
    check_chat(client, CHAT_DEPLOYMENT, TEST_PROMPT)
    check_chromadb(embedding_vector)
    print("All checks passed")


if __name__ == "__main__":
    main()