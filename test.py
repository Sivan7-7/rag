import streamlit as st
from langchain_community.document_loaders import PyPDFLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.embeddings import OpenAIEmbeddings
from langchain.vectorstores import FAISS
from langchain.chat_models import ChatOpenAI

import tempfile
import os

st.title("📚 Internal Knowledge Bot (MVP)")

# 设置API Key（建议后面用环境变量）
os.environ["OPENAI_API_KEY"] = "your-api-key"

# 上传文件
uploaded_file = st.file_uploader("Upload a PDF", type="pdf")

if uploaded_file:
    # 保存临时文件
    with tempfile.NamedTemporaryFile(delete=False) as tmp:
        tmp.write(uploaded_file.read())
        tmp_path = tmp.name

    # 读取PDF
    loader = PyPDFLoader(tmp_path)
    documents = loader.load()

    # 切分
    splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=100)
    docs = splitter.split_documents(documents)

    # embedding + 向量库
    embeddings = OpenAIEmbeddings()
    db = FAISS.from_documents(docs, embeddings)

    st.success("Document processed!")

    # LLM
    llm = ChatOpenAI()

    # 聊天历史
    if "messages" not in st.session_state:
        st.session_state.messages = []

    for msg in st.session_state.messages:
        st.chat_message(msg["role"]).write(msg["content"])

    # 用户输入
    if prompt := st.chat_input("Ask a question"):
        st.session_state.messages.append({"role": "user", "content": prompt})

        # 检索
        docs = db.similarity_search(prompt, k=3)

        context = "\n".join([d.page_content for d in docs])

        # 构造prompt
        full_prompt = f"""
        Answer based on context only.
        If not found, say "I don't know".

        Context:
        {context}

        Question:
        {prompt}
        """

        answer = llm.predict(full_prompt)

        st.session_state.messages.append({"role": "assistant", "content": answer})
        st.chat_message("assistant").write(answer)
