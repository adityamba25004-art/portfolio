# ── Time guard — must be the very first logic that runs ──────────────────────
from datetime import datetime
now = datetime.now()
if not (now.hour == 7 and now.minute == 30):
    print(f"Not scheduled time. Emails only send at 7:30 AM. Current time: {now.strftime('%H:%M')}")
    exit()

# ── Standard library imports ──────────────────────────────────────────────────
import smtplib
import logging
import sys
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

# ── Requests install check ────────────────────────────────────────────────────
try:
    import requests
except ImportError:
    print("Missing dependency. Run: pip3 install requests")
    sys.exit(1)

# ── Config ────────────────────────────────────────────────────────────────────

GROQ_API_KEY  = "YOUR_GROQ_API_KEY"
GROQ_MODEL    = "llama-3.3-70b-versatile"
GROQ_ENDPOINT = "https://api.groq.com/openai/v1/chat/completions"

SENDER_EMAIL = "aditya.mba25004@iimkashipur.ac.in"
APP_PASSWORD = "qkzz gztf iutq ckvo"
SMTP_SERVER  = "smtp.gmail.com"
SMTP_PORT    = 587

RECIPIENTS = [
    "aditya.mba25004@iimkashipur.ac.in",
    "pranjali.mba25032@iimkashipur.ac.in",
    "akshat.mba25011@iimkashipur.ac.in",
    "suraj.mba25269@iimkashipur.ac.in",
    "avijit.mba25288@iimkashipur.ac.in",
    "liza.mbaa25157@iimkashipur.ac.in",
]

# ── Prompts ───────────────────────────────────────────────────────────────────

WEEKDAY_PROMPT = (
    "You are a ruthless motivational coach writing a daily fire email "
    "to Crème de la Crème — a tight-knit group of ambitious MBA students at IIM Kashipur. "
    "They are grinding toward top placements, case competition wins, and building something "
    "meaningful with their careers. Write an intense, fiery, no-excuses morning email that:\n"
    "- Opens with a punchy subject line (return as SUBJECT: on first line)\n"
    "- References the specific day of the week\n"
    "- Calls out comfort zone thinking and destroys it\n"
    "- Gives ONE specific action the group should take today\n"
    "- Feels like it was written for a team, not an individual\n"
    "- Ends with a line that makes them feel unstoppable together\n"
    "- Under 200 words. Raw, real, no corporate fluff.\n"
    "- Sign off as: Your Daily Fire"
)

WEEKEND_PROMPT = (
    "You are a warm mentor writing a weekend morning email to "
    "Crème de la Crème — a group of MBA students at IIM Kashipur who grind hard all week. "
    "Write a warm, encouraging weekend email that:\n"
    "- Opens with a gentle subject line (return as SUBJECT: on first line)\n"
    "- Acknowledges the week the group just pushed through\n"
    "- Reminds them collectively why they started this journey\n"
    "- Gives ONE thing for the group to reflect on this weekend\n"
    "- Feels communal and warm — like a mentor who believes in all of them\n"
    "- Under 200 words. Human, genuine, no fluff.\n"
    "- Sign off as: Your Weekend Reminder"
)

# ── Backup (used if Groq fails) ───────────────────────────────────────────────

BACKUP_SUBJECT = "Good morning, Crème de la Crème ☕"
BACKUP_BODY = (
    "Today is another chance to be better than yesterday.\n\n"
    "Show up. Do the work. The rest will follow.\n\n"
    "You are Crème de la Crème for a reason."
)

# ── Logging setup ─────────────────────────────────────────────────────────────

logging.basicConfig(
    filename="send_log.txt",
    level=logging.INFO,
    format="[%(asctime)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)

# ── Functions ─────────────────────────────────────────────────────────────────

def call_groq(day_name: str, is_weekend: bool) -> str:
    system_prompt = WEEKEND_PROMPT if is_weekend else WEEKDAY_PROMPT
    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": GROQ_MODEL,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user",   "content": f"Today is {day_name}. Write the email now."},
        ],
        "temperature": 0.9,
        "max_tokens": 400,
    }
    response = requests.post(GROQ_ENDPOINT, json=payload, headers=headers, timeout=20)
    response.raise_for_status()
    return response.json()["choices"][0]["message"]["content"].strip()


