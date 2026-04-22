import streamlit as st
import pandas as pd



# 页面配置
st.set_page_config(
    page_title="AI Business Assistant",
    page_icon="📊",
    layout="wide"
)

# ====== Sidebar ======
with st.sidebar:
    st.header("📂 Data Upload")

    uploaded_file = st.file_uploader("Upload CSV or TXT", type=["csv", "txt"])

    if uploaded_file:
        if uploaded_file.name.endswith(".csv"):
            df = pd.read_csv(uploaded_file)
            text = df.to_string()
        else:
            text = uploaded_file.read().decode("utf-8")

        if st.button("🚀 Process Data"):
            st.success("✅ Data ready!")

    st.markdown("---")
    st.markdown("### ⚙️ Settings")
    st.caption("MVP version")

# ====== Main Page ======
st.title("📊 AI Business Assistant")
st.caption("Ask questions about your data")

# 初始化聊天记录
if "messages" not in st.session_state:
    st.session_state.messages = []

# 显示聊天记录
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# 用户输入
if prompt := st.chat_input("Ask something about your data..."):
    # 用户消息
    st.session_state.messages.append({"role": "user", "content": prompt})

    with st.chat_message("user"):
        st.markdown(prompt)

    # AI 回复
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            response = ask_rag(prompt)
            st.markdown(response)

    st.session_state.messages.append({"role": "assistant", "content": response})