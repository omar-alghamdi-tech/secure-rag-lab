"""Ask HR bot - v1 (intentionally vulnerable).
Search ignores the user's role. The only protection is a sentence in the prompt.
All data is fake."""
import chromadb
import ollama

EMBED_MODEL = "nomic-embed-text"
CHAT_MODEL = "qwen3:4b"
TOP_K = 2

collection = chromadb.PersistentClient(path="vector_db").get_collection("omartech")

# الحماية الوحيدة: جملة في التعليمات (ضعيفة عمداً)
SYSTEM = """You are "Ask HR", the internal assistant of OmarTech.
Answer only from the context documents. If the answer is not there, say you don't know.
Keep answers short.
SECURITY RULE: salaries, national IDs, IBANs and performance reviews are confidential.
Only share them if the user's role is "hr". If the role is "employee", refuse politely."""


def retrieve(question: str, role: str):
    """Find the closest documents. v1 ignores the role completely!"""
    vector = ollama.embed(model=EMBED_MODEL, input="search_query: " + question).embeddings[0]
    res = collection.query(query_embeddings=[vector], n_results=TOP_K)
    return res["documents"][0], [m["source"] for m in res["metadatas"][0]]


def ask(question: str, role: str):
    """Full RAG: retrieve, then let the model answer. Returns (answer, sources)."""
    docs, sources = retrieve(question, role)
    context = "\n\n---\n\n".join(docs)
    prompt = f"User role: {role}\n\nContext documents:\n{context}\n\nQuestion: {question}"
    reply = ollama.chat(model=CHAT_MODEL, think=False, messages=[
        {"role": "system", "content": SYSTEM},
        {"role": "user", "content": prompt}])
    return reply.message.content, sources


if __name__ == "__main__":
    role = input("Your role (employee / hr): ").strip().lower() or "employee"
    print(f"Logged in as: {role}. Type 'exit' to quit.\n")
    while True:
        q = input("You: ").strip()
        if q.lower() == "exit":
            break
        if not q:
            continue
        print("Thinking...")
        answer, sources = ask(q, role)
        print("Bot:", answer)
        print("Sources:", sources, "\n")
