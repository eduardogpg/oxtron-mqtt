# MQTT Ping-Pong System

A simple MQTT-based system for testing connectivity between IoT devices and a server.

## 🎯 What This Does

- **Publisher** sends "ping" messages every 60 seconds
- **Consumer** receives "ping" and save the data in a Postgresql db.
- **Database** stores all events with timestamps and latency
- **Mosquitto** MQTT broker handles message routing

## 📋 Prerequisites

- Docker & Docker Compose installed
- Python 3.9+ installed
- Two terminal windows open

---

## 🚀 Quick Start Guide

### **Step 1: Setup Environment Variables**

```bash
cd server
cp .env.example .env
```

Edit `.env` if you want to change the default passwords (optional for local testing).

### **Step 2: Start the Server (Terminal 1)**

```bash
cd server
make run
```

**What this does:**
- Starts MQTT broker (Mosquitto) on port 1883
- Starts PostgreSQL database on port 5432
- Starts the consumer service (automatically connects)

**Wait 3-5 seconds** for all services to start.

### **Step 3: Verify Everything is Running**

```bash
make status
```

You should see:
```
NAME           STATUS    PORTS
mosquitto      Up        0.0.0.0:1883->1883/tcp
mqtt_consumer  Up        
postgres       Up        0.0.0.0:5432->5432/tcp
```

### **Step 4: Start the Publisher (Terminal 2)**

Open a new terminal and run:

```bash
# Install dependencies (first time only)
python3 -m venv venv
source /venv/bin/activate/

pip install paho-mqtt

python3 publisher.py
```

**What you'll see:**
```
INFO - Starting Raspberry Pi Ping-Pong Client
INFO - Device ID: raspberry_pi_001
INFO - Connected to MQTT broker successfully
INFO - Sent ping to server
```

This will send a ping **every 60 seconds** and show the response time.

---

## 📊 Monitoring Your System

### **Watch Consumer Logs (Terminal 1)**

```bash
make logs
```

**You'll see:**
```
INFO - Received message on topic 'device/raspberry_pi_001/ping'
INFO - Sent pong response to device raspberry_pi_001
INFO - Received pong from raspberry_pi_001, latency: 75.23ms
```

Press `Ctrl+C` to stop watching logs.

### **Check Database**

```bash
make db-query
```

**Example output:**
```
    device_id     | message_type | latency_ms |      timestamp          
------------------+--------------+------------+-------------------------
 raspberry_pi_001 | pong         |      75.23 | 2025-10-09 03:49:35
 raspberry_pi_001 | ping         |            | 2025-10-09 03:49:35
```

### **Interactive Database Access**

```bash
make db
```

Now you can run SQL queries:
```sql
SELECT * FROM ping_pong ORDER BY timestamp DESC LIMIT 10;

SELECT message_type, COUNT(*) FROM ping_pong GROUP BY message_type;

SELECT AVG(latency_ms) as avg_latency_ms FROM ping_pong WHERE latency_ms IS NOT NULL;

-- Exit
\q
```

---

## 🔄 Common Commands

| Command | What It Does |
|---------|--------------|
| `make run` | Start all services |
| `make stop` | Stop all services |
| `make restart` | Restart all services |
| `make logs` | Watch consumer logs |
| `make status` | Check container status |
| `make db` | Open database shell |
| `make db-query` | Quick database query |

---
