from typing import TypedDict

from langgraph.graph import StateGraph, START, END
from langgraph.types import RetryPolicy


class InvoiceState(TypedDict):
    invoice_id: int
    attempts: int
    result: str


# Simulation counter
retry_counter = 0


def fetch_invoice(state: InvoiceState):

    global retry_counter

    retry_counter += 1

    print(f"Attempt number: {retry_counter}")

    # Simulate temporary Oracle failure
    if retry_counter < 3:
        raise ConnectionError(
            "Oracle database temporarily unavailable"
        )

    print("Oracle connection successful")

    return {
        "attempts": retry_counter,
        "result": f"Invoice {state['invoice_id']} retrieved successfully"
    }


builder = StateGraph(InvoiceState)

builder.add_node(
    "fetch_invoice",
    fetch_invoice,
    retry_policy=RetryPolicy(
        max_attempts=3,
        retry_on=ConnectionError
    )
)

builder.add_edge(START, "fetch_invoice")
builder.add_edge("fetch_invoice", END)

graph = builder.compile()


result = graph.invoke({
    "invoice_id": 1002,
    "attempts": 0,
    "result": ""
})

print("\nFinal Result:")
print(result)