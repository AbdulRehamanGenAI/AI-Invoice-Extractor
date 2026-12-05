import os
import requests

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain.tools import tool

load_dotenv()

# Initialize Gemini
model = init_chat_model(
    "google_genai:gemini-3.8-flash",
    temperature=0.2
)


# Define Todo Tool
@tool
def get_todo(todo_id: int) -> dict:
    """
    Retrieve todo details using a todo ID.
    """

    response = requests.get(
        f"https://jsonplaceholder.typicode.com/todos/{todo_id}",
        timeout=10
    )

    response.raise_for_status()

    return response.json()


# Test model
def ask_langchain_model(question: str):
    response = model.invoke(question)
    return response.content


def ask_todo_agent(question: str):
    model_with_tools = model.bind_tools([get_todo])
    response = model_with_tools.invoke(question)
    if response.tool_calls:
        for tool_call in response.tool_calls:
            if tool_call["name"] == "get_todo":
                result = get_todo.invoke(
                    tool_call["args"]
                )
                return result
    return response.content