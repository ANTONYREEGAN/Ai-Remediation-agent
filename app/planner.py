import json
import pika
 
from app.core.rabbit import get_connection
from app.core.llm import generate_plan
from app.core.utils import extract_ip
 
 
def start():
    print("Planner started...")
 
    connection = get_connection()
    channel = connection.channel()
 
    channel.queue_declare(queue="incident.created", durable=True)
    channel.queue_declare(queue="incident.planned", durable=True)
 
    def callback(ch, method, properties, body):
        try:
            data = json.loads(body)
 
            sys_id = data["sys_id"]
            description = data.get("description", "")
            short_description = data.get("short_description", "")
 
            combined = f"{short_description} {description}"
            ip = extract_ip(combined)
 
            if not ip:
                print("No IP found")
                ch.basic_ack(delivery_tag=method.delivery_tag)
                return
 
            raw_plan = generate_plan(combined)
            print("****************************")
            print(raw_plan)
 
            # 🔥 Normalize LLM output
 
            if isinstance(raw_plan, str):
                try:
                    raw_plan = json.loads(raw_plan)
                except:
                    raw_plan = {"intent": "manual"}
 
            if isinstance(raw_plan, list):
                if len(raw_plan) > 0 and isinstance(raw_plan[0], dict):
                    plan = raw_plan[0]
                else:
                    plan = {"intent": "manual"}
            elif isinstance(raw_plan, dict):
                plan = raw_plan
            else:
                plan = {"intent": "manual"}
 
            payload = {
                "sys_id": sys_id,
                "ip": ip,
                "plan": plan
            }
 
            channel.basic_publish(
                exchange="",
                routing_key="incident.planned",
                body=json.dumps(payload),
                properties=pika.BasicProperties(delivery_mode=2)
            )
 
            print("Plan generated for", sys_id)
 
        except Exception as e:
            print("Planner error:", e)
 
        finally:
            ch.basic_ack(delivery_tag=method.delivery_tag)
 
    channel.basic_qos(prefetch_count=1)
    channel.basic_consume(queue="incident.created", on_message_callback=callback)
    channel.start_consuming()
