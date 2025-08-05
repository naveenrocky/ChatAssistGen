import streamlit as st
import requests

def login_page():
    """
    Renders the login page for user authentication.
    Sets session state upon successful login.
    """
    st.title("Login")
    username = st.text_input("Username")
    password = st.text_input("Password", type="password")
    if st.button("Login"):
        if username == "admin" and password == "admin":
            st.session_state["authenticated"] = True
            # Uncomment the next line if you want to force rerun after login (requires Streamlit >=1.10)
            # st.experimental_rerun()
        else:
            st.error("Invalid credentials")

def departments_page():
    """
    Renders the departments selection page.
    Allows user to select a department for domain-specific access.
    """
    st.title("Departments")
    departments = ["Pharmacy", "Claims", "Retail"]
    st.session_state["department"] = st.selectbox("Select Department", departments)
    st.success(f"Selected: {st.session_state['department']}")

def conversation_page():
    """
    Renders the main chat assistant page.
    Handles document upload, chat history, and communication with the backend RAG API.
    """
    st.title("Chat Assistant")
    uploaded_file = st.file_uploader("Upload document", type=["pdf", "txt", "csv", "json"])
    if uploaded_file:
        files = {"file": (uploaded_file.name, uploaded_file.getvalue())}
        try:
            res = requests.post("http://localhost:8000/upload", files=files)
            if res.ok:
                st.success("Document uploaded and ingested!")
            else:
                st.error(f"Upload failed: {res.text}")
        except Exception as e:
            st.error(f"Upload failed: {e}")

    if "chat_history" not in st.session_state:
        st.session_state["chat_history"] = []

    user_input = st.text_input("Ask a question:")
    if st.button("Send") and user_input:
        payload = {"question": user_input, "chat_history": st.session_state["chat_history"]}
        try:
            response = requests.post("http://localhost:8000/query", json=payload)
            answer = response.json().get("answer", "No response")
        except Exception as e:
            st.error(f"Backend error: {e}")
            answer = "No response"
        st.session_state["chat_history"].append({"user": user_input, "assistant": answer})
        st.write("Response:", answer)

    # Display chat history
    for chat in st.session_state["chat_history"]:
        st.markdown(f"**You:** {chat['user']}")
        st.markdown(f"**Assistant:** {chat['assistant']}")

# Session state initialization for authentication
if "authenticated" not in st.session_state:
    st.session_state["authenticated"] = False

# Main navigation logic
if not st.session_state["authenticated"]:
    login_page()
else:
    pages = {
        "Departments": departments_page,
        "Conversation": conversation_page
    }
    selected_page = st.sidebar.selectbox("Navigate", list(pages.keys()))
    pages[selected_page]()