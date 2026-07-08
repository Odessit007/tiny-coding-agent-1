import argparse
import os
import sys
from time import sleep

from dotenv import load_dotenv
from openai import OpenAI

from functions import available_functions, call_function


system_prompt = """
You are a helpful AI coding agent.

When a user asks a question or makes a request, make a plan and use the available functions to fulfill it. You have access to the following functions:

- get_files_info(directory): List files and directories at the given path, showing file sizes and whether each entry is a directory. Use "." for the working directory root.
- get_file_content(file_path): Read and return the full contents of a file.
- run_python_file(file_path, args): Execute a Python file with optional list of string arguments and return its output.
- write_file(file_path, content): Write or overwrite a file with the given content.

Guidelines:
- All paths must be relative to the working directory. Do not use absolute paths or attempt to traverse outside the working directory.
- You do not need to specify the working directory in your function calls — it is automatically injected for security reasons.
- Before reading or modifying a file, explore the directory structure first if you are unsure where things are.
- When fixing bugs or implementing features, read the relevant files before making changes.
- Prefer making targeted, minimal edits rather than rewriting entire files.
- Do not write any redundant information like comments unless it is explicitly requested by the user.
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

    # client = OpenAI(
    #     base_url="https://openrouter.ai/api/v1",
    #     api_key=api_key,
    # )
    client = OpenAI(
        base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
        api_key=os.environ["GEMINI_API_KEY"],
    )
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
    n_requests = 0
    for _ in range(args.max_iterations or 20):
        if n_requests == 14:
            print("Reached 14 requests. Going to sleep for one minute")
            sleep(60)
            n_requests = 0
        response = client.chat.completions.create(
            model="gemini-3.1-flash-lite",
            # model="openrouter/free",
            # model="nvidia/nemotron-3-ultra-550b-a55b:free",
            messages=messages,
            tools=available_functions,
            # temperature=0.0,
        )
        n_requests += 1
        if response.usage is None:
            raise RuntimeError("No usage information returned, request has probably failed.")
        prompt_tokens = response.usage.prompt_tokens
        completion_tokens = response.usage.completion_tokens
        if args.verbose:
            print("Last message:", messages[-1]["content"])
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
        sys.argv.extend(["Fix the bug: 3 + 7 * 2 shouldn't be 20.", "--verbose", "--max-iterations", "50"])
    main()
