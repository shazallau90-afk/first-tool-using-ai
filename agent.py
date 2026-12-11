"""
Quest 1: My first tool-using AI
An AI model (Gemini) that can call ONE function: get_product_price.
The tool-use loop is written by hand so every step is visible.
"""

import json
import os
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

PRODUCTS_FILE = Path(__file__).parent / "products.json"
MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")

# ---------------------------------------------------------------
# 1. The actual Python function (the "tool")
# ---------------------------------------------------------------
def get_product_price(product_name: str) -> dict:
    """Look up a product's price in the local products.json file."""
    products = json.loads(PRODUCTS_FILE.read_text(encoding="utf-8"))
    for item in products:
        if item["name"].lower() == product_name.lower().strip():
            return {"found": True, "name": item["name"],
                    "price": item["price"], "currency": item["currency"],
                    "in_stock": item["in_stock"]}
    return {"found": False, "name": product_name,
            "available_products": [p["name"] for p in products]}


# Map tool names to real functions so the loop can run whatever the model asks for
AVAILABLE_TOOLS = {"get_product_price": get_product_price}


# ---------------------------------------------------------------
# 2. Describe the tool to the model (name, purpose, parameters)
# ---------------------------------------------------------------
price_tool = types.Tool(function_declarations=[
    types.FunctionDeclaration(
        name="get_product_price",
        description="Get the current price and stock status of a product from the store catalog.",
        parameters=types.Schema(
            type=types.Type.OBJECT,
            properties={
                "product_name": types.Schema(
                    type=types.Type.STRING,
                    description="Exact product name, e.g. 'Wireless Mouse'",
                )
            },
            required=["product_name"],
        ),
    )
])

config = types.GenerateContentConfig(
    tools=[price_tool],
    # We turn OFF automatic calling so we run the loop ourselves
    automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True),
    system_instruction="You are a helpful store assistant. Use the price tool whenever the user asks about a product's price or stock.",
)


def run(user_question: str) -> str:
    client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

    # Step 3: send the user question + tool definitions to the model
    contents = [types.Content(role="user", parts=[types.Part(text=user_question)])]
    print(f"\n[1] USER: {user_question}")

    while True:
        response = client.models.generate_content(model=MODEL, contents=contents, config=config)

        # Step 4: did the model ask to call a tool?
        if not response.function_calls:
            # Step 7: no more tool calls, this is the final answer
            print(f"[4] FINAL ANSWER: {response.text}")
            return response.text

        # Keep the model's tool request in the conversation history
        contents.append(response.candidates[0].content)

        tool_parts = []
        for call in response.function_calls:
            print(f"[2] MODEL WANTS TOOL: {call.name}({dict(call.args)})")

            # Step 5: our code runs the real function
            fn = AVAILABLE_TOOLS.get(call.name)
            result = fn(**call.args) if fn else {"error": f"Unknown tool {call.name}"}
            print(f"[3] TOOL RESULT: {result}")

            tool_parts.append(types.Part.from_function_response(name=call.name, response=result))

        # Step 6: send the tool result back to the model, loop again
        contents.append(types.Content(role="user", parts=tool_parts))


if __name__ == "__main__":
    print("Store assistant ready. Type 'exit' to quit.")
    while True:
        q = input("\nYou: ").strip()
        if q.lower() in {"exit", "quit"}:
            break
        if q:
            run(q)
