
async def get_agent_response(message):
    import asyncio
    import random

    from google.genai import errors

    max_attempts = 3

    for attempt in range(max_attempts):
        try:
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

        except errors.APIError as error:
            if error.code not in (408, 429, 500, 502, 503, 504):
                raise

            if attempt == max_attempts - 1:
                raise

            wait_time = (2 ** attempt) + random.uniform(0, 1)
            await asyncio.sleep(wait_time)
