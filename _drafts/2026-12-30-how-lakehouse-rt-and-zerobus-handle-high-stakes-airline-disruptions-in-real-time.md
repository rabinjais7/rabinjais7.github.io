---
title: "How Lakehouse//RT and Zerobus Handle High-Stakes Airline Disruptions in Real Time"
date: 2026-12-30
author: "Rabindra Jaiswal"
description: "When a lightning strike shuts down an airport ramp, operations teams have minutes before missed turns spiral into cascading delays. Here is how Databricks Lakehouse//RT and Zerobus ingest live telemetry and join millions of raw records in milliseconds—without a separate operational database."
categories:
  - "Databricks"
  - "Lakehouse-rt"
  - "Zerobus"
  - "Real-time Analytics"
  - "Unity Catalog"
  - "Streaming"
tags:
  - "databricks"
  - "lakehouse-rt"
  - "zerobus"
  - "real-time analytics"
  - "unity catalog"
  - "streaming"
source_url: "https://www.youtube.com/watch?v=712DW_dW-YE"
video_id: "712DW_dW-YE"
channel: "Databricks"
---

# How Lakehouse//RT and Zerobus Handle High-Stakes Airline Disruptions in Real Time

If lightning strikes within five miles of an airport ramp, everything on the tarmac freezes. Fueling stops. Baggage crews step away from conveyor belts. Boarding doors stay shut, and aircraft waiting for pushback sit idle. 

For an airline, a thirty-minute ramp hold is not just a delay at one gate. Every grounded plane pushes back its next scheduled leg, threatens crew legal duty limits, and strand passengers connecting through downstream hubs. 

In a recent technical walkthrough, Databricks solutions architect Abhilash demonstrated how two new technologies—**Zerobus** and **Lakehouse//RT**—handle an operational crisis like this at scale. Using a simulated carrier called "Lakehouse Air" centered at Orlando International Airport (MCO), the demo shows how data teams can stream live telemetry, run complex multi-table joins in sub-second time, and serve high-concurrency dashboards directly from the data lakehouse without building a separate operational caching layer.

---

## Ingestion Without the Broker: Zerobus and Unity Catalog

In most real-time architectures, getting telemetry from aircraft, baggage scanners, and gate terminals into an analytics engine requires a dedicated message broker such as Apache Kafka, Amazon Kinesis, or Azure Event Hubs. From there, another service pulls messages from the queue and writes them into durable storage.

Zerobus bypasses that intermediate broker entirely. Source systems send events straight to Zerobus APIs, which land them directly into Unity Catalog managed tables.

![Network Control View and Ingestion Latency Telemetry](/assets/images/2026-12-30-how-lakehouse-rt-and-zerobus-handle-high-stakes-airline-disruptions-in-real-time/shot_01_00-01-34.jpg)

As shown in the telemetry bar across the top of the network control console, Zerobus writes each incoming event to disk and makes it durable in roughly **0.1 seconds**. 

Because there is no broker in the middle waiting to batch records, the total round-trip latency—from a physical baggage scan or aircraft GPS ping to a rendered query on an operator's dashboard—averages around **1.5 seconds**, with a 95th percentile (P95) under **2.8 seconds**.

Every cluster of incoming events continuously feeds multiple tables at once:
- Aircraft positional pings (reporting every two minutes while airborne)
- Gate boarding passes and door scans
- Barcode reads across luggage handling systems

---

## Simulating a Ramp Closure: Sub-Second Multi-Table Joins

To show what happens when things go wrong, Abhilash triggered a simulated lightning strike within the five-mile safety perimeter at MCO.

The moment the ramp closure flag flipped, the operations dashboard reacted immediately.

![Immediate Disruption Impact Card with 4-Table Join Metrics](/assets/images/2026-12-30-how-lakehouse-rt-and-zerobus-handle-high-stakes-airline-disruptions-in-real-time/shot_02_00-03-55.jpg)

Answering basic disruption questions usually requires complex data wrangling. Dispatchers need to know:
1. How many incoming flights are now holding or diverting?
2. How many passengers are on board?
3. Which travelers have tight connecting windows?
4. How many transfer bags are stuck on the tarmac?

To populate the impact summary cards, Lakehouse//RT ran a **live join across four tables**, scanning **12.5 million raw records** in **200 to 400 milliseconds**. 

These were not pre-aggregated metrics or cached numbers. Every heartbeat query hits the raw streaming tables populated by Zerobus, calculating the blast radius on un-cached data as the ground stop unfolds.

Across the wider operations dashboard, the single Lakehouse//RT warehouse handled **1,567 queries** in the preceding sixty seconds, scanning **529 million records** with a median latency of **44 milliseconds** (and a P95 of 273 milliseconds).

---

## Operational Visibility: Baggage, Ripple Effects, and Customer Care

Once dispatch confirms the ramp closure, different teams need targeted slices of the exact same data to coordinate their response.

### 1. Baggage System Exceptions
Ground staff need to know which bags are sitting in carts exposed to the delay and which flights have tight turnarounds. The dashboard highlights inbound-to-outbound flight pairs, flagging at-risk luggage and unresolved scan exceptions from the last 30 minutes.

### 2. Cascading Ripple Delays
An aircraft stuck in Orlando cannot fly its next scheduled leg to Atlanta, Boston, or Dallas. The system tracks this downstream blast radius in real time.

