import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

messages = [
    {"role": "system", "content": "You are a helpful Python tutor."}
]

print("Python Tutor (type 'quit' to exit)")

while True:
    user_input = input("\nYou: ")

    if user_input.strip().lower() == "quit":
        print("Goodbye, keep learning my dude!")
        break

    messages.append({"role": "user", "content": user_input})
    
    response = client.chat.completions.create(
        model="gpt-6-luna",
        messages=messages,
    )

    reply = response.choices[0].message.content
    messages.append({"role": "assistant", "content": reply})

    print("\nTutor:", reply)