import pywhatkit as kit
import time
import random
import re
import logging
from datetime import datetime
from pathlib import Path
import pandas as pd

LOG_FILE = "send_log.csv"
IMAGE_PATH = None  # e.g. "poster.jpg" or None for text-only

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(message)s")

def clean_number(num):
    num = re.sub(r"[^\d+]", "", str(num).strip())
    if not num.startswith("+"):
        num = "+91" + num  # Default India
    return num if re.fullmatch(r"\+\d{10,15}", num) else None

def log_result(phone, status, error=""):
    row = pd.DataFrame([{
        "Time": datetime.now().isoformat(timespec="seconds"),
        "Phone": phone, "Status": status, "Error": error
    }])
    row.to_csv(LOG_FILE, mode="a", header=not Path(LOG_FILE).exists(), index=False)

def get_user_input():
    print("=== WhatsApp Auto Sender ===")
    print("Enter phone numbers separated by comma")
    print("Example: 9876543210, +918765432109, 9988776655\n")
    
    numbers_input = input("Enter phone number(s): ").strip()
    message = input("Enter your message: ").strip()
    
    # Optional image
    use_image = input("Send image also? (y/n): ").strip().lower()
    image_path = None
    if use_image == "y":
        image_path = input("Enter image path (e.g. poster.jpg): ").strip()
        if not Path(image_path).exists():
            print(f"Image not found: {image_path}, sending text only.")
            image_path = None

    if not numbers_input or not message:
        print("Phone number and message cannot be empty.")
        return [], "", None

    numbers = [n.strip() for n in numbers_input.split(",") if n.strip()]
    return numbers, message, image_path

def main():
    numbers, message, image_path = get_user_input()
    if not numbers:
        return

    print(f"\nSending to {len(numbers)} number(s)...")
    print(f"Message: {message}\n")

    for raw_number in numbers:
        phone = clean_number(raw_number)

        if not phone:
            print(f"Invalid number skipped: {raw_number}")
            log_result(raw_number, "Failed", "Invalid number")
            continue

        try:
            logging.info(f"Sending to {phone}...")
            if image_path:
                kit.sendwhats_image(phone, image_path, message, wait_time=20, tab_close=True, close_time=3)
            else:
                kit.sendwhatmsg_instantly(phone, message, wait_time=15, tab_close=True, close_time=3)
            
            log_result(phone, "Success")
            print(f"Sent to {phone}")
        except Exception as e:
            logging.error(f"Failed for {phone}: {e}")
            log_result(phone, "Failed", str(e))

        if phone != numbers[-1]:
            delay = random.randint(25, 45)
            print(f"Waiting {delay}s before next...")
            time.sleep(delay)

    print(f"\nDone. Log saved in {LOG_FILE}")

if __name__ == "__main__":
    main()