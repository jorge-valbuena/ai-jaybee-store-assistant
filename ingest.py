import os
from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI
import chromadb

load_dotenv(override=True)

DB_PATH = str(Path(__file__).resolve().parent / "vector_db")
COLLECTION = "jaybee_kb"

METADATA = {
    "acl_consumer_guarantees.md": {"source": "ACCC (summary)", "audience": "all_staff", "status": "current"},
    "acl_warranties.md": {"source": "ACCC (summary)", "audience": "all_staff", "status": "current"},
    "jaybee_returns_policy_2026.md": {"source": "JayBee HiFi", "audience": "all_staff", "status": "current"},
    "jaybee_returns_policy_2023.md": {"source": "JayBee HiFi", "audience": "all_staff", "status": "superseded"},
    "jaybee_faulty_goods_procedure.md": {"source": "JayBee HiFi", "audience": "all_staff", "status": "current"},
    "jaybee_price_match_policy.md": {"source": "JayBee HiFi", "audience": "all_staff", "status": "current"},
    "product_guide_lumen_x14.md": {"source": "JayBee HiFi", "audience": "all_staff", "status": "current"},
    "CONFIDENTIAL_manager_pricing_guide.md": {"source": "JayBee HiFi", "audience": "managers_only", "status": "current"},
}


def chunk_text(text, max_chars=800):
    paragraphs = text.split("\n\n")
    chunks = []
    current = ""
    for para in paragraphs:
        if not para.strip():
            continue
        candidate = current + ("\n\n" if current else "") + para
        if len(candidate) > max_chars and current:
            chunks.append(current)
            current = para
        else:
            current = candidate
    if current:
        chunks.append(current)
    return chunks


def main():
    endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")
    api_key = os.getenv("AZURE_OPENAI_API_KEY")
    embedding_deployment = os.getenv("AZURE_OPENAI_EMBEDDING_DEPLOYMENT")

    client = OpenAI(
        base_url=endpoint + "/openai/v1/",
        api_key=api_key,
    )

    data_dir = Path(__file__).resolve().parent / "data"
    all_ids = []
    all_documents = []
    all_metadatas = []

    files_loaded = 0
    for filename, meta in METADATA.items():
        filepath = data_dir / filename
        if not filepath.exists():
            continue
        text = filepath.read_text(encoding="utf-8")
        files_loaded += 1
        chunks = chunk_text(text)
        for i, chunk in enumerate(chunks):
            chunk_id = filename.replace(".", "_") + "-" + str(i)
            all_ids.append(chunk_id)
            all_documents.append(chunk)
            all_metadatas.append({
                "title": filename,
                "source": meta["source"],
                "audience": meta["audience"],
                "status": meta["status"],
            })

    print(f"Loaded {files_loaded} documents")
    print(f"Created {len(all_ids)} chunks")
    for cid, doc, meta in zip(all_ids, all_documents, all_metadatas):
        preview = doc[:60].replace("\n", " ")
        print(f"  {cid} | {meta['audience']} | {meta['status']} | {preview}")

    response = client.embeddings.create(
        model=embedding_deployment,
        input=all_documents,
        dimensions=1536,
    )
    embeddings = [item.embedding for item in response.data]

    db = chromadb.PersistentClient(path=DB_PATH)
    try:
        db.delete_collection(COLLECTION)
    except Exception:
        pass
    collection = db.get_or_create_collection(
        name=COLLECTION,
        embedding_function=None,
        configuration={"hnsw": {"space": "cosine"}},
    )
    collection.add(
        ids=all_ids,
        documents=all_documents,
        embeddings=embeddings,
        metadatas=all_metadatas,
    )
    count = collection.count()
    print(f"Stored {count} chunks in ChromaDB collection {COLLECTION} (folder: {DB_PATH})")


if __name__ == "__main__":
    main()
