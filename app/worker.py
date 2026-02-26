import pika
import json
import time
from database import SessionLocal, EmailTask

def process_email_task(task_id):
    db = SessionLocal()
    try:
        # 1. Look up the task in the database
        task = db.query(EmailTask).filter(EmailTask.id == task_id).first()
        
        if not task:
            print(f" [Worker] ERROR: Task {task_id} not found in database.")
            return

        print(f" [Worker] Found Task {task_id}. Current status: {task.status}")
        
        # 2. Update state to PROCESSING (Optional but great for real-time tracking)
        task.status = "PROCESSING"
        db.commit()
        print(f" [Worker] Sending email to {task.recipient}...")

        # 3. Simulate the "Heavy Lifting" (e.g., calling an external email API, banking API)
        time.sleep(10) 

        # 4. Update state to COMPLETED
        task.status = "COMPLETED"
        db.commit()
        print(f" [Worker] ✅ Task {task_id} COMPLETED. Email sent.")

    except Exception as e:
        print(f" [Worker] ❌ Failed to process Task {task_id}: {e}")
        db.rollback()
        # In a real app, you might set task.status = "FAILED" here
    finally:
        db.close()

def on_message_received(ch, method, properties, body):
    data = json.loads(body)
    task_id = data.get("task_id")
    
    print(f" [Worker] Received RabbitMQ event for Task ID: {task_id}")
    
    # Execute the database state change
    process_email_task(task_id)
    
    # Acknowledge the message so RabbitMQ removes it from the queue
    ch.basic_ack(delivery_tag=method.delivery_tag)

# Connect to RabbitMQ with a simple retry loop for startup
def connect_to_rabbitmq():
    while True:
        try:
            return pika.BlockingConnection(pika.ConnectionParameters(host='rabbitmq'))
        except pika.exceptions.AMQPConnectionError:
            print(" [Worker] Waiting for RabbitMQ...")
            time.sleep(2)

connection = connect_to_rabbitmq()
channel = connection.channel()

channel.queue_declare(queue='email_queue', durable=True)
channel.basic_qos(prefetch_count=1) # One task at a time per worker
channel.basic_consume(queue='email_queue', on_message_callback=on_message_received)

print(' [*] Email Worker started. Waiting for tasks...')
channel.start_consuming()