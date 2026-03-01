import json
import pika
import time
import re
 
from app.core.rabbit import get_connection
from app.core.ssh import run_command
from app.core.guardrails import validate_command
 
 
def extract_number(output):
    try:
        match = re.search(r"\d+\.?\d*", output)
        if match:
            return float(match.group())
    except:
        pass
    return None
 
 
def evaluate_condition(condition, value=None, output=None, threshold=None):
    try:
        if "value < threshold" in condition and value is not None:
            return value < threshold
 
        if "output == active" in condition and output is not None:
            return output.strip() == "active"
 
    except:
        pass
    return False
 
 
def start():
    print("Executor started...")
 
    connection = get_connection()
    channel = connection.channel()
 
    channel.queue_declare(queue="incident.planned", durable=True)
    channel.queue_declare(queue="incident.executed", durable=True)
 
    def callback(ch, method, properties, body):
        try:
            data = json.loads(body)
 
            sys_id = data["sys_id"]
            ip = data["ip"]
            plan = data["plan"]
 
            if not isinstance(plan, dict):
                raise Exception("Invalid plan format")
 
            steps = plan.get("steps", [])
            threshold = plan.get("threshold")
            success_condition = plan.get("success_condition", "")
 
            final_output = ""
            numeric_value = None
            status = "reroute"
 
            for step in steps:
 
                command = step.get("command")
 
                if not command or not validate_command(command):
                    raise Exception("Unsafe or missing command")
 
                output, _ = run_command(ip, command)
                final_output = output
 
                numeric_value = extract_number(output)
 
                time.sleep(2)
 
            success = evaluate_condition(
                success_condition,
                value=numeric_value,
                output=final_output,
                threshold=threshold
            )
 
            if success:
                status = "resolved"
            else:
                status = "reroute"
 
            result = {
                "sys_id": sys_id,
                "status": status,
                "notes": final_output
            }
 
            channel.basic_publish(
                exchange="",
                routing_key="incident.executed",
                body=json.dumps(result),
                properties=pika.BasicProperties(delivery_mode=2)
            )
 
            print("Execution result:", result)
 
        except Exception as e:
            print("Executor error:", e)
 
        finally:
            ch.basic_ack(delivery_tag=method.delivery_tag)
 
    channel.basic_qos(prefetch_count=1)
    channel.basic_consume(queue="incident.planned", on_message_callback=callback)
    channel.start_consuming()
