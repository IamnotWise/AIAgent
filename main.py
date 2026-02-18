import os
import sys

from dotenv import load_dotenv
from google import genai
import argparse
from google.genai import types
from prompts import system_prompt
from call_function import available_functions, call_function

def main():
    
    load_dotenv()
    api_key =  os.environ.get('GEMINI_API_KEY')
    
    if api_key is None:
        raise RuntimeError("GEMINI_API_KEY environment variable not set")
    client = genai.Client(api_key=api_key)

    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt",type=str, help="User prompt")
    parser.add_argument("--verbose",action="store_true",help="Enable verbose output")

    args = parser.parse_args()
    messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]
    
    for _ in range(20):
        gem_response = gen_content(client,messages,args)[0]
        function_responses = gen_content(client,messages,args)[1]
        if gem_response.candidates:
            for candidate in gem_response.candidates:
                messages.append(candidate)
                if len(gem_response.function_calls) == 0:
                    break
        messages.append(types.Content(role="user", parts=function_responses))
        if gem_response is None:
            print("May convert this to a try-except later")
            sys.exit(1)

def gen_content(client,messages,args):
    response = client.models.generate_content(
        model='gemini-2.5-flash',
        contents=messages,
        config = types.GenerateContentConfig(
            tools=[available_functions],
            system_instruction=system_prompt,temperature=0),
            )
    usage = response.usage_metadata
    if usage is None:
        raise RuntimeError("I don't know but the tokens are being funny")
    if args.verbose:
        print(f"User prompt: {args.user_prompt}")
        print(f"Prompt tokens: {usage.prompt_token_count}")
        print(f"Response tokens: {usage.candidates_token_count}")
    if response.text:
        print(response.text)
    if len(response.function_calls) > 0:
        for function_call in response.function_calls:
            function_call_result = call_function(function_call,verbose=args.verbose)
            if not function_call_result.parts:
                raise Exception("list shouldn't be empty")
            if function_call_result.parts[0].function_response is None:
                raise Exception("Should be a FunctionResponse object")
            if function_call_result.parts[0].function_response.response is None:
                raise Exception("Should contain a function result but it does not")
            function_results = [function_call_result.parts[0]]
            if args.verbose:
                print(f"-> {function_call_result.parts[0].function_response.response}")
    return response,function_results
if __name__ == "__main__":
    main()
