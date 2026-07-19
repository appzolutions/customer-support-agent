"""
LESSON 1: Tool Calling (Traditional Tool Calling)

WHAT WE'RE DOING:
Building the first building block of our Customer Support Agent project.
In this lesson, we teach the agent to answer a customer's question by
calling an external "tool" (here, a mock order-lookup function that
stands in for a real database or API) instead of guessing the answer.

GOAL:
Show how traditional tool calling works end-to-end:
send a message + tool definitions to the LLM -> LLM recommends a tool call
-> our app executes it -> we send the result back -> LLM gives the final answer.

KEY POINTS FROM THIS LESSON:
- Tool calling makes the LLM "context aware" of real-time data (DBs, APIs).
- The client app sends: (1) the conversation messages, (2) a list of tool
  definitions, to the LLM.
- A tool definition has 3 parts: name, description (when/how to use it),
  and input parameters.
- The LLM does NOT execute the tool itself — it only recommends which
  tool to call and with what arguments. Our application must execute it.
- We then send the tool's result back to the LLM, which uses it to
  produce the final, natural-language answer.
- DOWNSIDE (traditional tool calling): the LLM can hallucinate a tool
  call or supply incorrect/malformed parameters, since there's no
  safety net between the LLM's suggestion and execution.
- This sets up Lesson 2+: "Embedded tool calling", where a library sits
  between the app and the LLM, both defining AND executing tools, adding
  retries and reducing hallucination risk.
"""

from anthropic import Anthropic

client = Anthropic()

# --- Mock "database" of customer orders (stand-in for a real API/DB) ---
ORDERS_DB = {
    "ORD1001": {"status": "Shipped", "eta": "2 days"},
    "ORD1002": {"status": "Processing", "eta": "5 days"},
}


def lookup_order_status(order_id: str) -> dict:
    """
    The 'tool' our client application executes.
    In traditional tool calling, the LLM only tells us to call this;
    WE are responsible for actually running it.
    """
    return ORDERS_DB.get(
        order_id, {"status": "Not found", "eta": "N/A"}
    )


# --- Tool definition passed to the LLM (name, description, parameters) ---
tools = [
    {
        "name": "lookup_order_status",
        "description": (
            "Look up the shipping status and estimated delivery time "
            "for a customer's order using their order ID."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "order_id": {
                    "type": "string",
                    "description": "The customer's order ID, e.g. ORD1001",
                }
            },
            "required": ["order_id"],
        },
    }
]


def run_customer_support_turn(user_message: str):
    messages = [{"role": "user", "content": user_message}]

    # Step 1: Send message + tools to the LLM
    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=1000,
        tools=tools,
        messages=messages,
    )

    # Step 2: Check if the LLM wants to call a tool
    tool_use_block = next(
        (block for block in response.content if block.type == "tool_use"),
        None,
    )

    if tool_use_block is None:
        # No tool needed — LLM answered directly
        return response.content[0].text

    # Step 3: WE execute the tool (this is the "traditional" part —
    # the LLM only recommended it, our app runs it)
    order_id = tool_use_block.input["order_id"]
    tool_result = lookup_order_status(order_id)

    # Step 4: Send the tool result back to the LLM for the final answer
    messages.append({"role": "assistant", "content": response.content})
    messages.append(
        {
            "role": "user",
            "content": [
                {
                    "type": "tool_result",
                    "tool_use_id": tool_use_block.id,
                    "content": str(tool_result),
                }
            ],
        }
    )

    final_response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=1000,
        tools=tools,
        messages=messages,
    )

    return final_response.content[0].text


if __name__ == "__main__":
    answer = run_customer_support_turn(
        "Hey, can you tell me the status of my order ORD1001?"
    )
    print(answer)