![Ripple Effect and Cascading Delay Dashboard](/assets/images/2026-12-30-how-lakehouse-rt-and-zerobus-handle-high-stakes-airline-disruptions-in-real-time/shot_03_00-06-55.jpg)

In the simulation, the local ground hold quickly cascaded across **40 flights** and **35 destination airports**, impacting more than **6,200 travelers**.

### 3. Proactive Passenger Remediation
The earlier an airline acts, the cheaper recovery becomes. If an operations team waits until travelers land to tell them their connection was lost, airport customer service lines back up, seats on alternative flights sell out, and goodwill vanishes.

![Customer Recovery and Automated Hotel Allocation](/assets/images/2026-12-30-how-lakehouse-rt-and-zerobus-handle-high-stakes-airline-disruptions-in-real-time/shot_04_00-08-05.jpg)

The customer recovery view groups impacted passengers by their final destination and checks open seats on remaining departures. For travelers who cannot make another flight that day, the platform automatically calculates group travel logistics:
- It flagged **210 stranded travelers** with no viable flights left today.
- It grouped traveling parties and calculated a need for **47 hotel rooms**.

Because queries run in milliseconds on fresh data, the airline can reserve hotel blocks and send rebooking confirmations before passengers even step off the grounded plane.

---

## Historical Analytics on the Same Engine

Operational dashboards often struggle when combined with historical analysis. A warehouse engine optimized to answer "what is happening right now?" usually chokes when an analyst asks "how does this compare to the last three months?"

In this demo, the baggage lead can toggle between a 15-minute live view and a 90-day trend view on the same screen.

![Historical Analytics Query Scanning 23 Million Rows](/assets/images/2026-12-30-how-lakehouse-rt-and-zerobus-handle-high-stakes-airline-disruptions-in-real-time/shot_05_00-09-25.jpg)

Clicking the 90-day window triggered a query that scanned **23 million historical baggage scan records** and returned complete aggregate results in **82 milliseconds**. 

Because Lakehouse//RT operates on top of standard Unity Catalog tables, teams can query both real-time streaming data and months of audit history using identical SQL syntax without moving data between storage systems.

---

## Stress Testing Lakehouse//RT: 1,000 Users and Burst Query Loads

During an operational incident, data usage spikes. Hundreds of gate agents check their tablets, travel agencies query rebooking availability, baggage leads track carts, and regional station managers refresh their dashboards.

To test how Lakehouse//RT behaves under pressure, the demo ran two back-to-back load tests:

1. **High Concurrency Baseline:** 1,000 simulated concurrent users continuously issuing read queries, generating roughly **200 queries per second**. Under this sustained load, median query latency remained under **60 milliseconds**, with a P95 under **200 milliseconds**.
2. **The 8,000-Query Burst:** While maintaining the 1,000 concurrent user connections, the system injected a sudden burst of **8,000 execution queries**—simulating an all-hands shift change or incident escalation.

![High Concurrency and 8,000-Query Burst Performance](/assets/images/2026-12-30-how-lakehouse-rt-and-zerobus-handle-high-stakes-airline-disruptions-in-real-time/shot_06_00-11-58.jpg)

Reading directly from the query execution history log, the results showed:
- **Total Executions:** 8,000 queries
- **Failed Queries:** 0
- **Average Latency:** 35 milliseconds
- **P95 Latency:** 93 milliseconds

---

## Architectural Efficiency: Eliminating the "Second System"

To build low-latency operational applications in the past, data engineering teams almost always had to build two separate systems:
1. **The Analytical Lakehouse:** A lakehouse or warehouse storing historical records, powering batch reporting, and feeding ML models.
2. **The Operational Serving Layer:** A secondary cache or operational database (like Redis, DynamoDB, or Cassandra) synced via custom CDC pipelines to provide sub-second lookups for front-end applications.

Maintaining that second system introduces serious engineering overhead. Pipelines break, caches drift out of sync with source tables, and maintaining duplicate infrastructure drives up cloud costs.

The combination of Zerobus and Lakehouse//RT points toward a simpler model. Ingesting directly into Unity Catalog provides durable storage in 100 milliseconds, and the RT warehouse engine answers multi-table joins and historical scans in tens of milliseconds.

When your analytical storage can serve operational queries at scale, the second system becomes unnecessary.

---

## Key Takeaways

- **Brokerless Streaming with Zerobus:** Events push directly from source systems into Unity Catalog tables, reaching durability in about **0.1 seconds** without Kafka or cloud message buses.
- **Fast Multi-Table Joins:** Lakehouse//RT executes live, non-cached joins across 4 tables and 12.5 million rows in **200 to 400 milliseconds**.
- **Rock-Solid Under Concurrency:** Sustained 1,000 concurrent users (200 QPS) with median latencies below **60 ms**, absorbing an 8,000-query burst at an average of **35 ms** with zero dropped requests.
- **Unified Live and Historical Querying:** The same platform serves live tarmac alerts in 40 milliseconds and scans 90 days of baggage logs (23 million rows) in 82 milliseconds.
- **No Second System Required:** By running low-latency operational workloads directly on Unity Catalog, teams can eliminate synchronization pipelines and operational caching databases.

---

*Lakehouse//RT is currently in Beta. For more details and architecture patterns, watch the full walkthrough on [Databricks' YouTube Channel](https://www.youtube.com/watch?v=712DW_dW-YE).*
