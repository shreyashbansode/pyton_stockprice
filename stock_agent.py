# import json
# from groq import Groq
# import os

# from dotenv import load_dotenv
# from yahoo_finance_demo import get_stock_price

# load_dotenv()

# api_key = os.getenv('GROQ_API_KEY')

# AVAILABLE_TOOLS = {
#     "get_stock_price":get_stock_price
# }

# def groq_client ():
#      client = Groq(api_key=api_key) 
#      return client
# TOOL_DEFINATION =[
#     {
#         'type':'function',
#         "name":'get_stock_price',
#         "description":'Get the current price of a stock given its ticker symbol',
#         "parameters":{
#             "type":"object",
#             "properties":{
#                 "ticker_symbol":{
#                     "type":"string",
#                     "description":"the ticker symbol of the stock to get the price of eg AAPL"
#                 }
#             },
#             "required":["ticker_symbol"]
#         }
#     }
# ]


# SYSTEM_PROMPT =""""
# You are a helpful stock market assistant. when the user asks about a stock price,
# think step-by-step about what you need to do, then call the get_stock_price tool with the correct ticker symbol.after recieving the result,present the information in a clear, and frindly manner.
# Always reason out loud before actingn so the user can follow your chain of thought
# """



# FEW_SHOT_EXAMPLES =[
#     {
#         'role':'user',
#         'content':'How much is Apple stock right now ?'
#     },
#     {
#         'role':'assistant',
#         'content':(
#             "the user is asking about the Apple's stock price .Apple's ticker symbol is AAPL."
#             "Let me fetch the current price of Apple stock"
#         ),
#         "tool_calls":[
#           {
#                "id":"tool_call_01",
#                          "type":"function",
#                          "function":{
#                              "name":'get_stock_price',
#                              "arguments":json.dumps({
#                                  "ticker_symbol":"AAPL"
#                              })
#                          }
#           }
#         ]
#     },

#     {
#         "role":'tool',
#         "tool_call_id":"call_01",
#         "content":json.dumps({"ticker":"AAPL","price":200.3,"currency":"USD"}),
#     },
#     {
#         "role":"assistant",
#         "content":(
#             "Apple (AAPL is currently trading at $ 200.30 per share in USD)"
#         )
#     },


# ]



# def run_agent(user_query: str) -> None:
#     """Single-turn agent using an LLM."""

#     messages = [
#         {
#             "role": "system",
#             "content": SYSTEM_PROMPT
#         },
#         {
#             "role": "user",
#             "content": user_query
#         }
#     ]

#     print(f"\n{'=' * 60}")
#     print(f"User: {user_query}")
#     print(f"{'=' * 60}")

#     client = groq_client()

#     while True:

#         response = client.chat.completions.create(
#             model="openai/gpt-oss-120b",
#             messages=messages,
#             tools=TOOL_DEFINATION
#         )

#         choice = response.choices[0]
#         assistant_message = choice.message

#         messages.append(assistant_message)

#         if assistant_message.content:
#             print(f"Assistant: {assistant_message.content}\n")

#         if choice.finish_reason == "stop":
#             break

#         if not assistant_message.tool_calls:
#             break


# def main():
#     print("stock price agent ( type 'quit' to exit)")
#     print('-' *45)


#     while True:
#         query = input("\nYou:").strip()
#         if not query:
#             continue
#         if query.lower() in ("quit","exit","q"):
#             print('Good By!')
#             break
#         run_agent(query)





import json
import os

from groq import Groq
from dotenv import load_dotenv
from yahoo_finance_demo import get_stock_price

load_dotenv()

# Get API key
api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise ValueError("GROQ_API_KEY not found in .env file")


# Available Python functions
AVAILABLE_TOOLS = {
    "get_stock_price": get_stock_price
}


# Groq client
def groq_client():
    return Groq(api_key=api_key)


# Tool definitions (JSON schema)
TOOL_DEFINATION = [
    {
        "type": "function",
        "function": {
            "name": "get_stock_price",
            "description": "Get the current price of a stock given its ticker symbol",
            "parameters": {
                "type": "object",
                "properties": {
                    "ticker_symbol": {
                        "type": "string",
                        "description": "Stock ticker symbol, for example AAPL"
                    }
                },
                "required": ["ticker_symbol"]
            }
        }
    }
]


# System prompt
SYSTEM_PROMPT = """
You are a helpful stock market assistant.

When the user asks about a stock price:
1. Identify the stock ticker symbol.
2. Call the get_stock_price tool.
3. Use the tool result to answer the user clearly.

Do not invent stock prices.
Do not reveal private internal reasoning.
You may briefly explain what action you are taking.
"""


# Main agent function
def run_agent(user_query: str) -> None:

    messages = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT
        },
        {
            "role": "user",
            "content": user_query
        }
    ]

    print(f"\n{'=' * 60}")
    print(f"User: {user_query}")
    print(f"{'=' * 60}")

    client = groq_client()

    while True:

        # Send request to LLM
        response = client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=messages,
            tools=TOOL_DEFINATION,
            tool_choice="auto"
        )

        choice = response.choices[0]
        assistant_message = choice.message

        # Save assistant response
        messages.append(
            assistant_message.model_dump(exclude_none=True)
        )

        # Print assistant response
        if assistant_message.content:
            print(f"\nAssistant: {assistant_message.content}")

        # If model has completed its response
        if choice.finish_reason == "stop":
            break

        # Check whether LLM requested a tool
        if not assistant_message.tool_calls:
            break

        # Execute requested tools
        for tool_call in assistant_message.tool_calls:

            tool_name = tool_call.function.name

            tool_arguments = json.loads(
                tool_call.function.arguments
            )

            print(f"\nTool requested: {tool_name}")
            print(f"Tool arguments: {tool_arguments}")

            # Check whether tool exists
            if tool_name not in AVAILABLE_TOOLS:
                tool_result = {
                    "error": f"Tool {tool_name} not found"
                }

            else:
                try:
                    # Execute actual Python function
                    tool_function = AVAILABLE_TOOLS[tool_name]

                    tool_result = tool_function(**tool_arguments)

                except Exception as e:
                    tool_result = {
                        "error": str(e)
                    }

            print(f"Tool result: {tool_result}")

            # Send tool result back to LLM
            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": json.dumps(
                        tool_result,
                        default=str
                    )
                }
            )

    print("\nAgent execution completed.")


# Main function
def main():

    print("Stock Price Agent (type 'quit' to exit)")
    print("-" * 45)

    while True:

        query = input("\nYou: ").strip()

        if not query:
            continue

        if query.lower() in ("quit", "exit", "q"):
            print("Goodbye!")
            break

        run_agent(query)


if __name__ == "__main__":
    main()
