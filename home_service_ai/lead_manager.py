import csv
import os
from datetime import date, datetime

FOLDER = os.path.dirname(os.path.abspath(__file__))
LEADS_FILE = os.path.join(FOLDER, "leads.csv")

FIELDS = [
    "name",
    "service",
    "phone",
    "address",
    "preferred_time",
    "job_description",
    "status",
    "follow_up_date",
    "last_contacted",
]


def load_leads():
    with open(LEADS_FILE, "r", newline="", encoding="utf-8-sig") as file:
        return list(csv.DictReader(file))


def save_leads(leads):
    with open(LEADS_FILE, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(leads)


def view_leads():
    leads = load_leads()

    if not leads:
        print("\nNo leads found.")
        return

    print("\n========== ALL LEADS ==========")

    for number, lead in enumerate(leads, start=1):
        print(f"\nLead {number}")
        print("Name:", lead.get("name", ""))
        print("Service:", lead.get("service", ""))
        print("Phone:", lead.get("phone", ""))
        print("Status:", lead.get("status", "NEW"))
        print("Follow-up:", lead.get("follow_up_date", "") or "Not scheduled")


def choose_lead(leads):
    if not leads:
        print("No leads found.")
        return None

    for number, lead in enumerate(leads, start=1):
        print(f"{number}. {lead.get('name', '')} — {lead.get('service', '')}")

    try:
        choice = int(input("Enter lead number: "))
        if 1 <= choice <= len(leads):
            return choice - 1
    except ValueError:
        pass

    print("Invalid selection.")
    return None


def update_status():
    leads = load_leads()
    index = choose_lead(leads)

    if index is None:
        return

    print("\n1. NEW")
    print("2. CONTACTED")
    print("3. BOOKED")
    print("4. COMPLETED")
    print("5. CANCELLED")

    statuses = {
        "1": "NEW",
        "2": "CONTACTED",
        "3": "BOOKED",
        "4": "COMPLETED",
        "5": "CANCELLED",
    }

    choice = input("Choose new status: ").strip()

    if choice not in statuses:
        print("Invalid status choice.")
        return

    leads[index]["status"] = statuses[choice]

    if statuses[choice] == "CONTACTED":
        leads[index]["last_contacted"] = date.today().isoformat()

    save_leads(leads)
    print("SUCCESS: Lead status updated.")


def schedule_follow_up():
    leads = load_leads()
    index = choose_lead(leads)

    if index is None:
        return

    follow_up = input("Enter follow-up date (YYYY-MM-DD): ").strip()

    try:
        datetime.strptime(follow_up, "%Y-%m-%d")
    except ValueError:
        print("Invalid date. Use YYYY-MM-DD, for example 2026-10-20.")
        return

    leads[index]["follow_up_date"] = follow_up
    save_leads(leads)
    print("SUCCESS: Follow-up date saved.")


def view_follow_ups():
    leads = load_leads()
    today = date.today().isoformat()
    found = False

    print("\n========== FOLLOW-UPS DUE ==========")

    for lead in leads:
        follow_up = (lead.get("follow_up_date") or "").strip()
        status = (lead.get("status") or "NEW").strip().upper()

        if (
            follow_up
            and follow_up <= today
            and status not in ["BOOKED", "COMPLETED", "CANCELLED"]
        ):
            print("\nName:", lead.get("name", ""))
            print("Service:", lead.get("service", ""))
            print("Follow-up date:", follow_up)
            found = True

    if not found:
        print("No leads are due for follow-up.")


def main():
    if not os.path.exists(LEADS_FILE):
        print("ERROR: leads.csv not found.")
        return

    while True:
        print("\n====== AI RECEPTIONIST LEAD MANAGER ======")
        print("1. View all leads")
        print("2. Update lead status")
        print("3. Schedule follow-up")
        print("4. View follow-ups due")
        print("5. Exit")

        choice = input("Choose an option (1-5): ").strip()

        if choice == "1":
            view_leads()
        elif choice == "2":
            update_status()
        elif choice == "3":
            schedule_follow_up()
        elif choice == "4":
            view_follow_ups()
        elif choice == "5":
            print("Lead manager closed.")
            break
        else:
            print("Please enter a number from 1 to 5.")


if __name__ == "__main__":
    main()