import os
import argparse
import sys
from dotenv import load_dotenv
from openai import OpenAI
from call_function import available_functions, call_function
from prompts import system_prompt
from config import MAX_ITERS


def main():
    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()
        
    load_dotenv()
    api_key = os.environ.get("OPENROUTER_API_KEY")
    if api_key is None:
        raise RuntimeError("No API key found")
        
    client = OpenAI(base_url="https://openrouter.ai/api/v1", api_key=api_key)
    messages = [
        {
            "role": "system",
            "content": system_prompt
        },
        {
            "role": "user",
            "content": args.user_prompt,
        }
    ]
    if args.verbose:
            print(f"User prompt: {args.user_prompt}\n")
    for _ in range(MAX_ITERS):
        result = generate_content(client, messages, args.verbose)
        if result is not None:
            print(result)
            break
    else:
        print("Max iterations reached")
        sys.exit(1)
        

def generate_content(client:OpenAI, messages:list, verbose:bool) -> str | None:
    response = client.chat.completions.create(
        model="openrouter/free",
        messages=messages,
        temperature=0,
        tools=available_functions
    )
    message = response.choices[0].message
    messages.append(message)
    
    if response.usage is None:
        raise RuntimeError("Response usage property was empty")
    prompt_tokens = response.usage.prompt_tokens
    response_tokens = response.usage.completion_tokens
    if verbose:
        print(f'Prompt tokens: {prompt_tokens}')
        print(f'Response tokens: {response_tokens}')
    if message.tool_calls:
        for tool_call in message.tool_calls:
            if tool_call.type != "function":
                continue
            result_message = call_function(tool_call, verbose)
            messages.append(result_message)
            if not result_message['content']:
                raise Exception('Error: tool message content was empty')
            if verbose:
                print(f"-> {result_message['content']}")
            
    else:
        return message.content

    return None


if __name__ == "__main__":
    main()
