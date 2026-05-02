# YT Warden

YT Warden is a strict, system-level productivity enforcer and time-tracker designed specifically for Windows and the Brave Browser. It does not rely on easily bypassable browser extensions. Instead, it interfaces directly with the browser's debugging API to monitor active tab usage and enforces a strict daily allowance by modifying the Windows system `hosts` file to sever network access to YouTube. 

Once the daily limit is reached, access is locked at the OS level until the next calendar day. 

## ⚙️ Technical Architecture & Logic

The application is built in Python and compiled as a standalone Windows executable. It operates using four core components:

* **Monitoring Engine (`brave_api.py`)**: Polls the Brave Browser Remote Debugging API (`http://127.0.0.1:9222/json`) every 5 seconds. It filters the JSON payload strictly for `type: "page"` and URLs matching `youtube.com` (excluding `music.youtube.com`) to prevent false positives from Service Workers (`sw.js`) or background extensions.
* **Network Enforcer (`hosts_manager.py`)**: Requires administrative privileges to read and write to `C:\Windows\System32\drivers\etc\hosts`. When the time allowance hits zero, it appends loopback routing for YouTube domains, effectively nullrouting the site at the system DNS level.
* **Laser Refresher**: To prevent the user from being stuck with cached pages or "dead" tabs, the program sends an HTTP request back to the Brave API to force-refresh all active YouTube tabs the exact moment a block or unblock event occurs.
* **UI & Telemetry (`ui.py` & `logger.py`)**: A static, non-scrolling CLI dashboard utilizing ANSI escape sequences (e.g., `\033[H` to return the cursor home and `\033[J` to prevent ghosting) to provide a flicker-free UI. It stores persistent time data locally in `yt_log.json` and fetches daily inspiration from `quotes.txt`.

---

## ⚠️ CRITICAL SYSTEM CONFIGURATION 

For YT Warden to function correctly, the host machine and browser must be explicitly configured. **If any of these steps are skipped, the application will either fail to track time (API OFFLINE) or fail to block access.**

### 1. Brave Browser Setup
YT Warden is hardcoded to communicate with Brave.
* **Enable Debugging Port**: Brave must launch with the debugging port open. 
  * Open the Windows Registry Editor (`regedit`).
  * Navigate to `HKEY_CLASSES_ROOT\BraveHTML\shell\open\command`.
  * Modify the `(Default)` value to append the flag before the URL parameter. Example:
    `"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe" --remote-debugging-port=9222 -- "%1"`
  * Repeat this for any pinned taskbar shortcuts (Right-click icon -> Right-click "Brave" -> Properties -> Target).
* **Disable Secure DNS (Mandatory)**: Browsers now use DNS-over-HTTPS (DoH), which completely ignores the Windows `hosts` file. 
  * Go to `brave://settings/security`.
  * Scroll down to **Use secure DNS** and toggle it **OFF**. (Select "With your current service provider"). If this is left on, YT Warden will change the `hosts` file, but YouTube will still load.

### 2. Antivirus & Firewall Exceptions (e.g., Kaspersky)
Modern antivirus software will immediately flag and block unauthorized modifications to the `hosts` file.
* Open your Antivirus settings (e.g., Kaspersky Security Settings).
* Go to **Intrusion Prevention** or **Application Control**.
* Move `YT_Warden.exe` to the **Trusted** group.
* Go to **Exclusions** and add the full path to `YT_Warden.exe`, explicitly checking the box for **"Do not monitor application activity"**.

### 3. Automated Boot Configuration (Task Scheduler)
To ensure YT Warden acts as an unavoidable background process, it must start on boot with Administrator privileges. Placing it in the standard Windows `shell:startup` folder will trigger UAC prompts every day.
* Open **Windows Task Scheduler**.
* Click **Create Task...**
* **General Tab**: Name it `YT_Warden_Autostart`. Check **"Run with highest privileges"**.
* **Triggers Tab**: Click New -> Select **"At log on"**.
* **Actions Tab**: 
  * Action: **Start a program**.
  * Program/script: Browse and select `YT_Warden.exe`.
  * **CRITICAL**: In the **"Start in (optional)"** field, you MUST paste the absolute folder path where the `.exe` resides (e.g., `C:\Path\To\YT_Warden\dist\`). If this is left blank, the app will crash instantly because it won't find `quotes.txt` or `yt_log.json`.
* **Settings Tab**: Uncheck "Stop the task if it runs longer than 3 days".

### 4. File Directory Structure
The executable requires the following files in its immediate root directory to launch properly:

```text
/YT_Warden_Directory
 │-- YT_Warden.exe
 │-- yt_log.json     (Auto-generated if missing)
 │-- quotes.txt      (Auto-generated with defaults if missing)
```
*Note: To change the daily quotes, simply edit `quotes.txt` using the format: `Quote text here - Author`.*

![YT Warden Dashboard](img/dashboard_screenshot.png)