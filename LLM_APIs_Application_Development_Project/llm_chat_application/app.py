import json
import os
from datetime import datetime

import streamlit as st
from dotenv import load_dotenv
from openai import OpenAI, APIConnectionError, APIStatusError, RateLimitError, AuthenticationError

load_dotenv()
if not os.getenv("OPENAI_API_KEY") and hasattr(st, "secrets") and "OPENAI_API_KEY" in st.secrets:
    os.environ["OPENAI_API_KEY"] = st.secrets["OPENAI_API_KEY"]

st.set_page_config(page_title="Nova AI Chat", page_icon="💬", layout="wide")

if "messages" not in st.session_state:
    st.session_state.messages = []
if "total_input_tokens" not in st.session_state:
    st.session_state.total_input_tokens = 0
if "total_output_tokens" not in st.session_state:
    st.session_state.total_output_tokens = 0

st.markdown("""
<style>
.block-container {max-width: 1050px; padding-top: 2rem;}
.hero {padding: 1.3rem 1.5rem; border-radius: 18px;
       background: linear-gradient(120deg,#18233f,#563b83); color: white; margin-bottom: 1rem;}
.hero h1 {color:white; margin:0;}
.hero p {color:#e8e7ff; margin:.35rem 0 0;}
[data-testid="stChatMessage"] {border-radius: 14px;}
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="hero"><h1>💬 Nova AI Chat</h1><p>Your personal AI assistant — ask, learn, create and explore.</p></div>', unsafe_allow_html=True)

with st.sidebar:
    st.header("⚙️ Chat settings")
    api_key = st.text_input("OpenAI API key", value=os.getenv("OPENAI_API_KEY", ""), type="password",
                            help="Your key stays in this server session. Never share it or commit it to GitHub.")
    model = st.selectbox("Model", ["gpt-4.1-mini", "gpt-4.1", "gpt-4o-mini"], index=0)
    instructions = st.text_area("Custom instructions", "You are a helpful, clear and friendly AI assistant.", height=110)
    temperature = st.slider("Creativity", 0.0, 2.0, 0.7, 0.1)
    max_tokens = st.slider("Maximum output tokens", 100, 4000, 1000, 100)
    structured = st.checkbox("Request JSON response", value=False)
    st.divider()
    st.subheader("💰 Usage estimate")
    input_rate = st.number_input("Input price per 1M tokens (USD)", min_value=0.0, value=0.0, step=0.1)
    output_rate = st.number_input("Output price per 1M tokens (USD)", min_value=0.0, value=0.0, step=0.1)
    estimated_cost = (st.session_state.total_input_tokens * input_rate +
                      st.session_state.total_output_tokens * output_rate) / 1_000_000
    st.metric("Input tokens", f"{st.session_state.total_input_tokens:,}")
    st.metric("Output tokens", f"{st.session_state.total_output_tokens:,}")
    st.metric("Estimated API cost", f"${estimated_cost:.6f}")
    st.caption("Enter current model prices from the provider's pricing page. Estimate excludes taxes and may differ from billing.")
    if st.button("🗑️ Clear conversation", use_container_width=True):
        st.session_state.messages = []
        st.session_state.total_input_tokens = 0
        st.session_state.total_output_tokens = 0
        st.rerun()

left, right = st.columns([3, 1])
with left:
    st.caption("Conversation")
with right:
    st.caption(f"Messages: {len(st.session_state.messages)}")

for item in st.session_state.messages:
    with st.chat_message(item["role"]):
        if item.get("json"):
            st.json(item["content"])
        else:
            st.markdown(item["content"])

prompt = st.chat_input("Message Nova AI...")
if prompt:
    if not api_key:
        st.error("Add your OpenAI API key in the sidebar to start chatting.")
        st.stop()

    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Keep a bounded history to control token use and API cost.
    history = st.session_state.messages[-16:]
    api_input = [{"role": m["role"], "content": m["content"]} for m in history]

    with st.chat_message("assistant"):
        with st.spinner("Nova is thinking..."):
            try:
                client = OpenAI(api_key=api_key, timeout=45.0, max_retries=2)
                kwargs = {
                    "model": model,
                    "instructions": instructions,
                    "input": api_input,
                    "max_output_tokens": max_tokens,
                    "temperature": temperature,
                }
                if structured:
                    kwargs["text"] = {"format": {"type": "json_object"}}
                    kwargs["instructions"] += " Return a valid JSON object only."
                response = client.responses.create(**kwargs)
                answer = response.output_text or "The model returned no text. Please try again."
                usage = response.usage
                if usage:
                    st.session_state.total_input_tokens += usage.input_tokens or 0
                    st.session_state.total_output_tokens += usage.output_tokens or 0

                if structured:
                    try:
                        parsed = json.loads(answer)
                        st.json(parsed)
                        st.session_state.messages.append({"role": "assistant", "content": parsed, "json": True})
                    except json.JSONDecodeError:
                        st.warning("The response was not valid JSON. Showing the raw response.")
                        st.markdown(answer)
                        st.session_state.messages.append({"role": "assistant", "content": answer})
                else:
                    st.markdown(answer)
                    st.session_state.messages.append({"role": "assistant", "content": answer})

                if usage:
                    st.caption(f"Tokens this reply — input: {usage.input_tokens:,} · output: {usage.output_tokens:,}")
            except AuthenticationError:
                st.error("Authentication failed. Check that your API key is correct and active.")
            except RateLimitError:
                st.error("Rate limit or API quota reached. Check your API billing and usage limits.")
            except APIConnectionError:
                st.error("Could not connect to the API. Check your internet connection and try again.")
            except APIStatusError as exc:
                st.error(f"API returned an error (HTTP {exc.status_code}). Please review your model and API settings.")
            except (ValueError, TypeError) as exc:
                st.error(f"Request configuration error: {exc}")
            except Exception:
                st.error("Something went wrong. Please try again. Avoid sharing API keys in screenshots or messages.")

st.divider()
st.caption("Nova AI Chat • Python + Streamlit + OpenAI Responses API")
