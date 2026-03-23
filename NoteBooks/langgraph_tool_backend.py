from langgraph.graph import StateGraph, START, END
from typing import TypedDict, Annotated
from langchain_core.messages import BaseMessage, HumanMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_groq import ChatGroq
from langchain_deepseek import ChatDeepSeek
from langchain_mistralai import ChatMistralAI
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode, tools_condition
from langchain_community.tools import DuckDuckGoSearchRun
from langchain_core.messages import SystemMessage
from langchain_core.tools import tool
from dotenv import load_dotenv
import sqlite3
import requests

load_dotenv()

# -------------------
# 1. LLM
# -------------------
# llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash")
# llm = ChatGroq(model="llama-3.3-70b-versatile")
llm = ChatMistralAI(model="mistral-large-latest")

# -------------------
# 2. Tools
# -------------------
# Tools
search_tool = DuckDuckGoSearchRun(region="us-en")

@tool
def calculator(first_num: float, second_num: float, operation: str) -> dict:
    """
    Perform arithmetic.

    Args:
        first_num (float): first number
        second_num (float): second number
        operation (str): must be EXACTLY one of ["add", "sub", "mul", "div"]

    Example:
        {"first_num": 10, "second_num": 5, "operation": "add"}
    """
    try:
        if operation == "add":
            result = first_num + second_num
        elif operation == "sub":
            result = first_num - second_num
        elif operation == "mul":
            result = first_num * second_num
        elif operation == "div":
            if second_num == 0:
                return {"error": "Division by zero is not allowed"}
            result = first_num / second_num
        else:
            return {"error": f"Unsupported operation '{operation}'"}
        
        return {"first_num": first_num, "second_num": second_num, "operation": operation, "result": result}
    except Exception as e:
        return {"error": str(e)}




@tool
def get_stock_price(symbol: str) -> dict:
    """
    Fetch latest stock price for a given symbol (e.g. 'AAPL', 'TSLA') 
    using Alpha Vantage with API key in the URL.
    """
    url = f"https://www.alphavantage.co/query?function=GLOBAL_QUOTE&symbol={symbol}&apikey=PPL57P1H1E8OFJ2U"
    r = requests.get(url)
    return r.json()



tools = [search_tool, get_stock_price, calculator]
llm_with_tools = llm.bind_tools(tools)

# -------------------
# 3. State
# -------------------
class ChatState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]

# -------------------
# 4. Nodes
# -------------------
def chat_node(state: ChatState):
    """LLM node that may answer or request a tool call."""
    messages = state["messages"]

    system = SystemMessage(
        content="""
You are a tool-using assistant.

STRICT RULES:
- If using a tool, you MUST follow exact argument names
- Do NOT invent arguments
- Do NOT change parameter names
- Only use provided schema
"""
    )

    response = llm_with_tools.invoke(messages)
    return {"messages": [response]}

tool_node = ToolNode(tools)

def should_continue(state: ChatState):
    last_message = state["messages"][-1]

    # Gemini stores tool calls differently
    if hasattr(last_message, "tool_calls") and last_message.tool_calls:
        return "tool_node"

    return "__end__"

conn = sqlite3.connect(database='chatbot.db', check_same_thread=False)
checkpointer = SqliteSaver(conn=conn)



graph = StateGraph(ChatState)
graph.add_node('chat_node', chat_node)
graph.add_node('tool_node', tool_node)


graph.add_edge(START, 'chat_node')


graph.add_conditional_edges(
    'chat_node',
    should_continue,
    {
        "tool_node": "tool_node", 
        "__end__": END            
    }
)


graph.add_edge('tool_node', 'chat_node')

chatbot = graph.compile(checkpointer=checkpointer)


def retrive_all_threads():
    all_threads = set()

    for checkpoint in checkpointer.list(None):
        all_threads.add(checkpoint.config['configurable']['thread_id'])
    return list(all_threads)