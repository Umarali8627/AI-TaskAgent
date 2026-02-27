import streamlit as st
from taskagent import agent_executor

st.set_page_config(
    page_title="AI Task Agent", 
    page_icon="🤖", 
    layout='centered'
)

st.title("🤖 AI Task Agent")
st.caption("An AI agent that manages tasks using a SQL database and a language model.")

# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = []
    # Add welcome message
    st.session_state.messages.append({
        "role": "assistant",
        "content": "👋 Hello! I'm your AI Task Agent. I can help you:\n\n"
                   "- ✅ Create new tasks\n"
                   "- 📋 List all tasks\n"
                   "- ✏️ Update task status\n"
                   "- 🗑️ Delete tasks\n\n"
                   "Try: *'Create a task to finish the project report'*"
    })

if "thread_id" not in st.session_state:
    import uuid
    st.session_state.thread_id = str(uuid.uuid4())

# Display chat history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Chat input
user_query = st.chat_input("💬 Enter your task or command here...")

if user_query:
    # Display user message
    with st.chat_message("user"):
        st.markdown(user_query)
    st.session_state.messages.append({"role": "user", "content": user_query})
    
    # Get agent response
    with st.chat_message("assistant"):
        with st.spinner("🤔 Thinking..."):
            try:
                response = agent_executor(user_query)
                st.markdown(response)
                st.session_state.messages.append({"role": "assistant", "content": response})
            except Exception as e:
                error_msg = f"❌ **Error:** {str(e)}\n\nPlease try rephrasing your request or check the database connection."
                st.error(error_msg)
                st.session_state.messages.append({"role": "assistant", "content": error_msg})

# Sidebar with controls
with st.sidebar:
    st.header("🎛️ Controls")
    
    if st.button("🗑️ Clear Chat History"):
        st.session_state.messages = []
        st.rerun()
    
    if st.button("🔄 New Session"):
        st.session_state.messages = []
        st.session_state.thread_id = str(uuid.uuid4())
        st.rerun()
    
    st.divider()
    
    st.subheader("📝 Example Commands")
    st.code("Create a task to buy groceries", language=None)
    st.code("List all my tasks", language=None)
    st.code("Update task 1 to completed", language=None)
    st.code("Delete task with id 2", language=None)
    st.code("Show all pending tasks", language=None)
    
    st.divider()
    
    st.caption(f"Session ID: `{st.session_state.thread_id[:8]}...`")