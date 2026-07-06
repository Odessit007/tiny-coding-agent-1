import argparse
import os

from dotenv import load_dotenv
from openai import OpenAI


def main():
    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()

    load_dotenv()
    api_key = os.environ.get("OPENROUTER_API_KEY")
    if api_key is None:
        raise RuntimeError("OPENROUTER_API_KEY is not set")

    client = OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=api_key,
    )
    messages = [
        {
            "role": "user",
            "content": args.user_prompt,
        }
    ]
    response = client.chat.completions.create(
        model="openrouter/free",
        # model="nvidia/nemotron-3-ultra-550b-a55b:free",
        messages=messages,
    )
    if response.usage is None:
        raise RuntimeError("No usage information returned, request has probably failed.")
    prompt_tokens = response.usage.prompt_tokens
    completion_tokens = response.usage.completion_tokens
    if args.verbose:
        print("User prompt:", messages[0]["content"])
        print("Prompt tokens:", prompt_tokens)
        print("Response tokens:", completion_tokens)
    print("Response:\n", response.choices[0].message.content)


if __name__ == "__main__":
    main()
