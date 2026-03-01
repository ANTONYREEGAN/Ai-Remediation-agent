import pika
from app.core.config import RABBIT_HOST, RABBIT_PORT
 
def get_connection():
    params = pika.ConnectionParameters(
        host=RABBIT_HOST,
        port=RABBIT_PORT,
        heartbeat=600,
        blocked_connection_timeout=300
    )
    return pika.BlockingConnection(params)