def parse_subject_and_body(raw_text: str):
    lines = raw_text.strip().splitlines()
    subject = BACKUP_SUBJECT
    body_start = 0
    for i, line in enumerate(lines):
        if line.strip().upper().startswith("SUBJECT:"):
            subject = line.strip()[len("SUBJECT:"):].strip()
            body_start = i + 1
            break
    body = "\n".join(lines[body_start:]).strip()
    return subject, body


def build_html(body_text: str, day_name: str) -> str:
    paragraphs_html = ""
    for para in body_text.split("\n\n"):
        lines_html = para.strip().replace("\n", "<br>")
        if lines_html:
            paragraphs_html += f"        <p style='margin:0 0 18px 0;'>{lines_html}</p>\n"

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
</head>
<body style="margin:0;padding:0;background-color:#0D0D0D;font-family:'Helvetica Neue',Helvetica,Arial,sans-serif;">
  <table width="100%" cellpadding="0" cellspacing="0" style="background-color:#0D0D0D;padding:40px 0;">
    <tr>
      <td align="center">
        <table width="620" cellpadding="0" cellspacing="0" style="background-color:#141414;border-radius:10px;overflow:hidden;border:1px solid #2a2a2a;">

          <!-- Day badge -->
          <tr>
            <td style="background-color:#1a1a1a;padding:10px 36px;">
              <p style="margin:0;color:#555;font-size:11px;font-weight:600;letter-spacing:3px;text-transform:uppercase;">{day_name.upper()} · IIM KASHIPUR</p>
            </td>
          </tr>

          <!-- Gold header -->
          <tr>
            <td style="padding:32px 36px 0 36px;">
              <h1 style="margin:0;color:#C9A84C;font-size:26px;font-weight:700;line-height:1.3;">Good morning, Crème de la Crème ☕👑</h1>
            </td>
          </tr>

          <!-- Gold divider -->
          <tr>
            <td style="padding:16px 36px 24px 36px;">
              <hr style="border:none;border-top:1px solid #C9A84C;margin:0;opacity:0.4;">
            </td>
          </tr>

          <!-- Body -->
          <tr>
            <td style="padding:0 36px 32px 36px;color:#E8E8E8;font-size:16px;line-height:1.85;">
{paragraphs_html}
            </td>
          </tr>

          <!-- Footer divider -->
          <tr>
            <td style="padding:0 36px;">
              <hr style="border:none;border-top:1px solid #2a2a2a;margin:0;">
            </td>
          </tr>

          <!-- Footer -->
          <tr>
            <td style="padding:20px 36px;text-align:center;">
              <p style="margin:0;color:#444;font-size:12px;letter-spacing:0.5px;">Sent with 🔥 to the Crème de la Crème | IIM Kashipur</p>
            </td>
          </tr>

        </table>
      </td>
    </tr>
  </table>
</body>
</html>"""


def send_email(subject: str, html_body: str):
    msg = MIMEMultipart("alternative")
    msg["From"]    = SENDER_EMAIL
    msg["To"]      = ", ".join(RECIPIENTS)
    msg["Subject"] = subject

    msg.attach(MIMEText(html_body, "html"))

    with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
        server.ehlo()
        server.starttls()
        server.ehlo()
        server.login(SENDER_EMAIL, APP_PASSWORD)
        server.sendmail(SENDER_EMAIL, RECIPIENTS, msg.as_string())


# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    day_name   = now.strftime("%A")
    is_weekend = now.weekday() >= 5

    print(f"[{now.strftime('%H:%M:%S')}] Running mailer — {day_name} ({'weekend' if is_weekend else 'weekday'})")

    # Generate content via Groq
    try:
        raw = call_groq(day_name, is_weekend)
        subject, body = parse_subject_and_body(raw)
        print(f"  Subject : {subject}")
    except Exception as e:
        print(f"  Groq failed ({e}) — using backup message")
        logging.warning(f"Groq API failed: {e}")
        subject, body = BACKUP_SUBJECT, BACKUP_BODY

    # Send email
    html_body = build_html(body, day_name)
    try:
        send_email(subject, html_body)
        log_msg = f"SUCCESS - Email sent to {len(RECIPIENTS)} recipients"
        print(f"  {log_msg}")
        logging.info(log_msg)
    except Exception as e:
        log_msg = f"FAILED - Error: {e}"
        print(f"  ERROR: {log_msg}")
        logging.error(log_msg)


if __name__ == "__main__":
    main()
