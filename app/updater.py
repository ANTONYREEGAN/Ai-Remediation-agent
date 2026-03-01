import json
import pika
import requests
 
from app.core.rabbit import get_connection
from app.core.config import *
 
def start():
    print("Updater started...")
 
    connection = get_connection()
    channel = connection.channel()
 
    channel.queue_declare(queue="incident.executed", durable=True)
 
    def callback(ch, method, properties, body):
        try:
            data = json.loads(body)
 
            sys_id = data["sys_id"]
            status = data["status"]
            notes = data["notes"]
 
            if status == "resolved":
                state = RESOLVED_STATE
            else:
                state = INPROGRESS_STATE
 
            payload = {
                "state": state,
                "work_notes": notes
            }
 
            if status == "reroute":
                payload["assignment_group"] = ESCALATION_GROUP
 
            requests.patch(
                f"{SERVICENOW_URL}/api/now/table/incident/{sys_id}",
                auth=(SERVICENOW_USER, SERVICENOW_PASS),
                json=payload
            )
 
            print("Updated incident", sys_id)
 
        except Exception as e:
            print("Updater error:", e)
 
        finally:
            ch.basic_ack(delivery_tag=method.delivery_tag)
 
    channel.basic_qos(prefetch_count=1)
    channel.basic_consume(queue="incident.executed", on_message_callback=callback)
 
    channel.start_consuming()

