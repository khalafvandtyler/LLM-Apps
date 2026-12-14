
import asyncio
import json
import sys

import ollama

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


MODEL = "qwen2.5:3b"

SYSTEM_PROMPT = """
You are a customer service AI assistant.

You can search customer information using MCP tools.

Rules:
1. When the user asks about a specific customer,
   use search_customer with the exact client number.
2. Never invent customer information.
3. If the customer does not exist, clearly say so.
4. Use list_customers only when the user asks to
   see available customers.
5. Only report information returned by the MCP server.
6. Present customer information clearly.
7. Do not expose information about other customers
   when searching for one customer.
"""


def convert_mcp_tools(mcp_tools):
    """
    Convert MCP tool definitions into Ollama
    function-calling tool definitions.
    """

    ollama_tools = []

    for tool in mcp_tools:
        ollama_tools.append({
            "type": "function",
            "function": {
                "name": tool.name,
                "description": tool.description or "",
                "parameters": tool.inputSchema
            }
        })

    return ollama_tools


async def main():

    server_params = StdioServerParameters(
        command=sys.executable,
        args=["server.py"]
    )

    print("Starting Customer AI Assistant...")
    print("Connecting to MCP server...")

    async with stdio_client(server_params) as (read, write):

        async with ClientSession(read, write) as session:

            await session.initialize()

            # Discover tools from MCP server
            tools_response = await session.list_tools()

            available_tools = convert_mcp_tools(
                tools_response.tools
            )

            print("\nConnected to MCP server.")
            print("Available MCP tools:")

            for tool in tools_response.tools:
                print(f" - {tool.name}")

            print("\nCustomer AI Assistant is ready.")
            print("Type 'exit' to quit.\n")

            messages = [
                {
                    "role": "system",
                    "content": SYSTEM_PROMPT
                }
            ]

            while True:

                user_input = input("You: ").strip()

                if user_input.lower() in ["exit", "quit"]:
                    print("Goodbye!")
                    break

                if not user_input:
                    continue

                messages.append({
                    "role": "user",
                    "content": user_input
                })

                try:

                    # Ask the local LLM
                    response = ollama.chat(
                        model=MODEL,
                        messages=messages,
                        tools=available_tools
                    )

                    # Process tool calls
                    while response.message.tool_calls:

                        # Keep assistant tool-call message
                        messages.append(
                            response.message.model_dump(
                                exclude_none=True
                            )
                        )

                        for tool_call in response.message.tool_calls:

                            tool_name = tool_call.function.name

                            tool_args = tool_call.function.arguments

                            print(
                                f"\n[Calling MCP tool: {tool_name}]"
                            )

                            # Execute MCP tool
                            result = await session.call_tool(
                                tool_name,
                                arguments=tool_args
                            )

                            result_text = []

                            for item in result.content:
                                if hasattr(item, "text"):
                                    result_text.append(item.text)

                            tool_output = "\n".join(result_text)

                            if result.isError:
                                tool_output = json.dumps({
                                    "success": False,
                                    "message": tool_output
                                })

                            # Return MCP result to the LLM
                            messages.append({
                                "role": "tool",
                                "tool_name": tool_name,
                                "content": tool_output
                            })

                        # Let the model process tool results
                        response = ollama.chat(
                            model=MODEL,
                            messages=messages,
                            tools=available_tools
                        )

                    # Display final AI answer
                    answer = response.message.content

                    messages.append({
                        "role": "assistant",
                        "content": answer
                    })

                    print(f"\nAI: {answer}\n")

                except Exception as error:
                    print(f"\nError: {error}\n")


if __name__ == "__main__":
    asyncio.run(main())
