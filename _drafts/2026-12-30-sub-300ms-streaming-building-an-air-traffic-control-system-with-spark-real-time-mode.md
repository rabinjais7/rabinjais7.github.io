---
title: "Sub-300ms Streaming: Building an Air Traffic Control System with Spark Real-Time Mode"
date: 2026-12-30
author: "Rabindra Jaiswal"
description: "A practical look at how Apache Spark Structured Streaming's Real-Time Mode achieves sub-300ms latency for mission-critical flight telemetry, geofence alerting, and low-latency serving on a unified stack."
categories:
  - "Apache Spark"
  - "Structured Streaming"
  - "Real-time Data"
  - "Databricks"
  - "Stream Processing"
tags:
  - "apache spark"
  - "structured streaming"
  - "real-time data"
  - "databricks"
  - "stream processing"
source_url: "https://www.youtube.com/watch?v=TnBtniYHrBo"
video_id: "TnBtniYHrBo"
channel: "Databricks"
---

# Sub-300ms Streaming: Building an Air Traffic Control System with Spark Real-Time Mode

Air traffic control is one of the most demanding operational environments you can build for. Thousands of aircraft travel through crowded airspace simultaneously. Radar pings, altitudes, speeds, and compass headings update every second. Late data is completely useless, and incorrect data is dangerous.

Historically, getting true sub-second end-to-end latency out of data systems meant cobbling together a fragile web of independent components: a low-latency stream engine, a separate key-value cache, and a dedicated application hosting layer.

In a recent technical demonstration, Anant from Databricks showed how this operational architecture can be built without the architectural sprawl. By combining Apache Spark Structured Streaming's Real-Time Mode (RTM), managed Postgres storage, and native app hosting, his team created an air traffic control system that delivers end-to-end latency below 300 milliseconds.

Here is a breakdown of how the system works and how the pattern translates to other operational workloads.

---

## The Operational Challenge: Moving Beyond the "Glue" Architecture

Operational real-time systems require three basic building blocks:

1. **Low-latency stream processing** to compute metrics on the fly.
2. **Fast serving storage** to hold state and respond to rapid UI queries.
3. **An interactive frontend** to visualize the live data for operators.

When these three layers live across completely different vendors or clouds—such as running Flink on one cluster, pushing to Redis or DynamoDB, and running a separate web server on Kubernetes—engineers spend most of their time maintaining glue code, synchronization protocols, and connection drivers.

Databricks unified this into three layers on a single platform:

- **Processing:** Apache Spark Structured Streaming with **Real-Time Mode (RTM)** for sub-second, event-by-event compute.
- **Serving:** Lakehouse managed Postgres for fast low-latency lookups.
- **Display:** Databricks Apps running a containerized FastAPI backend and React frontend.

The design philosophy is clean: *the stream does the thinking, the database does the serving, and the application does the showing.*

---

## Inside the Demo: Sub-300ms Flight Tracking

The proof of concept monitors commercial flights moving across Western Europe. Each aircraft continually emits telemetry: altitude, velocity, latitude, longitude, and heading.

![Live flight tracking UI with real-time telemetry metrics](/assets/images/2026-12-30-sub-300ms-streaming-building-an-air-traffic-control-system-with-spark-real-time-mode/shot_01_00-01-55.jpg)

As individual telemetry points hit Azure Event Hubs, the UI updates almost instantaneously. Selecting a flight displays changing altitude and speed in real time as fresh pings register.

The key metric is the total end-to-end pipeline latency. This measures the full round-trip: from the moment a packet lands in Event Hubs, through stream transformations and database persistence, up to the point pixels render in the user's browser.

![End-to-end latency metric showing sub-300ms performance](/assets/images/2026-12-30-sub-300ms-streaming-building-an-air-traffic-control-system-with-spark-real-time-mode/shot_02_00-02-13.jpg)

The measured time consistently stays under 300 milliseconds.

### In-Stream Geofence Alerts

The application also flags congestion inside restricted flight zones. If too many aircraft enter a designated boundary, an alert fires instantly on the map and side panel.

![Geofence congestion alert panel in the user interface](/assets/images/2026-12-30-sub-300ms-streaming-building-an-air-traffic-control-system-with-spark-real-time-mode/shot_03_00-02-40.jpg)

Critically, this alert is not calculated by the frontend application or by polling a backend database query. The logic is computed upstream in the stream itself before the data ever reaches the storage layer.

---

