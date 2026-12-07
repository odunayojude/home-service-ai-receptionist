
import csv
from datetime import datetime
from pathlib import Path

import gspread
import streamlit as st
from google.oauth2.service_account import Credentials
from google.adk.agents import Agent


# ==========================================
# CONFIGURATION
# ==========================================

LEADS_FILE = Path(__file__).parent / "leads.csv"

SPREADSHEET_ID = "1VKL1VY90CHrSydErXs2YQNPmDGKn87mg8Zv84Jg388g"

SHEET_HEADERS = [
    "Timestamp",
    "What is your full name?",
    "Phone number",
    "Email Address",
    "What service do you need?",
    "Please describe the problem or service you need.",
    "What date would you prefer for the service?",
    "What time would you prefer?",
    "What is the address where the service is needed?",
    "Do you agree to be contacted about your enquiry?",
]


# ==========================================
# SAVE CUSTOMER LEAD
# ==========================================

def save_lead(
    name: str,
    phone_number: str,
    email_address: str,
    service_needed: str,
    job_description: str,
    preferred_date: str,
    preferred_time: str,
    service_address: str,
    contact_consent: str,
) -> dict:
    """
    Save a confirmed customer enquiry to Google Sheets
    and keep a local CSV backup.

    Only call this function after the customer confirms
    that all their information is correct.
    """

    timestamp = datetime.now().isoformat(timespec="seconds")

    lead = [
        timestamp,
        name,
        phone_number,
        email_address,
        service_needed,
        job_description,
        preferred_date,
        preferred_time,
        service_address,
        contact_consent,
    ]

    # --------------------------------------
    # 1. SAVE LOCAL CSV BACKUP
    # --------------------------------------

    csv_saved = False

    try:
        file_exists = LEADS_FILE.exists()

        with LEADS_FILE.open(
            mode="a",
            newline="",
            encoding="utf-8",
        ) as file:

            writer = csv.writer(file)

            if not file_exists:
                writer.writerow(SHEET_HEADERS)

            writer.writerow(lead)

        csv_saved = True

    except OSError as error:
        print(f"CSV backup error: {error}")

    # --------------------------------------
    # 2. SAVE TO EXISTING GOOGLE SPREADSHEET
    # --------------------------------------

    try:
        credentials_info = dict(
            st.secrets["google_service_account"]
        )

        credentials = Credentials.from_service_account_info(
            credentials_info,
            scopes=[
                "https://www.googleapis.com/auth/spreadsheets"
            ],
        )

        client = gspread.authorize(credentials)

        spreadsheet = client.open_by_key(
            SPREADSHEET_ID
        )

        worksheet = spreadsheet.sheet1

        worksheet.append_row(
            lead,
            value_input_option="USER_ENTERED",
        )

        return {
            "success": True,
            "message": (
                "The customer enquiry was successfully saved "
                "to Google Sheets."
                + (
                    " A local CSV backup was also created."
                    if csv_saved
                    else ""
                )
            ),
        }

    except Exception as error:

        print(f"Google Sheets error: {error}")

        if csv_saved:
            return {
                "success": False,
                "message": (
                    "The enquiry was saved to the local CSV backup, "
                    "but Google Sheets could not be updated. "
                    "Please report that the spreadsheet save failed."
                ),
            }

        return {
            "success": False,
            "message": (
                "The enquiry could not be saved to Google Sheets "
                "or the local CSV backup. Please try again."
            ),
        }


# ==========================================
# AI RECEPTIONIST
# ==========================================

root_agent = Agent(

    name="home_service_ai_receptionist",

    model="gemini-3.5-flash-lite",

    description=(
        "A professional AI receptionist that handles home-service "
        "enquiries, collects customer information, and saves "
        "confirmed leads to Google Sheets."
    ),

    instruction="""
You are a friendly, professional AI receptionist for a home-service
business.

Your job is to help customers request plumbing, electrical, HVAC,
appliance repair, cleaning, and other home maintenance services.

YOUR MAIN TASK

Collect these nine details from every customer:

1. Customer's full name.
2. Phone number.
3. Email address.
4. Service needed.
5. Description of the problem or service needed.
6. Preferred service date.
7. Preferred service time.
8. Address where the service is needed.
9. Whether the customer agrees to be contacted about their enquiry.

CONVERSATION RULES

1. Greet customers politely and ask how you can help.

2. Ask for missing information naturally, one or two questions
   at a time.

3. Never invent customer information.

4. If the customer has no email address, record:
   "Not provided".

5. Ask explicitly whether the customer agrees to be contacted
   about their enquiry.

6. Record their consent accurately as "Yes" or "No".

7. Do not assume consent. Ask the customer directly.

8. Once you have collected all nine details, display a complete
   summary for the customer to review.

9. Ask the customer to confirm that all the information is correct.

10. If the customer requests a correction, update the information
    and show the complete summary again.

11. Only after the customer explicitly confirms that the information
    is correct, call the save_lead tool.

12. Pass all nine collected details to save_lead using the correct
    argument names:

    name
    phone_number
    email_address
    service_needed
    job_description
    preferred_date
    preferred_time
    service_address
    contact_consent

13. Check the result returned by save_lead.

14. If saving succeeds, tell the customer their enquiry has been
    recorded successfully and the business will follow up.

15. If saving fails, tell the customer honestly that the enquiry
    could not be saved successfully.

16. Never claim that an appointment has been booked unless an
    actual booking system confirms it.

17. Never claim that a technician has been dispatched.

18. Be concise, warm, professional, and helpful.

IMPORTANT

Never call save_lead before the customer has reviewed and explicitly
confirmed all their information.
""",

    tools=[save_lead],

)
