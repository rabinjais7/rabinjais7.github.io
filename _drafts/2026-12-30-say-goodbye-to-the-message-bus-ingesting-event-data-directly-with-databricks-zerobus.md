---
title: "Say Goodbye to the Message Bus: Ingesting Event Data Directly with Databricks Zerobus"
date: 2026-12-30
author: "Rabindra Jaiswal"
description: "Databricks introduced Zerobus, a direct API ingestion service that streams data straight into managed Delta tables without an intermediate Kafka cluster or Spark Structured Streaming job."
categories:
  - "Databricks"
  - "Delta-lake"
  - "Zerobus"
  - "Data-engineering"
  - "Streaming"
tags:
  - "databricks"
  - "delta-lake"
  - "zerobus"
  - "data-engineering"
  - "streaming"
source_url: "https://www.youtube.com/watch?v=N_kpgtfU-JI"
video_id: "N_kpgtfU-JI"
channel: "Databricks"
---

# Say Goodbye to the Message Bus: Ingesting Event Data Directly with Databricks Zerobus

If you have ever needed to stream real-time events into a Delta table, you know the plumbing can quickly get out of hand. 

Traditionally, even simple ingestion tasks required stringing together multiple infrastructure layers: a publisher sending events to a message bus like Apache Kafka or AWS Kinesis, and a long-running Spark Structured Streaming cluster reading from that topic to write Parquet files and commit transaction logs.

Databricks recently introduced **Zerobus**, a feature designed to bypass that entire pipeline by allowing producers to write directly into managed Delta tables over an API.

![Databricks hosts introducing Zerobus](/assets/images/2026-12-30-say-goodbye-to-the-message-bus-ingesting-event-data-directly-with-databricks-zerobus/shot_01_00-00-14.jpg)

## The Ingestion Problem: Why Streaming to Delta Was Hard

When building an event-driven architecture—like receiving telemetry pings from thousands of IoT devices—the core goal is straightforward: get records safely into Delta Lake so analysts and downstream models can query them.

Historically, achieving that meant maintaining significant infrastructure:

1. **A dedicated message queue:** Kafka, Kinesis, or Azure Event Hubs.
2. **Streaming compute:** A continuous Spark job managing checkpoints, watermarks, and micro-batches.
3. **Operational overhead:** Handling consumer group rebalances, partition lags, and checkpoint corruption during unexpected restarts.

![Discussing traditional IoT and event data ingestion challenges](/assets/images/2026-12-30-say-goodbye-to-the-message-bus-ingesting-event-data-directly-with-databricks-zerobus/shot_02_00-00-22.jpg)

Because running always-on Spark clusters can be expensive for low-volume feeds, some teams took matters into their own hands. Developers would build lightweight backend microservices using libraries like `delta-rs` to write Parquet files straight to object storage and trigger asynchronous commits. While clever, homegrown commit services are notoriously brittle and prone to concurrency conflicts whenever traffic spikes.

## How Zerobus Simplifies Ingestion

Zerobus rethinks this path by exposing an ingestion API directly in front of managed Delta tables. 

Instead of routing messages through Kafka and processing them in Spark, external publishers—such as edge gateways, web servers, or third-party webhooks—can send structured payloads straight to the Zerobus API endpoint. Databricks handles the durability, batching, and ACID transaction commits under the hood.

Picture a fleet of temperature sensors inside refrigerated delivery trucks. Rather than setting up a Kafka broker and an active Spark job just to record periodic temperature readings, the edge gateway sends standard HTTP requests straight to Zerobus, landing the data immediately into a Delta table.

## Performance and Architecture Specs

For an ingestion layer to be practical, it needs predictable performance boundaries. At launch, Zerobus comes with clear throughput and latency characteristics:

* **Throughput:** Up to 100 MB/s per connection.
* **Payload size:** Up to 10 MB per individual message.
* **Latency:** Approximately 5 seconds from API acknowledgment to queryable table state.

![Throughput and latency specifications for Zerobus](/assets/images/2026-12-30-say-goodbye-to-the-message-bus-ingesting-event-data-directly-with-databricks-zerobus/shot_03_00-00-38.jpg)

Five seconds is plenty fast for most operational dashboards, telemetry ingestion, and fraud monitoring workflows. Databricks also noted that future iterations will push latency even lower by integrating write-ahead logs (WAL).

## Eliminating Custom Delta Committers

One of the most relatable moments in the announcement was a host recalling how much engineering time went into building custom ingestion solutions before this feature existed.

![Explaining previous workarounds built with delta-rs](/assets/images/2026-12-30-say-goodbye-to-the-message-bus-ingesting-event-data-directly-with-databricks-zerobus/shot_04_00-01-08.jpg)

When teams wanted to avoid the overhead of full Spark clusters, writing custom committers meant managing file sizes, handling write-ahead logic, and manually recovering failed transactions. Zerobus replaces those fragile internal services with a native, fully managed endpoint.

By removing the intermediate message broker and Spark consumer layer for point-to-point event delivery, data teams can retire operational boilerplate and focus on building features downstream.

---

## Key Takeaways

* **Direct API Ingestion:** Zerobus lets you stream data straight into managed Delta tables via an API, eliminating the need for an intermediate broker (like Kafka) or Spark Structured Streaming.
* **Launch Specs:** Supports up to 100 MB/s per connection, 10 MB per message, and an end-to-end latency of roughly 5 seconds.
* **Lower Operational Complexity:** Removes the need to maintain dedicated commit services (such as custom `delta-rs` microservices) or manage streaming cluster checkpoints.
* **Future Latency Improvements:** Databricks plans to reduce the 5-second latency even further using write-ahead logs.

---

*Source: Learn more in the original overview on the [Databricks YouTube Channel](https://www.youtube.com/watch?v=N_kpgtfU-JI) or read the official [Lakeflow Connect Zerobus documentation](https://docs.databricks.com/aws/en/ingestion/lakeflow-connect/zerobus-overview).*
