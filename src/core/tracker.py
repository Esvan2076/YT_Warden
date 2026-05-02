import time
import random
from datetime import date
from core.logger import load_log, save_log, perform_weekly_maintenance, get_random_quote
from system.hosts_manager import get_state, toggle_youtube
from browser.brave_api import get_active_youtube_tabs, laser_refresh
import core.ui as ui

MAX_TIME_SECONDS = 65 * 60
CHECK_INTERVAL = 5
SAVE_INTERVAL = 15

def execute_toggle_and_refresh(is_blocked, theme_color, quote_tuple, current_time_left):
    if toggle_youtube(is_currently_blocked=is_blocked):
        # FIX: Pass the actual remaining time instead of a hardcoded 0
        ui.render_dashboard(current_time_left, MAX_TIME_SECONDS, 0, True, theme_color, quote_tuple)
        time.sleep(5)
        laser_refresh()
        return not is_blocked
    return is_blocked

def main_loop():
    ui.setup_console()
    
    session_theme = random.choice(ui.THEMES)
    session_quote = get_random_quote()
    
    log_data = load_log()
    today_str = date.today().isoformat()
    
    if today_str not in log_data:
        log_data[today_str] = 0
        log_data = perform_weekly_maintenance(log_data, today_str)
        save_log(log_data)
        
    time_spent = log_data.get(today_str, 0)
    is_blocked = get_state()
    time_left = MAX_TIME_SECONDS - time_spent

    # Unblock at startup if we have time left but the hosts file is still locked
    if time_left > 0 and is_blocked:
        is_blocked = execute_toggle_and_refresh(is_blocked, session_theme, session_quote, time_left)

    ticks = 0
    active_tabs = 0
    
    while True:
        current_date_str = date.today().isoformat()
        if current_date_str != today_str:
            log_data[today_str] = time_spent
            log_data = perform_weekly_maintenance(log_data, current_date_str)
            save_log(log_data)
            today_str = current_date_str
            if today_str not in log_data: log_data[today_str] = 0
            time_spent = 0
            time_left = MAX_TIME_SECONDS
            if is_blocked: 
                is_blocked = execute_toggle_and_refresh(is_blocked, session_theme, session_quote, time_left)
            
        time_left = MAX_TIME_SECONDS - time_spent
        
        if time_left <= 0 and not is_blocked:
            is_blocked = execute_toggle_and_refresh(is_blocked, session_theme, session_quote, time_left)
                
        if not is_blocked:
            active_tabs = get_active_youtube_tabs()
            if active_tabs > 0:
                time_spent += CHECK_INTERVAL
        
        ui.render_dashboard(time_left, MAX_TIME_SECONDS, active_tabs, is_blocked, session_theme, session_quote)

        ticks += 1
        if ticks % (SAVE_INTERVAL // CHECK_INTERVAL) == 0:
            log_data[today_str] = time_spent
            save_log(log_data)

        time.sleep(CHECK_INTERVAL)