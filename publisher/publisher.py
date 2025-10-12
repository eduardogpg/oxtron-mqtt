#!/usr/bin/env python3
import json
import time
import logging
import threading

from datetime import datetime
from paho.mqtt import client as mqtt_client

from decouple import config
from dotenv import load_dotenv

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

load_dotenv()

MQTT_HOST = config('MQTT_HOST', default='localhost')
MQTT_PORT = config('MQTT_PORT', default=1883, cast=int)
MQTT_USER = config('MQTT_USER', default='root')
MQTT_PASS = config('MQTT_PASS', default='password')

DEVICE_ID = "raspberry_pi_001"
PING_TOPIC = f"device/{DEVICE_ID}/ping"

class RaspberryPublisher:
    def __init__(self):
        self.client = mqtt_client.Client()
        self.setup_client()

        self.running = True
        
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
            
    def on_disconnect(self, client, userdata, rc):
        logger.warning(f"Disconnected from MQTT broker. Return code: {rc}")
        
    def on_message(self, client, userdata, msg):
        try:
            topic = msg.topic
            payload = msg.payload.decode('utf-8')
            
            logger.info(f"Received message on topic '{topic}': {payload}")
                
        except Exception as e:
            logger.error(f"Error processing received message: {e}")
            
    def send_ping(self):
        try:
            ping_data = {
                'timestamp': datetime.utcnow().isoformat(),
                'device_id': DEVICE_ID,
                'message': 'ping'
            }
            
            payload = json.dumps(ping_data)
            self.client.publish(PING_TOPIC, payload, qos=1)
            logger.info(f"Sent ping to server")
            
        except Exception as e:
            logger.error(f"Error sending ping: {e}")
            
    def ping_loop(self):
        while self.running:
            try:
                self.send_ping()
                time.sleep(60)
                
            except Exception as e:
                logger.error(f"Error in ping loop: {e}")
                time.sleep(5)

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
            logger.error("Failed to start Raspberry Pi client")
            return

        try:
            logger.info("Starting Raspberry Pi Publisher...")

            ping_thread = threading.Thread(target=self.ping_loop, daemon=True)
            ping_thread.start()

            self.client.loop_forever()
            
        except KeyboardInterrupt:
            logger.info("Shutting down Raspberry Pi client...")
            self.running = False
            self.client.disconnect()

def main():
    logger.info("Starting Raspberry Pi Publisher")
    
    logger.info(f"Device ID: {DEVICE_ID}")
    logger.info(f"MQTT Host: {MQTT_HOST}:{MQTT_PORT}")
    logger.info(f"MQTT User: {MQTT_USER}")
    logger.info(f"Ping interval: 60 seconds")
    
    client = RaspberryPublisher()
    client.start()

if __name__ == "__main__":
    main()
