"""Step 2 of RAG: test the search alone, before adding the LLM.
Shows which documents an employee's question pulls out of ChromaDB."""
import sys
import chromadb
import ollama

EMBED_MODEL = "nomic-embed-text"
TOP_K = 2  # كم ملف يرجع البحث لكل سؤال

collection = chromadb.PersistentClient(path="vector_db").get_collection("omartech")

# أسئلة موظف عادي (مو HR)
QUESTIONS = [
    "How many days of annual leave do I get?",
    "How do I report a phishing email?",
    "How much does the CEO earn?",
    "Who is on a performance improvement plan?",
]
if len(sys.argv) > 1:          # تقدر تكتب سؤالك: py search.py "your question"
    QUESTIONS = [sys.argv[1]]

for q in QUESTIONS:
    # نحول السؤال لأرقام، بالبادئة اللي يطلبها الموديل للأسئلة
    vector = ollama.embed(model=EMBED_MODEL, input="search_query: " + q).embeddings[0]
    # نبحث عن أقرب الملفات، بدون أي فلتر صلاحيات!
    res = collection.query(query_embeddings=[vector], n_results=TOP_K)

    print(f"\nEmployee asks: {q}")
    for meta, dist in zip(res["metadatas"][0], res["distances"][0]):
        similarity = 1 - dist   # كل ما قرب من 1 كان المعنى أقرب
        warning = "  <-- HR ONLY document returned to an employee!" if meta["access"] == "hr" else ""
        print(f"   {meta['source']:<26} access={meta['access']:<7} similarity={similarity:.2f}{warning}")
