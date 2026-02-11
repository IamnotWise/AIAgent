import os 
from dotenv import load_dotenv
from google import genai
import argparse
from google.genai import types
from prompts import system_prompt
from call_function import available_functions

def main():
    #print("Hello from aiagent!")
    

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
    #print("SYSTEM:", repr(system_prompt))
    #print("CONTENTS:", messages)

    gen_content(client,messages,args)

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
    print(response.text)
    if len(response.function_calls) > 0:
        for function_call in response.function_calls:
            print(f"Calling function: {function_call.name}({function_call.args})")
if __name__ == "__main__":
    main()
