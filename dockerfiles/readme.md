# Kafka Docker Setup — Environment Variables Explained

## The Big Picture

Before diving into each variable, here's what's happening:

```
Your Machine
└── Docker Container
    └── Kafka Node
        ├── Broker Role   → handles messages (port 9092)
        └── Controller Role → manages the cluster (port 9093)
```

This single node wears two hats — broker and controller. That's fine for local dev.

---

## Variables Breakdown

### `KAFKA_CFG_NODE_ID=1`
Every node in a Kafka cluster needs a unique numeric ID.
Since we have only one node, it's `1`.
In a multi-broker cluster, you'd have `1`, `2`, `3`, etc.

---

### `KAFKA_CFG_PROCESS_ROLES=broker,controller`
Tells this node what roles it should play.

| Role | Responsibility |
|---|---|
| `broker` | Receive messages from producers, serve them to consumers |
| `controller` | Manage the cluster — track partitions, handle broker failures |

In production these are usually on separate nodes. Here, one node does both.

---

### `KAFKA_CFG_CONTROLLER_QUORUM_VOTERS=1@kafka:9093`
Defines who gets to vote in controller elections.
Format: `nodeId@hostname:port`

- `1` → node ID
- `kafka` → the container's hostname (Docker sets this automatically from the service name)
- `9093` → the controller port

Since we have 1 node, only node 1 votes. There's no election — it's always node 1.

> **Why elections?** In a multi-node cluster, if the controller dies, the remaining nodes
> vote to elect a new one. Quorum means majority — with 3 nodes, 2 must agree.

---

### `KAFKA_CFG_LISTENERS=PLAINTEXT://:9092,CONTROLLER://:9093`
The ports this broker **actually binds to** inside the container.

```
Container (internal)
├── :9092  → listens for producers and consumers  (PLAINTEXT)
└── :9093  → listens for controller traffic        (CONTROLLER)
```

Think of this as: *"What doors does Kafka open inside the container?"*

---

### `KAFKA_CFG_ADVERTISED_LISTENERS=PLAINTEXT://localhost:9092`
The address Kafka **tells clients to use** after they first connect.

```
Producer → connects to localhost:9092
         ← Kafka replies: "use localhost:9092 to talk to me"
Producer → sends messages to localhost:9092
```

> **Why is this separate from LISTENERS?**
> LISTENERS is internal (inside Docker). ADVERTISED_LISTENERS is external (what your
> code on your machine uses). They can differ — e.g., inside Docker the host is `kafka`,
> but outside Docker your code uses `localhost`.

---

### `KAFKA_CFG_LISTENER_SECURITY_PROTOCOL_MAP=PLAINTEXT:PLAINTEXT,CONTROLLER:PLAINTEXT`
Maps each listener name to a security protocol.

| Listener Name | Protocol | Meaning |
|---|---|---|
| `PLAINTEXT` | `PLAINTEXT` | No auth, no encryption |
| `CONTROLLER` | `PLAINTEXT` | No auth, no encryption |

Later, when we add SASL auth, this will change to:
```
PLAINTEXT:SASL_PLAINTEXT
```
meaning: *"use SASL authentication on this listener"*.

---

### `KAFKA_CFG_CONTROLLER_LISTENER_NAMES=CONTROLLER`
Explicitly tells Kafka: *"the listener named CONTROLLER is reserved for
cluster coordination traffic — don't mix it with producer/consumer traffic."*

---

### `KAFKA_CFG_AUTO_CREATE_TOPICS_ENABLE=true`
When a producer sends to a topic that doesn't exist yet, Kafka creates it automatically.

- `true` → great for local dev (no manual topic creation needed)
- `false` → recommended for production (you control exactly what topics exist)

In production you'd create topics explicitly with a specific number of partitions
and replication factor, rather than letting Kafka guess.

---

## How It All Fits Together

```
Your Producer Code          Docker Container
(localhost:9092)            (kafka-broker)
       |                          |
       |  1. connect to           |
       |     localhost:9092 ----> |  ADVERTISED_LISTENERS routes to
       |                          |  LISTENERS :9092
       |                          |
       |  2. Kafka replies:       |
       |     "here are all     <--|
       |      the brokers"        |
       |                          |
       |  3. send messages -----> |  Broker stores in topic/partition
       |                          |
       |                          |  Controller watches everything
       |                          |  on port 9093 (internally)
```

---

## What Changes When We Add Auth

Right now everything is `PLAINTEXT` — no auth, no encryption. When we add SASL:

```
# This line will change from:
KAFKA_CFG_LISTENER_SECURITY_PROTOCOL_MAP=PLAINTEXT:PLAINTEXT

# To:
KAFKA_CFG_LISTENER_SECURITY_PROTOCOL_MAP=PLAINTEXT:SASL_PLAINTEXT

# And we'll add new variables like:
KAFKA_CFG_SASL_MECHANISM_INTER_BROKER_PROTOCOL=...
KAFKA_CFG_SASL_ENABLED_MECHANISMS=...
```

But that's for later. For now, get this running first.