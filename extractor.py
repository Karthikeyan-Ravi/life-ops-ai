import os
from typing import Literal
from dotenv import load_dotenv
from openai import OpenAI
from pydantic import BaseModel, Field

load_dotenv()

client = OpenAI(
    base_url=os.getenv("LLM_BASE_URL"),
    api_key=os.getenv("LLM_API_KEY"),
)

# 1. Define the strict output contract (just like a C# DTO)
class ExpenseRecord(BaseModel):
    merchant: str = Field(description="Name of the store or vendor")
    amount: float = Field(description="Total amount paid as a decimal number")
    currency: Literal["GBP", "USD", "EUR", "INR"] = Field(description="3-letter currency code")
    date: str | None = Field(default=None, description="Transaction date in YYYY-MM-DD format, or null if missing")
    category: Literal["Groceries", "Dining", "Transport", "Utilities", "Shopping", "Other"]

# 2. A messy, real-world input (like a bank SMS or pasted receipt)
messy_text = "I travelled from London to Coimbatore on Nov 7th on Air Arabia through Sharjah. The cost of the ticket was £610 paid with card ending 4412."

# 3. Call the model with schema enforcement
response = client.beta.chat.completions.parse(
    model=os.getenv("LLM_MODEL"),
    temperature=0,
    reasoning_effort="none",
    messages=[
        {"role": "system", "content": "Extract the expense details from the user's text into the required JSON schema."},
        {"role": "user", "content": messy_text},
    ],
    response_format=ExpenseRecord,
)

# 4. Access the validated Pydantic object directly
expense = response.choices[0].message.parsed

print("Type:", type(expense))
print("Parsed Object:", expense)
print("\nClean JSON:\n", expense.model_dump_json(indent=2))
print("\nToken Usage:", response.usage)