# Nova AI Chat — LLM APIs & Application Development

A Python chat application built with Streamlit and the OpenAI Responses API.

## Features
- User prompt and AI response interface
- Conversation history within the current browser session
- Custom system instructions
- Model, creativity and maximum-output-token settings
- Optional JSON-mode responses with parsing and fallback
- API error handling for authentication, rate limits, network and server errors
- Input/output token tracking and configurable cost estimate
- API key entered in the sidebar or loaded from a local `.env` file
- Bounded recent conversation history to help manage token usage

## Requirements
- Python 3.10+
- An OpenAI API key with API billing/credits enabled

## Run locally (Windows)
1. Install Python 3.10 or later.
2. Extract this project ZIP.
3. Open the project folder in VS Code or a terminal.
4. Create a virtual environment:

   ```powershell
   py -m venv .venv
   .venv\Scripts\activate
   ```

5. Install packages:

   ```powershell
   pip install -r requirements.txt
   ```

6. Optional: copy `.env.example` to `.env` and add your key. Or paste the key into the app's sidebar. Never upload `.env` to GitHub.
7. Start the application:

   ```powershell
   streamlit run app.py
   ```

8. Open the local URL shown in the terminal (usually `http://localhost:8501`).

## Publish to GitHub
1. Create a new **public** GitHub repository, for example `nova-ai-chat`.
2. Upload `app.py`, `requirements.txt`, `README.md`, and `.gitignore`.
3. Do **not** upload `.env` or any API key.
4. Confirm the repository contains no secrets before publishing.

## Deploy a live website with Streamlit Community Cloud
1. Push the project files to GitHub.
2. Sign in to Streamlit Community Cloud and choose **New app**.
3. Select your repository, branch and `app.py`.
4. In the app's **Secrets** settings, add:

   ```toml
   OPENAI_API_KEY = "your-real-api-key"
   ```

5. Deploy. The app reads the key from the environment; if you use Streamlit secrets instead, add this near the top of `app.py` after `load_dotenv()`:

6. Open the deployed URL and test a prompt. The app automatically reads the Streamlit secret.

## Notes about API cost and security
- ChatGPT subscriptions and API billing are separate. API calls can incur charges.
- Cost estimate is only an estimate. Enter the current input/output rates for the selected model in the sidebar.
- The app tracks token counts returned by the API; it does not access your billing account.
- Do not commit API keys, `.env`, or screenshots containing secrets.
- This starter stores chat history in Streamlit session state; it is not permanent account-based storage and does not include user login.

## Deliverables checklist
- [x] GitHub-ready source code
- [x] Live-chat UI
- [x] API integration and authentication
- [x] Conversation history
- [x] Custom instructions and model parameters
- [x] JSON response mode
- [x] Error handling
- [x] Token tracking and configurable cost estimate
- [ ] GitHub repository URL — create and upload the project
- [ ] Live website URL — deploy using Streamlit Community Cloud
- [ ] Add your own API key in local environment or deployment secrets
