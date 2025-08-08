import Adafruit_DHT
import time
import json
import datetime
import socket
import paho.mqtt.client as mqtt

BROKER = "127.0.0.1"
PORT   = 1883
USERNAME = ""
PASSWORD = ""
USE_TLS  = False
QOS = 1

SENSOR = Adafruit_DHT.DHT11
PIN = 4

DEVICE_ID = socket.gethostname() or "pi-unknown"
TOPIC = "sensors/dht11/{}".format(DEVICE_ID)
STATUS_TOPIC = "{}/status".format(TOPIC)

client = mqtt.Client(client_id=DEVICE_ID, clean_session=True)
client.username_pw_set(USERNAME, PASSWORD)
client.will_set(STATUS_TOPIC, payload="offline", qos=1, retain=True)

if USE_TLS:
    client.tls_set()

def on_connect(c, u, flags, rc):
    print("Connected to MQTT with result code {}".format(rc))
    c.publish(STATUS_TOPIC, "online", qos=1, retain=True)

client.on_connect = on_connect

def now_iso():
    return datetime.datetime.utcnow().isoformat() + "Z"

def main():
    client.connect(BROKER, PORT, keepalive=60)
    client.loop_start()
    try:
        while True:
            humidity, temperature = Adafruit_DHT.read_retry(SENSOR, PIN)
            ts = now_iso()
            if humidity is not None and temperature is not None:
                payload = {
                    "device_id": DEVICE_ID,
                    "temperature_c": float(temperature),
                    "humidity_pct": float(humidity),
                    "ts_iso": ts
                }
                client.publish(TOPIC, json.dumps(payload), qos=QOS, retain=False)
                print("MQTT -> {} {}".format(TOPIC, payload))
            else:
                print("Sensor read failed at {}".format(ts))
            time.sleep(2)
    except KeyboardInterrupt:
        pass
    finally:
        client.publish(STATUS_TOPIC, "offline", qos=1, retain=True)
        client.loop_stop()
        client.disconnect()

if __name__ == "__main__":
    main()

