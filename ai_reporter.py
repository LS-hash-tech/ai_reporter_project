# ========================================================
# SETUP & CONFIGURATION + COMMAND-LINE INTERFACE (CLI)
# ========================================================
# [✓] Ensure virtual environment is activated
# [✓] Install dependencies: openai, requests, smtplib, pytest, dotenv (optional)
# [✓] Create .env file for storing API keys
# [✓] Create .gitignore to exclude venv/, .env, and __pycache__/ etc...
# [✓] Program should accept two arguments:
#       - Email address
#       - Report type (e.g., weather, news_summary)
# [✓] Validate argument count (should be exactly 2)
# [✓] Validate email format (simple '@' and '.' check)
# [✓] Validate report type (must be one of supported options)
# [✓] Print helpful usage instructions if input is invalid

import requests
import sys
import os
from dotenv import load_dotenv
from openai import OpenAI
import smtplib  # handles email sending
from email.mime.text import (
    MIMEText,
)  # as it says in the word, emails will be containing texts
from email.mime.multipart import (
    MIMEMultipart,
)  # multiple parts such as heading + body..

allowed_report = ["stock_update", "forex_update"]

# ========================================================
# ERROR HANDLING
# ========================================================
# [✓] Wrap major sections (API fetch, AI, email) in try/except blocks
# [✓] Print user-friendly messages on failure
# [✓] Ensure program continues or exits cleanly after errors


def validate_inputs(args):
    if len(args) != 3:
        print(
            "please ensure that you are adding 1 email and 1 report, formatted like this: "
            "python ai_reporter.py <email> <report_type>"
        )
        sys.exit(1)
    email = args[1]
    report = args[2]

    if "@" not in email or "." not in email:
        print("Please make sure that the email is formatted correctly")
        sys.exit(1)

    if report not in allowed_report:
        print("Please choose between stock_update or forex_update")
        sys.exit(1)

    return email, report


# ========================================================
# DATA FETCHING (PUBLIC APIs) + AI-GENERATED SUMMARY (OPENAI)
# ========================================================
# [✓] Support at least two different report types
# [✓] Example options:
#       - Weather report → Weather API
#       - News summary → News API
# [✓] Fetch data using the `requests` library
# [✓] Parse the response and extract relevant info
# [✓] Handle potential API errors:
#       - Connection errors
#       - Invalid responses
#       - Missing API key
# [✓] Use OpenAI ChatCompletion (e.g., gpt-4o-mini)
# [✓] Create a clear and instructive prompt for summarization
# [✓] Process the API response to extract the summary text
# [✓] Handle OpenAI errors (invalid key, rate limit, etc.)
# [✓] Store generated summary for email sending


def fetch_stock_data():
    try:
        url = "http://api.marketstack.com/v1/eod"
        params = {"access_key": "8b8e92f10d53fe3eac286387390cfcc1", "symbols": "AAPL"}
        response = requests.get(url, params=params)
        response.raise_for_status()
        data = response.json()

        print("Stock Update:")
        for stock in data.get("data", []):
            print(stock["symbol"], stock["close"], stock["date"])

        # Return simplified structure for testing
        if "data" in data and len(data["data"]) > 0:
            first = data["data"][0]
            return {"symbol": first.get("symbol"), "price": first.get("close")}
        return {}
    except requests.exceptions.ConnectionError:
        print("Check your internet connection or the API server.")
        return None
    except requests.exceptions.HTTPError as err:
        print("API returned an error:", err)
        return None
    except ValueError:
        print("Couldn't parse JSON from API response")
        return None


def fetch_forex_data():
    try:
        url = "http://data.fixer.io/api/latest"
        params = {
            "access_key": "5a2d402f605edd67a163967cc229b43c",
            "symbols": "EUR,GBP,USD",
        }
        response = requests.get(url, params=params)
        response.raise_for_status()
        data = response.json()

        print("Forex Update:")
        print("EUR → GBP:", data["rates"].get("GBP", "N/A"))
        print("EUR → USD:", data["rates"].get("USD", "N/A"))

        # Return clean dict for testing
        return {
            "pair": "EUR/USD",
            "rate": data["rates"].get("USD", "N/A"),
        }
    except Exception as e:
        print(f"Error fetching forex data: {e}")
        return {}


# summary gen +
def generate_summary(data, report_type=None):
    try:
        load_dotenv()
        client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        prompt = f"Generate a short, clear email summary of the following {report_type or 'report'} data:\n{data}, make sure to start with hi not mentioning the receipent name, make sure to close the email with this, removing any common, friendly closing for emails but replacing with this: I am an AI-powered financial report generator that Layne built. I fetch live stock or forex data, summarizes it using ChatGPT, and emails the report automatically."
        ai_response = client.responses.create(model="gpt-4o-mini", input=prompt)
        summary_text = ai_response.output_text
        print("\nAI Summary:\n", summary_text)
        return {"summary": summary_text}
    except Exception as e:
        print("An unexpected OpenAI error occurred:", e)
        return {"summary": ""}


# ========================================================
# EMAIL SENDING (SMTP)
# ========================================================
# [✓] Use Gmail’s SMTP server (smtp.gmail.com, port 587)
# [✓] Use an App Password (not your real Gmail password)
# [✓] Format the email:
#       - Subject (based on report type)
#       - Body (AI-generated summary)
# [✓] Send the email to the address provided as argument
# [✓] Handle email sending errors gracefully


def send_summary_email(summary_text, recipient_email, report_type):
    try:
        sender_email = os.getenv("EMAIL_ADDRESS")
        sender_pass = os.getenv("EMAIL_PASSWORD")

        message = MIMEMultipart()
        message["From"] = sender_email
        message["To"] = recipient_email
        message["Subject"] = f"Your {report_type.replace('_', ' ').title()} Summary"

        message.attach(MIMEText(summary_text, "plain"))
        with smtplib.SMTP("smtp.gmail.com", 587) as server:
            server.starttls()
            server.login(sender_email, sender_pass)
            server.send_message(message)

        print(f"✅ Email sent successfully to {recipient_email}")
        return "Email sent"

    except Exception as e:
        print("❌ Failed to send email:", e)
        return "Email failed"


# MAIN
# ========================================================


def main():
    try:
        email, report = validate_inputs(sys.argv)
        if report == "stock_update":
            data = fetch_stock_data()
        elif report == "forex_update":
            data = fetch_forex_data()
        else:
            print("Invalid report type")
            sys.exit(1)

        if not data:
            print("No data retrieved, exiting.")
            sys.exit(1)

        summary_text = generate_summary(data, report)
        send_summary_email(summary_text["summary"], email, report)

    except Exception as main_error:
        print("\n⚠️ Something went wrong with the program:", main_error)
        sys.exit(1)


if __name__ == "__main__":
    main()


# ========================================================
# UNIT TESTING ----> check test_ai_reporter.py for more   :3
# ========================================================


# ========================================================
# CODE STRUCTURE & QUALITY
# ========================================================
# [✓] Organize code into logical functions:
#       - parse_arguments()
#       - fetch_data()
#       - generate_ai_summary()
#       - send_email()
#       - main()
# [✓] Keep naming clear and meaningful
# [-] Add docstrings and inline comments
# [✓] Follow PEP 8 formatting (readability, spacing, etc.)
# [-] Print confirmation when each stage completes successfully


# ========================================================
# FINAL REVIEW & SUBMISSION
# ========================================================
# [✓] Run full program with a test email
# [✓] Confirm email received with correct content
# [✓] Review code clarity and structure
# [✓] Ensure error handling and tests are working
# [✓] Submit final project for grading
