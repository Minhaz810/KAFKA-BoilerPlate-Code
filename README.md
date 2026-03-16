# Kafka Jargons — Everything You Need to Know

---

## Core Concepts

### Message (Event)
The actual data being sent. In your case, a log line.
```json
{ "service": "auth-service", "level": "INFO", "message": "User logged in" }
```

### Topic
A named "channel" where messages are sent. Think of it like a table in a database, or a queue name.
- Example: `logs`, `payments`, `user-events`
- Producers write to a topic. Consumers read from a topic.

### Partition
A topic is split into partitions for parallelism.
- Think of a topic as a highway, partitions as lanes.
- More partitions = more throughput (multiple consumers can read in parallel).
- Each message within a partition is ordered. Across partitions, there's no guarantee of order.

```
Topic: logs
├── Partition 0 → [msg1, msg4, msg7]
├── Partition 1 → [msg2, msg5, msg8]
└── Partition 2 → [msg3, msg6, msg9]
```

### Offset
The position of a message inside a partition. Like an index in an array.
- Kafka does NOT delete a message after it's consumed.
- The consumer remembers its offset — "I've read up to offset 42".
- If the consumer crashes, it resumes from offset 42.

```
Partition 0: [msg1(offset=0), msg2(offset=1), msg3(offset=2), ...]
```

---

## Roles

### Producer
The one who sends messages to a topic.
- In your case: the library installed on the user's side that sends logs.

### Consumer
The one who reads messages from a topic.
- In your case: your backend that receives logs and stores/processes them.

### Broker
The Kafka server. It receives messages from producers and serves them to consumers.
- Stores messages on disk.
- A Kafka cluster can have multiple brokers.

### Controller
The "manager" of the cluster.
- Tracks which broker is responsible for which partition.
- Reassigns partitions if a broker goes down.
- In KRaft mode, it's built into the broker itself.

### Cluster
A group of brokers working together.
- Provides fault tolerance — if one broker dies, others take over.
- In your local dev setup, your cluster has just 1 broker.

---

## Consumer Concepts

### Consumer Group
A group of consumers that together consume a topic.
- Each partition is assigned to exactly one consumer in the group.
- Enables parallel processing — multiple consumers share the load.

```
Topic: logs (3 partitions)
Consumer Group: log-processors

├── Consumer 1 → reads Partition 0
├── Consumer 2 → reads Partition 1
└── Consumer 3 → reads Partition 2
```

### Offset Commit
When a consumer finishes processing a message, it "commits" its offset.
- Tells Kafka: "I'm done with up to offset 42."
- If the consumer crashes and restarts, it picks up from the last committed offset.

---

## Storage Concepts

### Replication Factor
How many copies of each partition exist across brokers.
- `replication-factor=3` means 3 brokers each have a copy of the partition.
- If 1 broker dies, 2 others still have the data.
- In your local single-broker setup, replication factor = 1.

### Leader & Follower (Replica)
For each partition, one broker is the **leader** (handles reads/writes).
The others are **followers** (keep a copy in sync).
- If the leader dies, a follower becomes the new leader.
- Controller is responsible for this promotion.

### Retention
How long Kafka keeps messages before deleting them.
- Default: 7 days. After that, old messages are deleted regardless of whether they were consumed.
- You can also set retention by size (e.g., delete after 10GB).

---

## Networking Concepts

### Bootstrap Server
The initial address your producer/consumer uses to connect to the cluster.
- After connecting, Kafka tells the client about all other brokers.
- In your case: `localhost:9092`

### Listeners
The addresses the broker binds to internally inside the container/server.

### Advertised Listeners
The addresses the broker tells clients to use for connecting.
- This is what your producer/consumer actually uses after the initial handshake.

---

## Coordination Concepts

### ZooKeeper (Old)
An external service that used to manage Kafka cluster metadata (who is the controller, which brokers are alive, etc).
- Deprecated. Kafka no longer requires it.

### KRaft (New)
Kafka's built-in consensus mechanism — replaces ZooKeeper.
- The controller role is now handled inside Kafka itself.
- What we're using in our setup.

---

## Auth Concepts (Relevant to Your Use Case)

### SASL
Simple Authentication and Security Layer — the framework Kafka uses for authentication.

### SASL/PLAIN
Username + password sent in plaintext. Simple but insecure without TLS.

### SASL/SCRAM
Username + password but hashed and salted. More secure than PLAIN.
- Credentials stored in Kafka's metadata.
- Not suitable for millions of users.

### SASL/OAUTHBEARER
Token-based auth. Kafka calls your auth server to validate the token.
- You control all validation logic.
- No Kafka user per customer — scales to any number of users.

### TLS / SSL
Encryption layer. Ensures messages in transit are encrypted.
- SASL handles **who you are** (authentication).
- TLS handles **no one can read your data** (encryption).
- In production, you always use both together.

---

## Quick Reference Cheatsheet

| Jargon | One-liner |
|---|---|
| Message | The actual data/log being sent |
| Topic | Named channel (like a queue) |
| Partition | A topic split into parallel lanes |
| Offset | Position of a message in a partition |
| Producer | Sends messages to a topic |
| Consumer | Reads messages from a topic |
| Broker | The Kafka server |
| Controller | Cluster manager |
| Cluster | Group of brokers |
| Consumer Group | Group of consumers sharing a topic |
| Replication Factor | Number of copies of a partition |
| Leader/Follower | Primary/backup for a partition |
| Retention | How long messages are kept |
| Bootstrap Server | Initial address to connect to Kafka |
| Listeners | What the broker binds to internally |
| Advertised Listeners | What clients use to connect |
| ZooKeeper | Old cluster coordinator (deprecated) |
| KRaft | New built-in cluster coordinator |
| SASL | Auth framework |
| SASL/SCRAM | Username+password auth (hashed) |
| SASL/OAUTHBEARER | Token-based auth (your use case) |
| TLS/SSL | Encryption in transit |