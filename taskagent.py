from dotenv import load_dotenv
load_dotenv()

from langgraph.checkpoint.memory import MemorySaver
from langchain_community.utilities import SQLDatabase
from langchain_community.agent_toolkits import SQLDatabaseToolkit
from langgraph.prebuilt import create_react_agent
from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage

# Database setup
db = SQLDatabase.from_uri("sqlite:///Tasks.db")
db.run(
   """CREATE TABLE IF NOT EXISTS 
   tasks (id INTEGER PRIMARY KEY,
   title TEXT, 
   description TEXT, 
   status TEXT check(status IN ('pending', 'in_progress','completed')) DEFAULT 'pending',
   created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)""")

# LLM
model = ChatGroq(
    model="llama-3.3-70b-versatile",
    temperature=0
)

# Tools
toolkit = SQLDatabaseToolkit(db=db, llm=model)
tools = toolkit.get_tools()

# Memory
memory = MemorySaver()

# System prompt as SystemMessage
system_message = SystemMessage(content="""You are a task management assistant that interacts with a SQL database to manage tasks.

Task Rules:
1. Limit select queries to 10 results max with ORDER BY created_at DESC
2. After CREATE/UPDATE/DELETE, confirm with a SELECT query to show the result
3. When listing tasks, format them in a clean, readable way using markdown tables

Table schema: (id, title, description, status, created_at)

Examples:
- "Create a task to buy milk" → INSERT then SELECT to confirm
- "List all tasks" → SELECT * FROM tasks ORDER BY created_at DESC LIMIT 10
- "Update task 1 to completed" → UPDATE then SELECT to show updated task
- "Delete task 2" → DELETE then SELECT to confirm deletion
- "Show pending tasks" → SELECT WHERE status='pending'

Always use the SQL tools provided. Be concise and helpful.
""")

# Create agent - NO state_modifier parameter
agent = create_react_agent(
    model,
    tools,
    checkpointer=memory
)

def agent_executor(query, thread_id="default"):
    """
    Execute agent with query and thread_id for session persistence
    """
    try:
        # Include system message in the messages array
        response = agent.invoke(
            {"messages": [system_message, {"role": "user", "content": query}]},
            {"configurable": {"thread_id": thread_id}}
        )
        result = response['messages'][-1].content
        return result
    except Exception as e:
        return f"⚠️ An error occurred: {str(e)}\n\nPlease try:\n- Rephrasing your request\n- Being more specific\n- Checking if the task ID exists"