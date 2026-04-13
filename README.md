# refinitiv-student-renewal-automation

Personal automation script for renewing or registering a Refinitiv or LSEG student account by:
- submitting a student email on the registration page
- checking an inbox for the verification email
- opening the verification link
- completing the registration form automatically

## Disclaimer
This project automates a third-party website and mailbox flow. Page structure, email contents, field names, anti-bot protections, or terms of service may change at any time and break the automation. Review the target service terms and use this responsibly.

## Requirements
- Python 3.10+
- Google Chrome installed
- Access to an IMAP-enabled email inbox

## Install
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Configuration
Set these environment variables before running:

### Required
- `LICENSE_EMAIL`: the student email address submitted on the registration page
- `EMAIL_ACCOUNT`: the inbox username used to receive the verification email
- `EMAIL_PASSWORD`: the inbox password or app password
- `FIRST_NAME`: the first name to submit in the registration form
- `LAST_NAME`: the last name to submit in the registration form

### Optional
- `IMAP_SERVER`: IMAP hostname, default `in.virgilio.it`
- `STUDENT_REFERENCE`: visible text to select in the student reference dropdown, default `MATH`
- `SCHEDULE_TIME`: daily run time in `HH:MM`, default `06:05`
- `HEADLESS`: set to `true` to run Chrome headlessly
- `EMAIL_SUBJECT_KEYWORD`: keyword used to identify the verification email, default `LSEG`
- `VERIFICATION_LINK_KEYWORD`: keyword used to identify the verification link, default `myaccount.lseg.com/productregistration.html`
- `EMAIL_TIMEOUT`: max wait time in seconds for the email, default `300`
- `POLLING_INTERVAL`: inbox polling interval in seconds, default `15`

Example:
```bash
export LICENSE_EMAIL="student@example.edu"
export EMAIL_ACCOUNT="mailbox@example.com"
export EMAIL_PASSWORD="your-app-password"
export FIRST_NAME="Jane"
export LAST_NAME="Doe"
export IMAP_SERVER="imap.example.com"
export STUDENT_REFERENCE="MATH"
export SCHEDULE_TIME="06:05"
```

## Run
```bash
python refinitiv_renew.py
```

The script starts a simple daily scheduler and waits for the configured time.

## Notes
- This repository does not include real credentials or personal details.
- You may need to adapt selectors or dropdown values if the registration flow changes.
- For safer operation, prefer mailbox app passwords over a primary account password.

## OpenClaw note
This repository was lightly prepared for publication with OpenClaw assistance, including removal of embedded secrets and a documentation pass.

## License
MIT
