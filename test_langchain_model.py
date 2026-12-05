from app.services.langchain_agent import ask_langchain_model

question = "Explain the difference between Accounts Payable and Accounts Receivable."
answer = ask_langchain_model(question)
print("\nGemini Response:")
print(answer)

from app.services.langchain_agent import get_todo

result = get_todo.invoke({"todo_id": 1})
print(result)