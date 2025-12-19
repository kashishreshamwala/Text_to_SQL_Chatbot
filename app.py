import streamlit as st
from db_chain import ask_db

# Page config
st.set_page_config(
    page_title="Chat with MySQL",
    page_icon="🧠",
    layout="wide"
)

st.title("🧠 Chat with your MySQL Database")

# Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display previous messages
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])

# User input
user_input = st.chat_input("Ask a question about your database...")

if user_input:
    # Show user message
    st.session_state.messages.append({
        "role": "user",
        "content": user_input
    })

    with st.chat_message("user"):
        st.write(user_input)

    # Assistant response
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                sql, result = ask_db(user_input)

                st.markdown("### 🧠 Generated SQL")
                st.code(sql, language="sql")

                st.markdown("### 📊 Query Result")
                st.write(result)

                # Save assistant message
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": f"SQL:\n{sql}\n\nResult:\n{result}"
                })

            except Exception as e:
                error_message = f"❌ Error: {str(e)}"
                st.error(error_message)

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": error_message
                })
