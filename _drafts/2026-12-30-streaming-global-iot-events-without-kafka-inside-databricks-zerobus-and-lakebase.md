---
title: "Streaming Global IoT Events Without Kafka: Inside Databricks Zerobus and Lakebase"
date: 2026-12-30
author: "Rabindra Jaiswal"
description: "Databricks Principal Tech Marketing Engineer Frank Munz demonstrates how to ingest and serve thousands of concurrent global IoT events in real time using Zerobus Ingest, Lakebase, and Databricks Apps—completely bypassing Kafka and Kinesis."
categories:
  - "Databricks"
  - "Iot"
  - "Data-streaming"
  - "Zerobus"
  - "Lakebase"
tags:
  - "databricks"
  - "iot"
  - "data-streaming"
  - "zerobus"
  - "lakebase"
source_url: "https://www.youtube.com/watch?v=cfX6gLpE6XE"
video_id: "cfX6gLpE6XE"
channel: "Databricks"
---

# Streaming Global IoT Events Without Kafka: Inside Databricks Zerobus and Lakebase

When thousands of connected devices fire telemetry at the same moment, traditional data architectures get complicated very fast. For years, the default playbook has been predictable: spin up an Apache Kafka or Amazon Kinesis cluster, configure partition strategies, tune replication factors, wire together downstream ingestion microservices, and pray the brokers don't choke during a traffic spike.

In a recent product demonstration, Frank Munz, Principal Tech Marketing Engineer at Databricks, showed that there is a cleaner path. Instead of simulating load with synthetic scripts, he built a live test deployed across Databricks employees worldwide. Using their smartphones as IoT sensors, team members streamed real-time gyroscope, accelerometer, and GPS coordinates directly into Databricks without a message broker in sight.

Here is how the architecture works, how it achieves single-digit millisecond queries, and what it looks like under the hood.

---

## The Zero-Broker Architecture

The traditional IoT streaming stack relies heavily on message buses to decouple ingest from storage. The downside is maintenance overhead: managing topic lifecycles, monitoring consumer lag, and maintaining separate storage engines for analytical and operational workloads.

The architecture Frank demonstrated replaces that pipeline using three native Databricks components:

1. **Databricks Apps**: Hosts both the public-facing dashboard and a lightweight FastAPI receiver directly within the Databricks environment.
2. **Zerobus Ingest**: Writes incoming device payloads directly into Unity Catalog tables with sub-second latency, bypassing the need for dedicated streaming clusters or message queues.
3. **Lakebase**: Acts as the operational OLTP storage engine, providing high-throughput, low-latency access to breadcrumb traces and device state.

![Live Global IoT Event Map Dashboard](/assets/images/2026-12-30-streaming-global-iot-events-without-kafka-inside-databricks-zerobus-and-lakebase/shot_01_00-02-08.jpg)

The map interface above ran live during the demo, continuously updating as participants across Manhattan, Brazil, Singapore, and Sydney transmitted location coordinates and orientation data.

---

## Edge Ingestion: Turning Phones into IoT Devices

To test realistic network conditions, participants loaded an internal mobile web application by scanning a QR code. 

Once granted sensor access, the browser captured mobile sensor readings—including device pitch, roll, yaw, and spatial acceleration. The interface let users configure their streaming cadence, switching between rapid telemetry (one event per second) and power-saving intervals (one event every 10 seconds).

![Mobile Sensor Data Collection UI](/assets/images/2026-12-30-streaming-global-iot-events-without-kafka-inside-databricks-zerobus-and-lakebase/shot_02_00-02-25.jpg)

The mobile client sends these payloads to the FastAPI backend running in Databricks Apps, which pushes the records straight into Zerobus Ingest. There are no topic partitions to tune or consumer groups to balance; events are committed straight into managed storage.

---

## Sub-Second Trace Queries with Lakebase

While analytical engines excel at processing millions of records in bulk, interactive web dashboards need operational speed. If a user clicks on an asset icon on a map, the UI cannot wait three seconds for an analytical warehouse query to scan partitions.

This is where **Lakebase** fits into the workflow. Lakebase provides an integrated OLTP engine designed for single-digit millisecond responses.

![Low-Latency Trace Retrieval in 12 Milliseconds](/assets/images/2026-12-30-streaming-global-iot-events-without-kafka-inside-databricks-zerobus-and-lakebase/shot_03_00-03-28.jpg)

In the walk trace shown above—recorded while Frank walked to pick up a sandwich during lunch—fetching the entire GPS path took just **12 milliseconds**. Across other global traces in Singapore and Sydney, execution times consistently ranged between 2 ms and 12 ms, allowing the UI to render hundreds of GPS points instantaneously.

---

## Table-First Permissions Without Broker ACLs

Managing security in standard streaming environments usually involves maintaining Kafka access control lists (ACLs), SASL/SCRAM secrets, or IAM policies tied to message topics.

Because Zerobus writes directly into Unity Catalog, security operates at the standard three-level namespace level: `catalog.schema.table`.

To grant an ingestion endpoint write access, administrators do not touch cluster policies. Instead, they assign permissions to a standard Databricks service principal using ordinary SQL syntax:

```sql
GRANT MODIFY ON TABLE iot_catalog.telemetry.sensor_events TO `iot-service-principal`;
```

![CLI Service Principal Permissions and Unity Catalog Table](/assets/images/2026-12-30-streaming-global-iot-events-without-kafka-inside-databricks-zerobus-and-lakebase/shot_04_00-05-15.jpg)

The client application authenticates through this service principal, giving it permission to append rows to the destination table.

As devices publish events, records become immediately visible in the target table schema, capturing latitude, longitude, heading, and sensor telemetry in real time:

![Zerobus Real-Time Event Ingestion Feed](/assets/images/2026-12-30-streaming-global-iot-events-without-kafka-inside-databricks-zerobus-and-lakebase/shot_05_00-05-50.jpg)

---

## Ad-Hoc Analytics with Databricks Genie

Once real-time data lands in a Unity Catalog table, teams often need to run ad-hoc diagnostics without building custom dashboards or writing complex window functions.

To demonstrate how analysts interact with this data, Frank connected the live table to **Databricks Genie**, Databricks' conversational AI assistant for structured data.

![Databricks Genie Natural Language Speed Chart](/assets/images/2026-12-30-streaming-global-iot-events-without-kafka-inside-databricks-zerobus-and-lakebase/shot_06_00-06-58.jpg)

By typing a simple prompt—*"Give me a diagram. I want to see the speed over time"*—Genie translated the request into SQL and rendered an interactive line chart showing speed variations across the lunch walk, highlighting a top walking speed of 4.5 meters per second.

---

## Key Takeaways

- **No Message Broker Overhead**: Zerobus Ingest eliminates the need to size, configure, and maintain Apache Kafka or Amazon Kinesis clusters for event ingestion.
- **Unified Table Security**: Ingestion endpoints authenticate via standard Databricks service principals using Unity Catalog's `GRANT MODIFY` syntax rather than proprietary broker ACLs.
- **OLTP Performance with Lakebase**: Serving complex path traces and asset lookups directly from Lakebase achieves single-digit millisecond query latencies (2–12 ms).
- **Consolidated App Hosting**: Databricks Apps hosts both the FastAPI ingestion service and the interactive frontend within the same platform boundary.
- **Instant Ad-Hoc Discovery**: Streaming tables are immediately queryable through Databricks Genie, allowing operators to run ad-hoc natural language queries against live event streams.

---

*To see the interactive map and live sensor traces in motion, watch the full walkthrough on [YouTube](https://www.youtube.com/watch?v=cfX6gLpE6XE).*
