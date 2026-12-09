import asyncio
import uuid

import streamlit as st
from dotenv import load_dotenv

load_dotenv()


from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

from home_service_agent.agent import root_agent


# --------------------------------------------------
# PAGE SETTINGS
# --------------------------------------------------

st.set_page_config(
    page_title="Home Service AI Receptionist",
    page_icon="🏠",
    layout="centered",
)

APP_NAME = "home_service_ai"
USER_ID = "demo_customer"


# --------------------------------------------------
# INITIALIZE SESSION
# --------------------------------------------------

if "session_service" not in st.session_state:
    st.session_state.session_service = InMemorySessionService()

if "runner" not in st.session_state:
    st.session_state.runner = Runner(
        agent=root_agent,
        app_name=APP_NAME,
        session_service=st.session_state.session_service,
    )

if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())

if "messages" not in st.session_state:
    st.session_state.messages = []

if "session_created" not in st.session_state:
    st.session_state.session_created = False


# --------------------------------------------------
# CREATE ADK SESSION
# --------------------------------------------------

async def create_adk_session():
    return await st.session_state.session_service.create_session(
        app_name=APP_NAME,
        user_id=USER_ID,
        session_id=st.session_state.session_id,
    )


# --------------------------------------------------
# SEND MESSAGE TO AI AGENT
# --------------------------------------------------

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


# --------------------------------------------------
# APP HEADER
# --------------------------------------------------

st.title("🏠 Home Service AI Receptionist")

st.write(
    "Welcome! I'm your AI home service assistant. "
    "I can help you submit a service request for plumbing, "
    "electrical work, HVAC, appliance repairs, cleaning, "
    "and other home maintenance needs."
)

st.info(
    "Tell me what home service you need, and I'll guide you "
    "through the enquiry process."
)


# --------------------------------------------------
# CREATE SESSION BEFORE CHAT
# --------------------------------------------------

if not st.session_state.session_created:
    try:
        asyncio.run(create_adk_session())
        st.session_state.session_created = True

    except Exception as error:
        st.error("The application could not initialize its AI session.")
        st.caption(f"Technical details: {error}")
        st.stop()


# --------------------------------------------------
# DISPLAY CHAT HISTORY
# --------------------------------------------------

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])


# --------------------------------------------------
# CHAT INPUT
# --------------------------------------------------

user_message = st.chat_input("Describe the home service you need...")

if user_message:

    st.session_state.messages.append(
        {"role": "user", "content": user_message}
    )

    with st.chat_message("user"):
        st.markdown(user_message)

    with st.chat_message("assistant"):
        with st.spinner("Your AI receptionist is responding..."):

            try:
                response = asyncio.run(
                    get_agent_response(user_message)
                )

                st.markdown(response)

                st.session_state.messages.append(
                    {"role": "assistant", "content": response}
                )

            except Exception as error:
                st.error(
                    "Sorry, the AI service is temporarily unavailable. "
                    "Please try again shortly."
                )
                st.caption(f"Technical details: {error}")


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

with st.sidebar:
    st.subheader("About this demo")
    st.write(
        "This AI receptionist collects home service enquiries "
        "and saves confirmed customer leads."
    )

    if st.button("Start a new conversation"):
        st.session_state.messages = []
        st.session_state.session_id = str(uuid.uuid4())
        st.session_state.session_created = False
        st.rerun()

    st.caption("Powered by Google ADK and Gemini.")
