from app.services.oracle_langchain_tools import (
    get_invoice,
    get_unpaid_invoices
)


# Test 1: Get invoice by ID

print("\n========== INVOICE DETAILS ==========")

invoice = get_invoice.invoke({
    "invoice_id": 1001
})

print(invoice)


# Test 2: Get unpaid invoices

print("\n========== UNPAID INVOICES ==========")

unpaid = get_unpaid_invoices.invoke({})

print(unpaid)