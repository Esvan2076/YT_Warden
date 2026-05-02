import sys
import os
import ctypes
from datetime import date
from system.network import is_admin
from core.tracker import main_loop
from core.logger import load_log, save_log

if __name__ == "__main__":
    if not is_admin():
        script_path = os.path.abspath(sys.argv[0])
        ctypes.windll.shell32.ShellExecuteW(None, "runas", sys.executable, f'"{script_path}"', None, 1)
        sys.exit()

    try:
        main_loop()
    except KeyboardInterrupt:
        print("\n\nUser terminated. Saving progress...")
        final_log = load_log()
        final_log[date.today().isoformat()] = final_log.get(date.today().isoformat(), 0)
        save_log(final_log)
        sys.exit(0)