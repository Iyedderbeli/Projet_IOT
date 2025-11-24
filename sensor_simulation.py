import time
import random
import json
import paho.mqtt.client as mqtt

# === CONFIGURE THESE TWO ===
UBIDOTS_TOKEN = "BBUS-VeqSB102zyWK7I7yMXnGiKbSuKtlJ9"    # paste your real token from Ubidots
DEVICE_LABEL = "virtual-sensor"          # must be exactly your device label

BROKER = "industrial.api.ubidots.com"
PORT = 1883  # for this demo we keep it simple (no TLS)

TOPIC_PUBLISH = f"/v2.0/devices/{DEVICE_LABEL}"
TOPIC_SUBSCRIBE = f"/v2.0/devices/{DEVICE_LABEL}/led_status/lv"


def on_connect(client, userdata, flags, rc):
    print("Connected with result code", rc)
    client.subscribe(TOPIC_SUBSCRIBE)
    print("Subscribed to", TOPIC_SUBSCRIBE)


def on_message(client, userdata, msg):
    try:
        payload = msg.payload.decode()
        print(f"[DOWNLINK] Topic: {msg.topic} Payload: {payload}")
    except Exception as e:
        print("Error decoding message:", e)


client = mqtt.Client()
client.username_pw_set(UBIDOTS_TOKEN, UBIDOTS_TOKEN)
client.on_connect = on_connect
client.on_message = on_message

client.connect(BROKER, PORT, 60)
client.loop_start()

try:
    while True:
        temperature = round(random.uniform(20, 30), 2)
        humidity = round(random.uniform(40, 60), 2)

        payload = {
            "temperature": {"value": temperature},
            "humidity": {"value": humidity}
        }

        result = client.publish(TOPIC_PUBLISH, json.dumps(payload))
        status = result[0]
        if status == 0:
            print(f"[UPLINK] Sent: {payload}")
        else:
            print("Failed to send message")

        time.sleep(5)

except KeyboardInterrupt:
    print("Stopping...")
finally:
    client.loop_stop()
    client.disconnect()
