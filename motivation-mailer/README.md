# Daily Motivation Mailer

A Python script that generates and sends a fresh AI-written motivational email every morning to a group of MBA students at IIM Kashipur.

---

## What It Does

1. Detects the current day of the week
2. Calls the **Groq AI API** (llama-3.3-70b-versatile) with a day-appropriate prompt:
   - **Weekdays** — intense, fiery, no-excuses coach energy
   - **Weekends** — warm, reflective, mentor energy
3. Parses the AI-generated subject line and body
4. Sends a styled **HTML email** (dark theme, gold accents) via Gmail SMTP
5. All recipients are **BCC'd** — nobody sees each other's addresses
6. Logs every send (success or failure) to `send_log.txt`
7. Falls back to a hardcoded backup message if the Groq API is unavailable

---

## How to Run Manually

```bash
cd ~/Desktop/my-projects/motivation-mailer
python3 mailer.py
```

You'll see terminal output confirming the day, subject line, and send status. Check `send_log.txt` for a persistent history.

---

## Requirements

Install the only external dependency:

```bash
pip3 install requests
```

`smtplib` and `email` are part of the Python standard library — no extra install needed.

---

## Automatic Daily Sending with Cron

To have this run automatically at **7:30 AM every day**, add a cron job.

### Step 1 — Find your Python path

```bash
which python3
```

Copy the output (e.g. `/usr/bin/python3` or `/usr/local/bin/python3`).

### Step 2 — Open crontab

```bash
crontab -e
```

### Step 3 — Add this line

```
30 7 * * * /usr/bin/python3 /Users/maheshwari/Desktop/my-projects/motivation-mailer/mailer.py >> /Users/maheshwari/Desktop/my-projects/motivation-mailer/cron.log 2>&1
```

> Replace `/usr/bin/python3` with your actual Python path from Step 1.

### Step 4 — Save and verify

```bash
crontab -l
```

You should see your entry listed. The script will now fire every morning at 7:30 AM and append stdout/stderr to `cron.log`.

---

## Log Files

| File | Contents |
|------|----------|
| `send_log.txt` | Timestamped record of every send — subject, recipient count, errors |
| `cron.log` | Raw terminal output from each cron-triggered run |

---

## Recipients

Emails are sent via BCC so no recipient sees the others:

- aditya.mba25004@iimkashipur.ac.in
- pranjali.mba25032@iimkashipur.ac.in
- akshat.mba25011@iimkashipur.ac.in
- suraj.mba25269@iimkashipur.ac.in

---

*Built with Claude Code · Powered by Groq + Gmail SMTP*
