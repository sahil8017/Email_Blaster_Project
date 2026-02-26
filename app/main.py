from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
import pika
import json

# Import our database tools
from database import SessionLocal, EmailTask, Base, engine

# Create the tables when the app starts
Base.metadata.create_all(bind=engine)

app = FastAPI()

# Database Dependency (Opens and closes the DB connection safely)
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.post("/send-email")
def send_email(recipient: str, message: str, db: Session = Depends(get_db)):
    # 1. Instantly save the state as 'PENDING' in the database
    new_task = EmailTask(recipient=recipient, message=message, status="PENDING")
    db.add(new_task)
    db.commit()
    db.refresh(new_task) # This grabs the auto-generated 'id' from Postgres

    # 2. Tell RabbitMQ to process this specific task ID
    connection = pika.BlockingConnection(pika.ConnectionParameters(host='rabbitmq'))
    channel = connection.channel()
    channel.queue_declare(queue='email_queue', durable=True)

    payload = {"task_id": new_task.id} # We only send the ID to the queue!
    
    channel.basic_publish(
        exchange='',
        routing_key='email_queue',
        body=json.dumps(payload),
        properties=pika.BasicProperties(delivery_mode=2)
    )
    connection.close()

    # 3. Give the user their tracking number
    return {"status": "Accepted", "task_id": new_task.id, "state": new_task.status}

@app.get("/status/{task_id}")
def check_status(task_id: int, db: Session = Depends(get_db)):
    # 4. Allow the user to check if their email was sent yet
    task = db.query(EmailTask).filter(EmailTask.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    return {"task_id": task.id, "recipient": task.recipient, "current_state": task.status}