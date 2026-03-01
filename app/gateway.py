from fastapi import FastAPI, Request
import json
import pika
 
from app.core.rabbit import get_connection
 
app = FastAPI()
 
@app.post("/incident")
async def receive_incident(request: Request):
    try:
        data = await request.json()
 
        connection = get_connection()
        channel = connection.channel()
 
        channel.queue_declare(queue="incident.created", durable=True)
 
        channel.basic_publish(
            exchange="",
            routing_key="incident.created",
            body=json.dumps(data),
            properties=pika.BasicProperties(
                delivery_mode=2  # persistent
            )
        )
 
        connection.close()
 
        print("Queued incident:", data.get("sys_id"))
 
        return {"status": "queued"}
 
    except Exception as e:
        return {"error": str(e)}

