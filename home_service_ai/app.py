
import os
import asyncio
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv

from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

from home_service_agent.agent import root_agent


# -----------------------------
# PAGE CONFIGURATION
# -----------------------------

st.set_page_config(
    page_title="AI Home Service Receptionist",
    page_icon="🏠",
    layout="centered",
)

st.title("🏠 AI Home Service Receptionist")
st.write(
    "Welcome! I can help you request plumbing, electrical, "
    "HVAC, cleaning, appliance repair, and other home services."
)

# -----------------------------
# API KEY CONFIGURATION
# -----------------------------

BASE_DIR = Path(__file__).parent
load_dotenv(BASE_DIR / ".env")

api_key = os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY")

try:
    api_key = api_key or st.secrets.get("GOOGLE_API_KEY")
    api_key = api_key or st.secrets.get("GEMINI_API_KEY")
except Exception:
    pass

if api_key:
    os.environ["GOOGLE_API_KEY"] = api_key
else:
    st.error(
        "Google API key not found. Add GOOGLE_API_KEY to your "
        "local .env file or Streamlit Cloud Secrets."
    )
    st.stop()


# -----------------------------
# ADK SESSION CONFIGURATION
# -----------------------------

APP_NAME = "home_service_ai"
USER_ID = "streamlit_customer"

if "session_service" not in st.session_state:
    st.session_state.session_service = InMemorySessionService()

if "runner" not in st.session_state:
    st.session_state.runner = Runner(
        agent=root_agent,
        app_name=APP_NAME,
        session_service=st.session_state.session_service,
    )

if "session_id" not in st.session_state:
    session = asyncio.run(
        st.session_state.session_service.create_session(
            app_name=APP_NAME,
            user_id=USER_ID,
        )
    )
    st.session_state.session_id = session.id


# -----------------------------
# CHAT FUNCTION
# -----------------------------

async def get_agent_response(message):
    response_text = ""

    async for event in st.session_state.runner.run_async(
        user_id=USER_ID,
        session_id=st.session_state.session_id,
        new_message=types.Content(
            role="user",
            parts=[types.Part(text=message)],
        ),
    ):
        if event.is_final_response() and event.content:
            parts = event.content.parts or []
            response_text = "\n".join(
                part.text
                for part in parts
                if getattr(part, "text", None)
            )

    return response_text or "I couldn't generate a response. Please try again."


# -----------------------------
# CHAT HISTORY
# -----------------------------

if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": (
                "Hello! Welcome to our home-service support desk. "
                "What home service do you need help with today?"
            ),
        }
    ]

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])


# -----------------------------
# CUSTOMER CHAT INPUT
# -----------------------------

user_message = st.chat_input("Type your message here...")

if user_message:
    st.session_state.messages.append(
        {"role": "user", "content": user_message}
    )

    with st.chat_message("user"):
        st.markdown(user_message)

    with st.chat_message("assistant"):
        with st.spinner("Your receptionist is responding..."):
            try:
                answer = asyncio.run(get_agent_response(user_message))
                st.markdown(answer)

                st.session_state.messages.append(
                    {"role": "assistant", "content": answer}
                )

            except Exception as error:
                st.error(
                    "Something went wrong while contacting the AI "
                    "receptionist. Please check the app logs."
                )
                st.exception(error)
