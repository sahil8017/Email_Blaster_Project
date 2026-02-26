# 📦 Log Archiver Project

A highly reliable, asynchronous log archiving system built with **FastAPI**, **RabbitMQ**, and **PostgreSQL**.

This project provides a robust architecture for receiving log messages and storing them safely into a database without blocking the API response, ensuring high throughput and resilience even under heavy loads.

---

## 🏗 Architecture

The system is composed of four main components seamlessly orchestrated with **Docker Compose**:

1. **The API Door (FastAPI):** Receives the incoming logs from users/systems and instantly pushes them into a message queue.
2. **The Messenger (RabbitMQ):** Holds the log messages securely in a durable queue (`log_queue`) until they can be processed, acting as a shock absorber.
3. **The Background Worker (Python/SQLAlchemy):** Constantly consumes messages from RabbitMQ one-by-one and permanently writes them to the database.
4. **The Permanent Storage (PostgreSQL):** Safely stores all the archived logs.

<br>

## 🚀 Quick Start (Docker)

The absolute easiest way to get everything running is using Docker. It automatically provisions the Database, RabbitMQ, API, and Worker.

### 1. Build and Run
```bash
# First time setup or when rebuilding images
docker-compose up --build

# For subsequent runs
docker-compose up
```

### 2. Services Running
Once Docker is up, the following services are available:
- **FastAPI application:** `http://localhost:8000`
- **RabbitMQ Management Dashboard:** `http://localhost:15672`
- **PostgreSQL Database:** `localhost:5432`

<br>

## 💻 Local Setup (Without Docker)

If you prefer to run the Python components locally (e.g., for direct development without rebuilding containers):

```bash
# 1. Create a virtual environment
python -m venv venv

# 2. Activate the virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
# source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt
```
*(Note: You will still need RabbitMQ and PostgreSQL running locally or via Docker and may need to adjust connection strings in `main.py` and `database.py` if not using Docker DNS names).*

<br>

## 🔌 API Usage

### Send a Log
You can send logs to the system using the `/log` endpoint. 

**Endpoint:** `POST /log`

**Parameter:**
- `message` (string, query parameter)

**Using cURL:**
```bash
curl -X POST "http://localhost:8000/log?message=User%20logged%20in"
```

**Expected Response:**
```json
{
  "status": "Accepted", 
  "message": "Log sent to queue"
}
```

<br>

## 🗄️ Checking the Logs in the Database

To verify that the worker picked up your log from RabbitMQ and saved it to the PostgreSQL database, you can run the following commands inside the running database container:

```bash
# 1. Access the PostgreSQL container interactively
docker exec -it log_archiver_project-db-1 psql -U user -d logs_db

# 2. Run the SQL query to view saved logs
SELECT * FROM logs;

# 3. Type \q to exit the psql prompt
```

You should see an output similar to this:
```text
 id |       message
----+----------------------
  1 | User logged in
  2 | System started
```

<br>

## 🛠 Tech Stack Details

- **Framework:** [FastAPI](https://fastapi.tiangolo.com/) (Extremely fast, modern web framework)
- **Message Broker:** [RabbitMQ](https://www.rabbitmq.com/) (Handles high-volume queueing)
- **Database:** [PostgreSQL](https://www.postgresql.org/) (Robust relational DB)
- **ORM:** [SQLAlchemy](https://www.sqlalchemy.org/) (Database interactions)
- **Containerization:** [Docker & Docker Compose](https://www.docker.com/) (Isolated and easy deployment)
