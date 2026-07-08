import argparse
import json
import os
import sys

from dotenv import load_dotenv
from openai import OpenAI

from functions import available_functions, call_function


system_prompt = """
You are a helpful AI coding agent.

When a user asks a question or makes a request, make a function call plan. You can perform the following operations:

- List files and directories
- Read file contents
- Execute Python files with optional arguments
- Write or overwrite files

All paths you provide should be relative to the working directory. You do not need to specify the working directory in your function calls as it is automatically injected for security reasons.
"""


def main():
    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    parser.add_argument("--max-iterations", type=int, help="Maximum number of agentic loop iterations")
    args = parser.parse_args()

    load_dotenv()
    api_key = os.environ.get("OPENROUTER_API_KEY")
    if api_key is None:
        raise RuntimeError("OPENROUTER_API_KEY is not set")

    client = OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=api_key,
    )
    # client = OpenAI(
    #     base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
    #     api_key=os.environ["GEMINI_API_KEY"],
    # )
    messages = [
        {
            "role": "system",
            "content": system_prompt,
        },
        {
            "role": "user",
            "content": args.user_prompt,
        }
    ]
    for _ in range(args.max_iterations or 20):
        response = client.chat.completions.create(
            # model="gemini-3.1-flash-lite",
            model="openrouter/free",
            # model="nvidia/nemotron-3-ultra-550b-a55b:free",
            messages=messages,
            tools=available_functions,
            # temperature=0.0,
        )
        if response.usage is None:
            raise RuntimeError("No usage information returned, request has probably failed.")
        prompt_tokens = response.usage.prompt_tokens
        completion_tokens = response.usage.completion_tokens
        if args.verbose:
            print("User prompt:", messages[0]["content"])
            print("Prompt tokens:", prompt_tokens)
            print("Response tokens:", completion_tokens)

        message = response.choices[0].message
        messages.append(message)
        if message.tool_calls:
            for tool_call in message.tool_calls:
                result_message = call_function(tool_call, verbose=args.verbose)
                messages.append(result_message)
                if args.verbose:
                    print(f"-> {result_message['content']}")
        else:
            print("Response:\n", response.choices[0].message.content)
            break
    else:
        exit(1)


if __name__ == "__main__":
    if len(sys.argv) == 1:
        sys.argv.extend(["Explain how the calculator renders the result to the console.", "--verbose"])
    main()
