#!/usr/bin/env python3
import json
import time
import logging
from datetime import datetime
from paho.mqtt import client as mqtt_client
from models import save_ping_pong
from decouple import config

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

MQTT_HOST = config('MQTT_HOST', default='localhost')
MQTT_PORT = config('MQTT_PORT', default=1883, cast=int)
MQTT_USER = config('MQTT_USER', default='pi_pub')
MQTT_PASS = config('MQTT_PASS', default='change_me')

PING_TOPIC = "device/+/ping"

ping_timestamps = {}

class MQTTConsumer:
    def __init__(self):
        self.client = mqtt_client.Client()
        self.setup_client()
        
    def setup_client(self):
        self.client.username_pw_set(MQTT_USER, MQTT_PASS)

        self.client.on_connect      = self.on_connect
        self.client.on_message      = self.on_message
        self.client.on_disconnect   = self.on_disconnect
        
    def on_connect(self, client, userdata, flags, rc):
        if rc != 0:
            logger.error(f"Failed to connect to MQTT broker. Return code: {rc}")
            return

        logger.info("Connected to MQTT broker successfully")
        self.subscribe_topics()
            
    def on_disconnect(self, client, userdata, rc):
        logger.warning(f"Disconnected from MQTT broker. Return code: {rc}")
        
    def subscribe_topics(self):
        topics = [
            (PING_TOPIC, 1),      # QoS level 1
        ]
        
        for topic, qos in topics:
            self.client.subscribe(topic, qos)
            logger.info(f"Subscribed to topic: {topic} with QoS {qos}")
            
    def on_message(self, client, userdata, msg):
        try:
            topic = msg.topic
            payload = msg.payload.decode('utf-8')
            timestamp = datetime.utcnow()
            
            logger.info(f"Received message on topic '{topic}': {payload}")
            
            topic_parts = topic.split('/')
            if len(topic_parts) >= 2:
                device_id = topic_parts[1]
                
                if '/ping' in topic:
                    self.handle_ping(device_id, payload, timestamp)
                else:
                    logger.warning(f"Unknown topic pattern: {topic}")
            else:
                logger.warning(f"Invalid topic format: {topic}")
                
        except Exception as e:
            logger.error(f"Error processing message: {e}")
            
    def handle_ping(self, device_id, payload, timestamp):
        try:
            data = json.loads(payload) if payload.startswith('{') else {'message': payload}
            
            latency_ms = 10
            save_ping_pong(device_id, 'pong', latency_ms)
            
        except Exception as e:
            logger.error(f"Error handling pong from {device_id}: {e}")


    def connect(self):
        try:
            logger.info(f"Connecting to MQTT broker at {MQTT_HOST}:{MQTT_PORT}")
            self.client.connect(MQTT_HOST, MQTT_PORT, 60)
            return True
        except Exception as e:
            logger.error(f"Failed to connect to MQTT broker: {e}")
            return False
            
    def start(self):
        if not self.connect():
            logger.error("Failed to start MQTT consumer")
            return

        try:
            logger.info("Starting MQTT consumer...")
            self.client.loop_forever()
        except KeyboardInterrupt:
            logger.info("Shutting down MQTT consumer...")
            self.client.disconnect()

def main():
    logger.info("Starting Ping-Pong MQTT Consumer Service")
    
    consumer = MQTTConsumer()
    consumer.start()

if __name__ == "__main__":
    main()
