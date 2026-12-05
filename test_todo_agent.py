from app.services.langchain_agent import ask_todo_agent

question = "Get the details of todo ID 1."

result = ask_todo_agent(question)

print("\nAgent Result:")
print(result)