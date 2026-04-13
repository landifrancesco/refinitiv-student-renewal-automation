import email
import imaplib
import logging
import os
import time
from typing import Optional

import schedule
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select, WebDriverWait
from webdriver_manager.chrome import ChromeDriverManager

REFINITIV_URL = "https://my.refinitiv.com/productregistration.html"
DEFAULT_SCHEDULE_TIME = "06:05"
DEFAULT_EMAIL_SUBJECT_KEYWORD = "LSEG"
DEFAULT_VERIFICATION_LINK_KEYWORD = "myaccount.lseg.com/productregistration.html"
DEFAULT_POLLING_INTERVAL = 15
DEFAULT_EMAIL_TIMEOUT = 300

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")


def getenv_required(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise ValueError(f"Missing required environment variable: {name}")
    return value


def load_config() -> dict:
    return {
        "license_email": getenv_required("LICENSE_EMAIL"),
        "email_account": getenv_required("EMAIL_ACCOUNT"),
        "email_password": getenv_required("EMAIL_PASSWORD"),
        "imap_server": os.getenv("IMAP_SERVER", "in.virgilio.it"),
        "first_name": getenv_required("FIRST_NAME"),
        "last_name": getenv_required("LAST_NAME"),
        "student_reference": os.getenv("STUDENT_REFERENCE", "MATH"),
        "schedule_time": os.getenv("SCHEDULE_TIME", DEFAULT_SCHEDULE_TIME),
        "headless": os.getenv("HEADLESS", "false").lower() == "true",
        "email_subject_keyword": os.getenv("EMAIL_SUBJECT_KEYWORD", DEFAULT_EMAIL_SUBJECT_KEYWORD),
        "verification_link_keyword": os.getenv(
            "VERIFICATION_LINK_KEYWORD", DEFAULT_VERIFICATION_LINK_KEYWORD
        ),
        "email_timeout": int(os.getenv("EMAIL_TIMEOUT", DEFAULT_EMAIL_TIMEOUT)),
        "polling_interval": int(os.getenv("POLLING_INTERVAL", DEFAULT_POLLING_INTERVAL)),
    }


def get_verification_link(config: dict) -> Optional[str]:
    mail = imaplib.IMAP4_SSL(config["imap_server"])
    mail.login(config["email_account"], config["email_password"])
    mail.select("inbox")

    timeout = config["email_timeout"]
    polling_interval = config["polling_interval"]
    elapsed_time = 0

    logging.info("Waiting for the verification email...")
    time.sleep(polling_interval)

    while elapsed_time < timeout:
        _, data = mail.search(None, "ALL")
        mail_ids = data[0].split()

        if not mail_ids:
            logging.info("No emails found yet. Retrying in %s seconds...", polling_interval)
            time.sleep(polling_interval)
            elapsed_time += polling_interval
            continue

        latest_email_id = mail_ids[-1]
        _, msg_data = mail.fetch(latest_email_id, "(RFC822)")
        raw_email = msg_data[0][1]
        msg = email.message_from_bytes(raw_email)

        subject = msg.get("Subject", "")
        if config["email_subject_keyword"] in subject:
            logging.info("Found matching verification email.")
            email_body = ""

            if msg.is_multipart():
                for part in msg.walk():
                    if part.get_content_type() in ["text/html", "text/plain"]:
                        email_body = part.get_payload(decode=True).decode(errors="ignore")
                        if email_body:
                            break
            else:
                email_body = msg.get_payload(decode=True).decode(errors="ignore")

            soup = BeautifulSoup(email_body, "html.parser")
            for anchor in soup.find_all("a", href=True):
                if config["verification_link_keyword"] in anchor["href"]:
                    logging.info("Verification link found.")
                    return anchor["href"]

        logging.info("Verification email not found yet. Retrying in %s seconds...", polling_interval)
        time.sleep(polling_interval)
        elapsed_time += polling_interval

    logging.error("Timed out waiting for the verification email.")
    return None


def automate_refinitiv(config: dict) -> None:
    options = Options()
    if config["headless"]:
        options.add_argument("--headless=new")

    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=options)
    wait = WebDriverWait(driver, 30)

    try:
        driver.get(REFINITIV_URL)

        reject_cookies = wait.until(EC.element_to_be_clickable((By.ID, "onetrust-reject-all-handler")))
        reject_cookies.click()

        email_input = wait.until(EC.presence_of_element_located((By.NAME, "emailId")))
        email_input.send_keys(config["license_email"])
        email_input.send_keys(Keys.RETURN)

        link = get_verification_link(config)
        if not link:
            return

        driver.get(link)

        first_name = wait.until(EC.presence_of_element_located((By.NAME, "firstName")))
        first_name.send_keys(config["first_name"])

        last_name = wait.until(EC.presence_of_element_located((By.NAME, "lastName")))
        last_name.send_keys(config["last_name"])

        dropdown_element = wait.until(EC.presence_of_element_located((By.NAME, "studentref")))
        dropdown = Select(dropdown_element)
        dropdown.select_by_visible_text(config["student_reference"])

        terms_checkbox = wait.until(EC.element_to_be_clickable((By.ID, "checkbox")))
        terms_checkbox.click()

        time.sleep(3)

        submit_button = wait.until(EC.element_to_be_clickable((By.ID, "step2Register")))
        submit_button.click()
        time.sleep(15)

        logging.info("Form submitted successfully.")
    finally:
        driver.quit()


def main() -> None:
    config = load_config()
    schedule.every().day.at(config["schedule_time"]).do(automate_refinitiv, config)

    logging.info("Scheduled task set to run daily at %s", config["schedule_time"])

    while True:
        schedule.run_pending()
        time.sleep(60)


if __name__ == "__main__":
    main()
