import json
from typing import List
from pydantic import BaseModel, ValidationError

class LineItem(BaseModel):
    description: str
    quantity: int
    unit_price: float
    subtotal: float | None = None

class InvoiceOutput(BaseModel):
    vendor: str
    invoice_id: str | None = None
    date: str | None = None
    total: float
    currency: str | None = None
    line_items: List[LineItem]

def check(output: str, context=None) -> bool:
    """
    Validation hook for promptfoo.
    Returns True if the output is valid JSON and matches InvoiceOutput schema.
    """
    try:
        data = json.loads(output)
        InvoiceOutput.model_validate(data)
        return True
    except Exception as e:
        # Return the error message as the second part of a tuple or just False
        return False

if __name__ == "__main__":
    # Quick local test
    test_json = '{"vendor": "Test", "invoice_id": "123", "date": "2024-01-01", "total": 10.0, "currency": "USD", "line_items": []}'
    print(f"Valid test: {check(test_json)}")
    invalid_json = '{"vendor": "Test"}'
    print(f"Invalid test: {check(invalid_json)}")
