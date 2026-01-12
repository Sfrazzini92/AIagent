import os
import argparse
import sys
from tabnanny import verbose

from dotenv import load_dotenv
from google import genai
from google.genai import types

from prompts import system_prompt
from call_function import available_functions, call_function
from config import MAX_ITERS


def main():
    # 1. Parse command-line arguments
    parser = argparse.ArgumentParser(description="AIagent")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    args = parser.parse_args()

    # 2. Load API key and create client
    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY environment variable not set")
    client = genai.Client(api_key=api_key)

    # 3. Build initial messages list
    messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]

    # 4 Optionally echo prompt
    if args.verbose:
        print(f"User prompt: {args.user_prompt}\n")
    
    # 5. Hand off to generate_content
    finished = False
    for _ in range(MAX_ITERS):
        response = generate_content(client, messages, args.verbose)
        function_responses = []

        # Add candidates to conversation
        for candidate in response.candidates:
            if candidate.content:
                messages.append(candidate.content)

        # If no tool calls, we're done
        if not response.function_calls:
                print(response.text)
                finished = True
                break
        
        # Run tools and collect their parts
        for function_call in response.function_calls:
            result = call_function(function_call, args.verbose)

            if (
                not result.parts
                or not result.parts[0].function_response
                or not result.parts[0].function_response.response
            ):
                raise RuntimeError(f"Empty function response for {function_call.name}")
            
            if args.verbose:
                print(f"-> {result.parts[0].function_response.response}")

            function_responses.append(result.parts[0])

        # Add tool results as a user message
        messages.append(types.Content(role="user", parts=function_responses))

    # If we get here, the loop ended without breaking
    if not finished:
        print("Max iterations reached")
        sys.exit(1)

def generate_content(client, messages, verbose):
    # 1. Call the model
    response = client.models.generate_content(
        model = "gemini-2.5-flash", 
        contents = messages,
        config=types.GenerateContentConfig(
            tools=[available_functions],
            system_instruction=system_prompt,
            temperature = 0
            ),
        )
    
    # 2. Print token usage if verbose
    if verbose and response.usage_metadata:
        print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
        print(f"Response tokens: {response.usage_metadata.candidates_token_count}")
        
    return response

if __name__ == "__main__":
    main()