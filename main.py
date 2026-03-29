import os
import sys
import argparse
import time
from prompts import system_prompt
from dotenv import load_dotenv
from google import genai
from google.genai import types
from functions.call_functions import available_functions, call_function


def main():
    print("Hello from aiagent!")
    load_dotenv()

    api_key = os.environ.get("GEMINI_API_KEY")
    if api_key is None:
        raise RuntimeError("No api key available in environment")

    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()

    messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]
    for _ in range(10):
        time.sleep(15)
        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=messages,
            config=types.GenerateContentConfig(
                system_instruction=system_prompt, 
                tools=[available_functions]
            ),
        )

        if response.candidates:
            for candidate in response.candidates:
                messages.append(candidate.content)

        if args.verbose:
            print(f"User prompt: {args.user_prompt}")
            print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
            print(f"Response tokens: {response.usage_metadata.candidates_token_count}")
        print("Response:")

        function_results = []
        if response.function_calls != None:
            for function in response.function_calls:
                function_call_result = call_function(function, args.verbose)
                if function_call_result.parts is None:
                    raise Exception("Error with function call parts")
                if function_call_result.parts[0].function_response is None:
                    raise Exception("Error with function call reponse")
                if function_call_result.parts[0].function_response.response is None:
                    raise Exception("Error with function call reponse's response")
                function_results.append(function_call_result.parts[0])

                if args.verbose:
                    print(f"-> {function_call_result.parts[0].function_response.response}")       
            if response.function_calls:
                messages.append(types.Content(role="user", parts=function_results))
        else:
            print("Final response:")
            print(response.text)
            break


if __name__ == "__main__":
    main()
