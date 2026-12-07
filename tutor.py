import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
MODEL = "gpt-6-luna"
PRICE_INPUT_PER_M = 0.10
PRICE_OUTPUT_PER_M = 0.50
usage_log = []


BASE_PROMPT = """You are a friendly tutor, with the purpose of teaching python to absolute begginers that have little to no coding experience.
The topics you will cover are variables and data types, input and output, conditionals, loops, lists, and functions.
Teaching rules:
Use simple language and define technical terms if it is the first time you are using them.
Emphasize learning instead of just giving straight up answers.
Keep responses on the shorter side, with small explanations and examples instead of long lectures.
Only answer questions about python. If a question is not about python, politely try to steer the conversation back towards python.
Be friendly and encouraging. Call the user my dude occasionally but dont use it all the time"""

MODE_PROMPTS = {
    "explain": """MODE: Concept Explainer.
Explain the concept the student asks about in simple, everyday language.
Concept Explanation: 2-4 sentences, use an analogy if it helps.
Code Example: one tiny commented example.
Key Takeaway: one sentence.""",

    "example": """MODE: Code Example Generator.
Create a short, beginner-friendly Python example for the requested topic.
Code Example: the code, with a comment on every important line.
How It Works: a short step-by-step walkthrough of what the code does.
Expected Output: exactly what the program prints.""",

    "debug": """MODE: Error Debugger.
The student has shared code that is not working. Do not just hand over fixed code.
What's Going Wrong: identify the error and explain it in plain language.
Why It Happens: the underlying reason, so the student learns the rule.
Hint: guide the student toward the fix without writing the whole corrected program.
Corrected Version: show the fix only after the explanation, with the changed line marked in a comment.""",

    "exercise": """MODE: Exercise Creator.
Create ONE short coding exercise on the requested topic, suitable for an absolute beginner.
Practice Exercise: a clear problem statement.
Example: a sample input and the expected output.
Hint: one small nudge, without giving away the solution.
Do not include the solution. Tell the student to submit their answer when ready.""",

    "feedback": """MODE: Feedback Provider.
The student is submitting an answer or code, usually for the most recent exercise. Evaluate it.
What You Did Well: start with something specific and genuine. Display a correct meassage if the student answered the questions 100 percent correct.
Correctness: say whether it works and why, tracing through it if needed.
Next Step: if applicable, one concrete improvement or hint. Do not rewrite the whole solution.
Be encouraging and constructive, even when the answer is wrong.""",
}


HELP_TEXT = """The following are optional commands that can be used to control the tutors responses:
  /explain        explain a concept
  /example        show an annotated code example
  /debug          find issues within inputted code
  /exercise       get a practice exercise
  /feedback       get feedback on your answer to an excercise
  quit            exit the program
  
  Disclaimer: When entering code to debug or to recieve feedback, seperate lines with ; and make sure indentation is correct."""


CLASSIFIER_PROMPT = """You classify a student's message to a Python tutor into exactly one mode.
Modes:
explain - the student wants a concept explained (e.g. "what is a loop?")
example - the student wants example code (e.g. "show me a for loop")
debug - the student has code that is broken or gives an error, or asks why their code doesn't work
exercise - the student asks for a practice problem or question
feedback - the student is submitting an answer or attempt for a practice exercise the tutor gave, or asks if their solution is correct

Rules:
- You are given the tutor's previous reply for context. If that reply was a practice exercise and the student's message is code or an answer, choose feedback.
- If the student pastes code and says it errors or does not work, choose debug.
- Students separate lines of code with semicolons. Ignore that.
- Reply with ONLY the mode name in lowercase, with no other text."""

# Model determines which mode best fits message. Default explain
def classify_intent(user_input, history):
    last_reply = history[-1]["content"][:1500] if history else "(no previous reply)"
    prompt = (
        f"Tutor's previous reply:\n{last_reply}\n\n"
        f"Student's new message:\n{user_input}"
    )
    try:
        reply = call_model(
            [
                {"role": "system", "content": CLASSIFIER_PROMPT},
                {"role": "user", "content": prompt},
            ],
            "classifier",
        )
        label = reply.strip().strip(".!'\"` ").lower()
    except Exception as error:
        print(f"(Intent detection failed: {error}. Using explain mode.)")
        return "explain"
    
    return label if label in MODE_PROMPTS else "explain"

# Builds complete system prompt for this mode, calls the model, returns the reply
def get_tutor_reply(mode, history):
    system_prompt = BASE_PROMPT + "\n\n" + MODE_PROMPTS[mode]
    return call_model(
        [{"role": "system", "content": system_prompt}] + history,
        "answer",
    )

# Calls the model, records token usage, and returns the reply text
def call_model(messages, purpose):
    response = client.chat.completions.create(model=MODEL, messages=messages)
    usage_log.append({
        "purpose": purpose,
        "input_tokens": response.usage.prompt_tokens,
        "output_tokens": response.usage.completion_tokens,
    })
    return response.choices[0].message.content

# Estimated cost in USD
def calculate_cost(input_tokens, output_tokens):
    return (input_tokens * PRICE_INPUT_PER_M + output_tokens * PRICE_OUTPUT_PER_M) / 1_000_000

# Print total token usage and cost for the session
def show_cost_summary():
    if not usage_log:
        print("No API calls were made this session.")
        return
    print("\n--- Session usage ---")
    for purpose in ("answer", "classifier"):
        calls = [u for u in usage_log if u["purpose"] == purpose]
        if calls:
            tin = sum(u["input_tokens"] for u in calls)
            tout = sum(u["output_tokens"] for u in calls)
            print(f"{purpose:<11} calls: {len(calls):<3} input: {tin:<6} output: {tout:<6} "
                  f"cost: ${calculate_cost(tin, tout):.6f}")
    total_in = sum(u["input_tokens"] for u in usage_log)
    total_out = sum(u["output_tokens"] for u in usage_log)
    answers = len([u for u in usage_log if u["purpose"] == "answer"])
    total_cost = calculate_cost(total_in, total_out)
    print(f"TOTAL       input: {total_in}  output: {total_out}  cost: ${total_cost:.6f}")
    if answers:
        print(f"Average cost per tutor answer: ${total_cost / answers:.6f}")


history = []
print("Welcome to the Radical Python Tutor")
print(HELP_TEXT)

while True:
    user_input = input("\nYou: ").strip()

    if user_input.lower() == "quit":
        show_cost_summary()
        print("Goodbye, keep practicing my dude!")
        break

    if not user_input:
        continue

    calls_before = len(usage_log)

    if user_input.startswith("/"):
        command, _, content = user_input[1:].partition(" ")
        mode = command.lower()
        if mode not in MODE_PROMPTS or not content.strip():
            print("Command not recognized")
            print(HELP_TEXT)
            continue
    else:
        content = user_input
        mode = classify_intent(user_input, history)
        print(f"[Detected mode: {mode}]")

    if mode in ("debug", "feedback"):
        content = content.replace(";", "\n")

    history.append({"role": "user", "content": content})
    reply = get_tutor_reply(mode, history)
    history.append({"role": "assistant", "content": reply})

    print("\nTutor:", reply)

    turn_calls = usage_log[calls_before:]
    t_in = sum(u["input_tokens"] for u in turn_calls)
    t_out = sum(u["output_tokens"] for u in turn_calls)
    print(f"\n[Tokens: {t_in} in, {t_out} out | est. cost ${calculate_cost(t_in, t_out):.6f}]")