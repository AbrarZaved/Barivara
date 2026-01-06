import os
import environ
import requests
from django.conf import settings


def send_payment_notification_sms(
    owner, customer_name, property_title, amount, transaction_id
):
    """
    Send SMS notification to property owner after successful payment
    """
    # Get owner's phone number
    owner_phone = getattr(owner, "phone", None)
    if not owner_phone or owner_phone.strip() == "":
        print(f"Owner {owner.name} does not have a valid phone number. SMS not sent.")
        return

    url = settings.SMS_API_URL
    message = f"Payment Received! {customer_name} has booked your property '{property_title}' by paying 50% advance (৳{amount}). Transaction ID: {transaction_id}. Check your dashboard for details. Thanks for using our platform Barivara.com!"

    payload = {
        "api_key": settings.SMS_API_KEY,
        "senderid": settings.SMS_SENDER_ID,
        "number": owner_phone,
        "message": message,
    }

    try:
        response = requests.post(url, data=payload, timeout=10)
        response.raise_for_status()

        print(f"SMS sent to owner {owner.name} ({owner_phone})")
        print("Status Code:", response.status_code)
        print("Response:", response.text)

        return True

    except requests.exceptions.HTTPError as http_err:
        print(f"HTTP error occurred while sending SMS: {http_err}")
        return False

    except Exception as err:
        print(f"An error occurred while sending SMS: {err}")
        return False
