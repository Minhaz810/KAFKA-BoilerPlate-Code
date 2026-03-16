from confluent_kafka import Consumer

consumer = Consumer({
    "bootstrap.servers": "localhost:9092",
    "group.id": "log-group",
    "auto.offset.reset": "earliest"
})

consumer.subscribe(["logs"])

while True:
    msg = consumer.poll(1)

    if msg is None:
        continue
    if msg.error():
        print(f"Error is {msg.error}")
    
    print(f"Received: {msg.value().decode('utf-8')}")