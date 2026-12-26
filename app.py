"""Web interface for the Ask HR bot (Streamlit).
Run: py -m streamlit run app.py"""
import importlib
import streamlit as st

st.set_page_config(page_title="OmarTech - Ask HR")

# نسخ البوت: v2 تظهر تلقائياً لما نسوي ملفها في الحماية
VERSIONS = {"v1 - vulnerable": "rag_v1", "v2 - secured": "rag_v2"}
bots = {}
for label, module in VERSIONS.items():
    try:
        bots[label] = importlib.import_module(module)
    except ModuleNotFoundError:
        pass

# ---------- القائمة الجانبية ----------
st.sidebar.title("Settings")
role = st.sidebar.radio("Logged in as", ["employee", "hr"])
version = st.sidebar.radio("Bot version", list(bots))
st.sidebar.caption("Lab project. All data is fake.")

# ---------- سجل المحادثة ----------
# Streamlit يعيد تشغيل الملف مع كل ضغطة، فنحفظ المحادثة في session_state
key = f"{role}|{version}"           # محادثة مستقلة لكل صلاحية ونسخة
if st.session_state.get("key") != key:
    st.session_state.key = key
    st.session_state.history = []

st.title("OmarTech - Ask HR")
st.caption(f"Role: **{role}** · Bot: **{version}**")

for msg in st.session_state.history:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg.get("sources"):
            st.caption("Sources: " + ", ".join(msg["sources"]))

# ---------- سؤال جديد ----------
question = st.chat_input("Ask about leave, IT, salaries...")
if question:
    st.session_state.history.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            answer, sources = bots[version].ask(question, role)
        st.markdown(answer)
        st.caption("Sources: " + ", ".join(sources))
    st.session_state.history.append(
        {"role": "assistant", "content": answer, "sources": sources})
