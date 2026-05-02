import requests

def get_active_youtube_tabs():
    try:
        response = requests.get("http://127.0.0.1:9222/json", timeout=2)
        if response.status_code == 200:
            tabs = response.json()
            
            yt_tabs = [
                t for t in tabs 
                if t.get('type') == 'page' 
                and "youtube.com" in t.get('url', '') 
                and "music.youtube.com" not in t.get('url', '')
            ]
            return len(yt_tabs)
    except:
        return -1
    return 0

def laser_refresh():
    """Refreshes YouTube tabs and returns a status message."""
    try:
        response = requests.get("http://127.0.0.1:9222/json", timeout=2)
        if response.status_code == 200:
            tabs = response.json()
            refreshed_count = 0
            for tab in tabs:
                url = tab.get('url', '')
                if "youtube.com" in url and "music.youtube.com" not in url:
                    id = tab.get('id')
                    requests.get(f"http://127.0.0.1:9222/json/activate/{id}", timeout=1)
                    refreshed_count += 1
            return f"Successfully refreshed {refreshed_count} YouTube tabs."
    except:
        return "Error: Could not connect to Brave API during refresh."
    return "No YouTube tabs found to refresh."