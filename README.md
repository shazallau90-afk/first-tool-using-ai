# My First Tool-Using AI

Nexlevr Agentic AI Developer Internship, Beginner Track, Quest 1.

A small Python script where an AI model (Google Gemini) can call one function: `get_product_price`. The function reads prices from a local `products.json` file. Ask something like "How much is the wireless mouse?" and the model decides to call the tool, gets real data back, and answers using it.

## Project files

| File | What it does |
|---|---|
| `agent.py` | The tool, the tool definition, and the tool-use loop |
| `products.json` | Local product catalog (the data source) |
| `requirements.txt` | Python dependencies |
| `.env.example` | Template for your API key |

## How to run

```bash
git clone https://github.com/<your-username>/first-tool-using-ai.git
cd first-tool-using-ai
pip install -r requirements.txt
cp .env.example .env      # then paste your Gemini API key into .env
python agent.py
```

Get a free Gemini API key from Google AI Studio: https://aistudio.google.com/apikey

## Example run

```
You: How much is the mechanical keyboard?

[1] USER: How much is the mechanical keyboard?
[2] MODEL WANTS TOOL: get_product_price({'product_name': 'Mechanical Keyboard'})
[3] TOOL RESULT: {'found': True, 'name': 'Mechanical Keyboard', 'price': 8999, 'currency': 'PKR', 'in_stock': True}
[4] FINAL ANSWER: The Mechanical Keyboard costs 8,999 PKR and it is in stock.
```

## The tool-use loop, step by step

A language model cannot read files or run code by itself. It can only produce text. Tool use is how we let it "ask" our program to do something on its behalf.

**Step 1: Write the real function.**
`get_product_price(product_name)` is plain Python. It opens `products.json`, finds the product, and returns its price and stock. The model never runs this code directly.

**Step 2: Describe the tool to the model.**
We send a function declaration: the tool's name, a description of what it does, and its parameters (`product_name`, a string). The model uses this description to decide when the tool is useful and what arguments to pass.

**Step 3: Send the user's question along with the tool list.**
The user's message and the tool definition go to the model in one request.

**Step 4: The model decides.**
If the question needs data the model does not have (like a price), it does not answer with text. Instead it returns a function call: the tool name plus arguments, for example `get_product_price(product_name="Mechanical Keyboard")`. If no tool is needed, it simply answers.

**Step 5: Our code runs the function.**
The script reads the function call, looks up the matching Python function in `AVAILABLE_TOOLS`, and executes it with the arguments the model provided.

**Step 6: Send the result back to the model.**
The function's output is added to the conversation as a function response, and the whole conversation (question, the model's tool request, tool result) is sent to the model again.

**Step 7: The model gives the final answer.**
Now the model has real data, so it writes a normal answer for the user. The `while True` loop keeps going if the model asks for another tool call, and stops as soon as it replies with plain text.

```
User question
     |
     v
  Model  --(needs data?)-- no --> Final answer
     |
    yes
     v
 Function call (name + args)
     |
     v
 Our code runs get_product_price()
     |
     v
 Result sent back to model ---> (loop)
```

## Why the loop is written by hand

The Gemini SDK can call functions automatically, but that is turned off here (`automatic_function_calling disable=True`) so each step of the loop is visible in the code and in the console output.

## What I learned

- The model chooses the tool and the arguments; my code is what actually executes it.
- A clear tool description matters, because that is all the model knows about the tool.
- The tool result must be sent back, otherwise the model has nothing real to answer with.
