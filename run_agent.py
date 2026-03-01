import threading
import time
 
from app.planner import start as planner
from app.executor import start as executor
from app.updater import start as updater
 
if __name__ == "__main__":
    print("Starting AI Remediation Agent...")
 
    threading.Thread(target=planner, daemon=True).start()
    threading.Thread(target=executor, daemon=True).start()
    threading.Thread(target=updater, daemon=True).start()
 
    while True:
        time.sleep(5)

