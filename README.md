# AI_Final_Project
This project is a Python tutor for beginners that uses the OpenAI gpt-6-luna API to generate responses. The model has 5 models of generating responses.

1. Explain: Explains any basic question the user may have and generates small bits of code to clarify.
2. Example: Generates example code with annotated comments.
3. Debug: Reads user-inputed code and check for errors. Explains what went wrong and suggests a fix for any bugs found.
4. Exercise: Generates problems for the user to test themself with
5. Feedback: Gives feedback on answers to exercise questions

Commands can be used to manually control the response mode or the API can classify each prompt into a mode on its own. The program also keeps track of how many tokens are used and the approximate cost per question. A summary of the entire token usage is given at the end of each session.

Setup:
1. Clone the repository
   - https://github.com/fhorter48/AI_Final_Project.git
2. Activate virtual environment
   - python -m venv venv
   - venv\Scripts\activate
3. Install the dependencies
   - pip install -r requirements.txt
4. Replace "enter key here" with your API key in .env.eaxample and change the filename to .env
5. Test connection

The terminal command to run the program within the virtual environment is python tutor.py