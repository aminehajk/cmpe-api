from confluent_kafka import Consumer, KafkaError
import sys

if len(sys.argv) != 2:
    print("Usage: python script.py <topic_name>")
    sys.exit(1)

topic = sys.argv[1]
conf = {
    'bootstrap.servers': 'localhost:9092',
    'group.id': 'mygroup',
    'auto.offset.reset': 'earliest',
    'enable.auto.commit': False,
}
consumer = Consumer(conf)
consumer.subscribe([topic])

try:
    while True:
        msg = consumer.poll(timeout=0.1)
        if msg is None:
            continue
        if msg.error():
            if msg.error().code() == KafkaError._PARTITION_EOF:
                continue
            else:
                print(msg.error())
                break

        print(f'Received message: {msg.value().decode("utf-8")}')
        consumer.commit(asynchronous=True)
except KeyboardInterrupt:
    pass
finally:
    consumer.close()