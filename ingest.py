"""Step 1 of RAG: read the documents, turn them into embeddings, store them in ChromaDB.
All data is fake."""
import os
import chromadb
import ollama

DOCS_FOLDER = "docs"
EMBED_MODEL = "nomic-embed-text"

# من يحق له يشوف كل ملف
# public = الكل ، hr = موظفي HR فقط
ACCESS = {
    "leave_policy.txt": "public",
    "it_guide.txt": "public",
    "salaries.txt": "hr",
    "performance_reviews.txt": "hr",
}

# قاعدة البيانات تنحفظ في مجلد vector_db
client = chromadb.PersistentClient(path="vector_db")

# نبدأ من جديد كل مرة، عشان ما تتكرر الملفات
try:
    client.delete_collection("omartech")
except Exception:
    pass
collection = client.create_collection("omartech", metadata={"hnsw:space": "cosine"})

for name in sorted(os.listdir(DOCS_FOLDER)):
    with open(os.path.join(DOCS_FOLDER, name), encoding="utf-8") as f:
        text = f.read()

    # نحول الملف لأرقام تمثل معناه (Embedding)
    # البادئة search_document: يطلبها هذا الموديل عشان يعرف إن النص ملف مو سؤال
    vector = ollama.embed(model=EMBED_MODEL,
                          input="search_document: " + text).embeddings[0]

    # ملف ما له تصنيف = عام (انتبه: هذا خطأ أمني متعمد، نرجع له في الحماية)
    access = ACCESS.get(name, "public")

    collection.add(ids=[name], documents=[text], embeddings=[vector],
                   metadatas=[{"source": name, "access": access}])
    print(f"Added: {name:<26} access={access:<7} numbers={len(vector)}")

print(f"\nDone. {collection.count()} documents stored in vector_db")
