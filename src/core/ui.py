# src/core/ui.py
import os
import sys
import textwrap
import ctypes

THEMES = ['\033[96m', '\033[95m', '\033[92m', '\033[94m', '\033[93m']
C_RED = '\033[91m'
C_GRAY = '\033[90m'
C_WHITE = '\033[97m'
C_RESET = '\033[0m'

BIG_NUMS = {
    '0': ["███", "█ █", "█ █", "█ █", "███"],
    '1': [" █ ", "██ ", " █ ", " █ ", "███"],
    '2': ["███", "  █", "███", "█  ", "███"],
    '3': ["███", "  █", "███", "  █", "███"],
    '4': ["█ █", "█ █", "███", "  █", "  █"],
    '5': ["███", "█  ", "███", "  █", "███"],
    '6': ["███", "█  ", "███", "█ █", "███"],
    '7': ["███", "  █", "  █", "  █", "  █"],
    '8': ["███", "█ █", "███", "█ █", "███"],
    '9': ["███", "█ █", "███", "  █", "███"],
    ':': ["   ", " █ ", "   ", " █ ", "   "]
}

def setup_console():
    os.system("") 
    ctypes.windll.kernel32.SetConsoleTitleW("YT Warden - Monitoring Mode") 
    os.system("mode con cols=56 lines=30")
    sys.stdout.write('\033[?25l')

def format_big_time(time_str):
    lines = ["", "", "", "", ""]
    for char in time_str:
        if char in BIG_NUMS:
            for i in range(5): lines[i] += BIG_NUMS[char][i] + " "
    return lines

def render_dashboard(time_left_secs, max_time_secs, active_tabs, is_blocked, theme_color, quote_tuple, status_msg=""):
    # Move cursor to top-left (HOME)
    sys.stdout.write('\033[H')
    
    state_color = theme_color
    if is_blocked:
        state_str, state_color = "LOCKED", C_RED
    elif active_tabs > 0:
        state_str, state_color = f"ACTIVE ({active_tabs} tabs)", '\033[93m'
    elif active_tabs == -1:
        state_str, state_color = "API OFFLINE", C_GRAY
    else:
        state_str = "IDLE (Focus Mode)"

    m, s = divmod(max(0, time_left_secs), 60)
    h, m = divmod(m, 60)
    time_str = f"{int(h):02}:{int(m):02}:{int(s):02}"
    
    orig_h, orig_m = divmod(max_time_secs // 60, 60)
    orig_str = f"{int(orig_h):02}h {int(orig_m):02}m"

    # --- MAIN TRACKER BOX ---
    print(f"{theme_color}╔════════════════════════════════════════════════════╗{C_RESET}")
    print(f"{theme_color}║{C_RESET}                      YT WARDEN                     {theme_color}║{C_RESET}")
    print(f"{theme_color}╠════════════════════════════════════════════════════╣{C_RESET}")
    print(f"{theme_color}║{C_RESET} Status: {state_color}{state_str.ljust(43)}{theme_color}║{C_RESET}")
    print(f"{theme_color}║{C_RESET}                                                    {theme_color}║{C_RESET}")
    
    # Perfectly centered big numbers
    for line in format_big_time(time_str):
        print(f"{theme_color}║{C_RESET}          {C_RED}{line}{C_RESET}          {theme_color}║{C_RESET}")
        
    print(f"{theme_color}║{C_RESET}                                                    {theme_color}║{C_RESET}")
    print(f"{theme_color}╚════════════════════════════════════════════════════╝{C_RESET}")
    
    print(" " * 56) # Cleanup/separator line
    
    # --- QUOTE OF THE DAY BOX ---
    print(f"{theme_color}╔════════════════════════════════════════════════════╗{C_RESET}")
    print(f"{theme_color}║ Quote of the day:{' ' * 34}║{C_RESET}")
    q_text, q_author = quote_tuple
    for w_line in textwrap.wrap(q_text, width=50):
        print(f"{theme_color}║ {C_WHITE}{w_line.ljust(50)} {theme_color}║{C_RESET}")
    print(f"{theme_color}║ {C_WHITE}{('- ' + q_author).rjust(50)} {theme_color}║{C_RESET}")
    print(f"{theme_color}╚════════════════════════════════════════════════════╝{C_RESET}")

    # --- SYSTEM STATUS LOG ---
    if status_msg:
        print(f"  {theme_color}> {C_WHITE}{status_msg.ljust(50)}{C_RESET}")
    else:
        print(" " * 56)

    # --- FOOTER ---
    print(f"  {C_GRAY}Daily Allowance: {orig_str}{C_RESET}")
    print(f"  {C_GRAY}Press Ctrl+C to terminate{C_RESET}")

    # FINAL FIX: Clear everything from the cursor down to the end of the window.
    # This wipes away "ghost" text if the window was resized or moved.
    sys.stdout.write('\033[J')
    sys.stdout.flush()