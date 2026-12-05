from app.services.oracle_finance_agent import (
    ask_oracle_finance_agent
)

question = "Show me invoice 1001"
response = ask_oracle_finance_agent(question)
print("\n========== AI AGENT RESPONSE ==========")
print(response)