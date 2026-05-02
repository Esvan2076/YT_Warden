import os
import sys
import json
import random
from datetime import timedelta, datetime

# Check if running as a compiled executable
if getattr(sys, 'frozen', False):
    PROJECT_ROOT = os.path.dirname(sys.executable)
else:
    PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

LOG_FILE = os.path.join(PROJECT_ROOT, "yt_log.json")
QUOTES_FILE = os.path.join(PROJECT_ROOT, "quotes.txt")

DEFAULT_QUOTES = [
    "The only way to do great work is to love what you do. - Steve Jobs",
    "First, solve the problem. Then, write the code. - John Johnson",
    "Discipline is choosing between what you want now and what you want most. - Abraham Lincoln"
]

def load_log():
    if not os.path.exists(LOG_FILE):
        return {}
    try:
        with open(LOG_FILE, "r") as f:
            content = f.read().strip()
            if not content:
                return {}
            return json.loads(content)
    except (json.JSONDecodeError, IOError):
        return {}

def save_log(data):
    try:
        with open(LOG_FILE, "w") as f:
            json.dump(data, f, indent=4)
    except IOError as e:
        pass # Suppress print to avoid UI glitches

def get_random_quote():
    if not os.path.exists(QUOTES_FILE):
        with open(QUOTES_FILE, "w") as f:
            for q in DEFAULT_QUOTES:
                f.write(q + "\n")
        quotes = DEFAULT_QUOTES
    else:
        with open(QUOTES_FILE, "r") as f:
            quotes = [line.strip() for line in f.readlines() if line.strip()]
        if not quotes:
            quotes = DEFAULT_QUOTES

    selected = random.choice(quotes)
    if " - " in selected:
        text, author = selected.rsplit(" - ", 1)
        return text.strip(), author.strip()
    return selected, "Unknown"

def get_week_string(start_date):
    end_date = start_date + timedelta(days=6)
    return f"Week_{start_date.isoformat()}_to_{end_date.isoformat()}"

def perform_weekly_maintenance(log_data, current_date_str):
    today_dt = datetime.fromisoformat(current_date_str).date()
    if today_dt.weekday() != 0:
        return log_data

    last_monday = today_dt - timedelta(days=7)
    last_sunday = today_dt - timedelta(days=1)
    week_key = get_week_string(last_monday)
    
    if week_key in log_data:
        return log_data

    total_seconds_week = 0
    keys_to_delete = []
    current_day = last_monday

    while current_day <= last_sunday:
        day_str = current_day.isoformat()
        if day_str in log_data:
            total_seconds_week += log_data[day_str]
            keys_to_delete.append(day_str)
        current_day += timedelta(days=1)

    if keys_to_delete:
        average_daily_seconds = total_seconds_week // 7
        log_data[week_key] = average_daily_seconds
        for key in keys_to_delete:
            del log_data[key]
    return log_data