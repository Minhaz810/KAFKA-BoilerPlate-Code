import time
import functools
import requests
from confluent_kafka import Producer

API_KEY = "your-api-key-here"

def _get_token(api_key, config):
    response = requests.post(
        "http://localhost:8000/api/v1/kafka-validation/token",
        params={"api_key": api_key}
    )
    token = response.json()["token"]
    print(f"Token fetched: {response.status_code}")
    return token, time.time() + 3600

producer = Producer({
    "bootstrap.servers": "localhost:9092",
    "security.protocol": "SASL_PLAINTEXT",
    "sasl.mechanisms": "OAUTHBEARER",
    "oauth_cb": functools.partial(_get_token, API_KEY),
})

producer.poll(5)
producer.produce("logs", b"hello with auth!")
producer.flush()
print("Message sent!")