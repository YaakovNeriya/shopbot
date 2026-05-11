import threading
import logging
import queue
from typing import Dict, List, Any
from dataclasses import asdict
from automation.runner import run_automation
from domain.models import SelectionPolicy

# תור ללוגים
log_queues: Dict[str, queue.Queue] = {}
# מילון חדש לשמירת תוצאות המוצרים שנאספו
results_store: Dict[str, List[Dict[str, Any]]] = {}

class SSELogHandler(logging.Handler):
    def emit(self, record):
        msg = self.format(record)
        for req_id, q in log_queues.items():
            if req_id in msg:
                q.put(msg)

sse_handler = SSELogHandler()
sse_handler.setFormatter(logging.Formatter('%(asctime)s - %(message)s'))
logging.getLogger().addHandler(sse_handler)

def start_automation_background(request_id: str, search_query: str, headless: bool = True, max_price: float = None):
    log_queues[request_id] = queue.Queue()
    results_store[request_id] = [] 

    def run():
        try:
            products = run_automation(
                request_id=request_id, 
                search_query=search_query, 
                policy=SelectionPolicy.CHEAPEST, 
                headless=headless,
                max_price=max_price
            )
            
            results_store[request_id] = [asdict(p) for p in products]
            log_queues[request_id].put("DONE")
            
        except Exception as e:
            log_queues[request_id].put(f"ERROR: {str(e)}")
            log_queues[request_id].put("DONE")

    thread = threading.Thread(target=run)
    thread.start()