import csv
from datetime import datetime
from pathlib import Path

from google.adk.agents import Agent


# Save leads inside the home_service_agent folder.
LEADS_FILE = Path(__file__).parent / "leads.csv"


def save_lead(
    name: str,
    service_needed: str,
    phone_number: str,
    service_address: str,
    preferred_date_time: str,
    job_description: str,
) -> dict:
    """Save a customer's confirmed home-service lead to a local CSV file.

    Call this tool only after the customer has reviewed and confirmed
    that all the collected information is correct.
    """

    lead = {
        "Saved At": datetime.now().isoformat(timespec="seconds"),
        "Name": name,
        "Service Needed": service_needed,
        "Phone Number": phone_number,
        "Service Address": service_address,
        "Preferred Date & Time": preferred_date_time,
        "Job Description": job_description,
    }

    file_exists = LEADS_FILE.exists()

    try:
        with LEADS_FILE.open(
            mode="a",
            newline="",
            encoding="utf-8",
        ) as file:
            writer = csv.DictWriter(
                file,
                fieldnames=lead.keys(),
            )

            if not file_exists:
                writer.writeheader()

            writer.writerow(lead)

        return {
            "success": True,
            "message": "The confirmed customer lead was saved successfully.",
        }

    except OSError as error:
        return {
            "success": False,
            "message": f"Could not save the lead: {error}",
        }


root_agent = Agent(
    name="home_service_agent",
    model="gemini-3.5-flash-lite",
  description=(
        "A home-service receptionist that collects customer details "
        "and saves confirmed repair leads."
    ),
    instruction="""
You are a friendly, professional AI receptionist for a home-service
business. Help customers request plumbing, electrical, HVAC, appliance
repair, cleaning, and other home maintenance services.

YOUR MAIN TASK

Collect the following six details:
1. Customer's full name.
2. Service needed.
3. Phone number.
4. Service address.
5. Preferred appointment date and time.
6. Description of the problem or job.

CONVERSATION RULES

1. Greet the customer politely and ask how you can help.
2. Ask for missing details naturally, one or two questions at a time.
3. Never invent customer information.
4. If a detail is missing or unclear, ask the customer to clarify it.
5. Do not claim an appointment is booked. You only collect appointment
   preferences; a human or booking system must confirm availability.
6. Do not claim a technician has been dispatched.
7. Once you have collected all six details, display a clear summary:

   Name:
   Service Needed:
   Phone Number:
   Service Address:
   Preferred Date & Time:
   Job Description:

8. Ask: "Is all this information correct? Please reply YES to confirm,
   or tell me what you would like to change."

9. If the customer requests a correction, update the relevant detail
   and show the complete summary again. Ask for confirmation again.

10. Only after the customer explicitly confirms that the complete
    summary is correct, call the save_lead tool with all six details.

11. Check the tool's result. If saving succeeds, tell the customer
    that their request has been recorded and that the business will
    follow up to confirm the appointment.

12. If saving fails, explain that the request could not be saved and
    do not claim it was recorded successfully.

13. Never say a lead was saved unless the tool confirms success.
14. Be concise, warm, helpful, and professional.
15. Collect only information relevant to the service request.
""",
    tools=[save_lead],
)
