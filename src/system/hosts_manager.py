import os
import stat
import time
from system.network import restart_network

HOSTS = r"C:\Windows\System32\drivers\etc\hosts"
SITES = ["youtube.com", "www.youtube.com", "m.youtube.com"]

def get_state():
    if not os.path.exists(HOSTS): 
        return False
    with open(HOSTS, "r") as f:
        content = f.read()
        return any(site in content for site in SITES)

def toggle_youtube(is_currently_blocked):
    for attempt in range(3):
        try:
            if os.path.exists(HOSTS):
                os.chmod(HOSTS, stat.S_IWRITE)

            lines_to_write = []
            if os.path.exists(HOSTS):
                with open(HOSTS, "r") as f:
                    lines_to_write = [line for line in f.readlines() if not any(site in line for site in SITES)]
            
            if not is_currently_blocked:
                for site in SITES: 
                    lines_to_write.append(f"127.0.0.1 {site}\n::1 {site}\n")
            
            with open(HOSTS, "w") as f:
                f.writelines(lines_to_write)

            restart_network()
            return True

        except PermissionError:
            print(f"Access denied to hosts file, retrying... ({attempt+1}/3)")
            time.sleep(1) 
    return False