
from app.services.workflow_agent import run_agent

from app.services.workflow_agent import run_agent


question = (
    "Get todo ID 1 and tell me who owns this task. "
    "Also tell me whether the task is completed."
)

result = run_agent(question)

print("\nFinal Agent Answer:")
print(result)