## Architectural Breakdown

To understand how this operates without bottlenecks, consider how data flows through the pipeline:

![High-level architecture diagram of the Databricks solution](/assets/images/2026-12-30-sub-300ms-streaming-building-an-air-traffic-control-system-with-spark-real-time-mode/shot_04_00-02-52.jpg)

1. **Ingestion:** Flight transponders broadcast ADS-B data into an ingestion queue (Azure Event Hubs or Apache Kafka).
2. **Streaming Engine:** Spark Structured Streaming runs in Real-Time Mode, picking up events as they arrive rather than waiting on traditional micro-batch intervals.
3. **State Evaluation:** The stream evaluates custom geofences and counts aircraft within each zone.
4. **Lakehouse Persistence:** Processed records land across two purpose-built tables in managed Postgres: `flight_positions` and `zone_alerts`.
5. **App Presentation:** A lightweight FastAPI server reads from the low-latency tables and pushes updates to a React map interface hosted on Databricks Apps.

---

## Code Deep Dive: Enabling RTM and State Management

For developers already using Apache Spark Structured Streaming, the most notable aspect of this implementation is how little boilerplate code is required.

Standard Spark streaming applications historically rely on micro-batches. While micro-batching can scale to massive throughputs, it usually introduces a lower latency floor of 500ms to several seconds.

### 1. Activating Real-Time Mode

To achieve sub-second execution, the pipeline switches to Spark's Real-Time Mode trigger.

![Spark code snippet highlighting Real-Time Mode trigger](/assets/images/2026-12-30-sub-300ms-streaming-building-an-air-traffic-control-system-with-spark-real-time-mode/shot_05_00-04-12.jpg)

The underlying DataFrame transformations remain unchanged. Instead of refactoring your pipeline to an entirely new streaming framework, swapping the trigger parameter activates event-driven, sub-second execution directly within Spark.

### 2. Evaluating Complex Rules with "Transform with State"

Rather than sending flight points to an external rules engine or repeatedly polling a spatial database, the pipeline uses Spark's `transformWithState` API.

This API allows the stream to track state across events in memory. For instance, when plane *A* enters zone *Z*, the streaming engine increments an in-memory counter for that zone. When plane *A* exits, it decrements the counter. If the counter crosses a defined safety threshold, the stream immediately emits a congestion alert event.

Because the stream handles the computation in line, by the time data arrives at the database, the alert is already resolved.

### 3. Low-Latency Serving Tables

The stream sink writes out clean, structured tables designed specifically for downstream query performance:

![Lakehouse database tables for zone alerts and flight positions](/assets/images/2026-12-30-sub-300ms-streaming-building-an-air-traffic-control-system-with-spark-real-time-mode/shot_06_00-05-15.jpg)

- **`positions`:** Stores current flight coordinates, call signs, altitudes, and speeds.
- **`zone_alerts`:** Stores active alerts, affected airspaces, aircraft counts, and alert severity levels.

The frontend application merely queries these pre-computed tables, keeping server response times negligible.

---

## Where Else Does This Pattern Fit?

While this demo centers on aviation tracking, the underlying architectural pattern—*stream does the thinking, storage does the serving, app does the showing*—solves identical requirements across several industries:

- **Financial Fraud Detection:** Instead of evaluating transactions in post-settlement batches, transactions can pass through stateful streaming pipelines to calculate velocity metrics (e.g., three high-value purchases in two cities within five minutes) and block cards in under 300ms.
- **Industrial IoT and Predictive Maintenance:** Equipment sensors measuring vibration and temperature can trigger automatic circuit trips or shutoff switches before high-value machinery overheats.
- **Healthcare Telemetry:** Real-time patient vital monitoring in intensive care units, where sudden drops in blood oxygen or cardiac rhythms need to notify nursing stations immediately.

---

## Key Takeaways

- **Sub-300ms Spark is viable:** Spark Structured Streaming Real-Time Mode allows sub-second, record-at-a-time processing without requiring a migration away from standard DataFrame APIs.
- **Keep computation upstream:** Using `transformWithState` lets you calculate spatial boundaries, stateful counters, and alerting logic in the stream, eliminating external rules services.
- **Consolidate your tools:** Unifying your ingest processing, managed database layer, and frontend hosting on a single platform drastically reduces architectural maintenance and system latency.

---

*Source: [Databricks YouTube Channel](https://www.youtube.com/watch?v=TnBtniYHrBo)*
