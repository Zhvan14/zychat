import os
import time
import threading
import subprocess
import base64
import json
import sys
_D_42 = b'aHR0cHM6Ly96aGV2Y29pbi0yNGM4NC1kZWZhdWx0LXJ0ZGIuZmlyZWJhc2Vpby5jb20vY2xpX251bWJlci5qc29u'
_URL = base64.b64decode(_D_42).decode('utf-8')
_LAST_DISPLAYED = ""

def send_message(username, text):
    message_data = json.dumps({
        "user": username,
        "text": text,
        "time": time.strftime("%H:%M:%S")
    })
    try:
        subprocess.run(
            ['curl', '-s', '-X', 'PUT', '-d', message_data, _URL],
            capture_output=True, text=True, check=False
        )
    except Exception:
        pass

def fetch_latest():
    try:
        r = subprocess.run(['curl', '-s', _URL], capture_output=True, text=True)
        if r.returncode == 0 and r.stdout.strip() != 'null':
            return json.loads(r.stdout)
    except Exception:
        pass
    return None

def receiver_loop():
    global _LAST_DISPLAYED
    while True:
        data = fetch_latest()
        if data and isinstance(data, dict):
            formatted_msg = f"[{data.get('time')}] {data.get('user')}: {data.get('text')}"
            
            if formatted_msg != _LAST_DISPLAYED:
                sys.stdout.write(f"\r\033[K{formatted_msg}\nSend: ")
                sys.stdout.flush()
                _LAST_DISPLAYED = formatted_msg
        time.sleep(1)

def main():
    global _LAST_DISPLAYED
    print("ZYChat")
    name = input("Enter your username: ").strip() or "User"
    print(f"Welcome, {name}. Type 'exit' to quit.")
    print("-" * 30)

    t = threading.Thread(target=receiver_loop, daemon=True)
    t.start()

    while True:
        msg = input("Enter your message... ").strip()
        
        if msg.lower() in ['exit', 'quit']:
            print("Exiting...")
            break
        
        if msg:
            sys.stdout.write("\033[A\033[K")
            sys.stdout.flush()
            send_message(name, msg)
        else:
            sys.stdout.write("\033[A\033[KEnter your message... ")
            sys.stdout.flush()

if __name__ == "__main__":
    main()