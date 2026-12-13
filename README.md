# Home Service AI Receptionist

An AI-powered customer enquiry and lead-capture application built for home-service businesses.

## Live Demo
https://home-service-ai-receptionist-gmqkmvdzbavgud4zcmfnzf.streamlit.app/

## Overview
This project demonstrates how AI can help home-service businesses collect customer enquiries, understand service requests and organize potential customer information.

## Key Features
- Conversational AI receptionist.
- Collects customer names and contact details.
- Captures service requirements and problem descriptions.
- Collects preferred service dates and times.
- Records service addresses.
- Requests customer contact consent.
- Confirms enquiries before saving.
- Automatically saves confirmed enquiries to Google Sheets.

## Technologies Used
- Python
- Google Agent Development Kit (ADK)
- Google Gemini
- Streamlit
- Google Sheets API
- gspread
- Git and GitHub

## How It Works
1. A customer opens the Streamlit application.
2. The AI receptionist asks questions about the requested home service.
3. The customer provides the required information.
4. The receptionist presents the enquiry for confirmation.
5. Confirmed enquiries are saved to Google Sheets.

## Project Links
- Live application: https://home-service-ai-receptionist-gmqkmvdzbavgud4zcmfnzf.streamlit.app/
- Source code: https://github.com/odunayojude/home-service-ai-receptionist

## Installation
Clone the repository:

```bash
git clone https://github.com/odunayojude/home-service-ai-receptionist.git
```

Install dependencies using the project's requirements file:

```bash
pip install -r home_service_ai/requirements.txt
```

Configure your Gemini API key and Google Sheets service-account credentials securely before running the application.

## Future Improvements
- More advanced lead-management features.
- Business-specific customization.
- Additional customer communication channels.
- Appointment-management integrations.

## Author
Built as an AI engineering and automation portfolio project.

## System Architecture

The diagram below illustrates how the customer,
Streamlit interface, Google ADK, Gemini and
Google Sheets work together.

![Welcome Screen](screenshots/welcome.png)

## Project Screenshots

### Welcome Screen
![AI Receptionist Welcome Screen](screenshots/welcome.png)

### Customer Conversation
![Customer Conversation](screenshots/conversation.png)

### Google Sheets Integration
![Google Sheets Lead Storage](screenshots/google-sheets.png)

### System Architecture
![System Architecture](screenshots/architecture.png)
