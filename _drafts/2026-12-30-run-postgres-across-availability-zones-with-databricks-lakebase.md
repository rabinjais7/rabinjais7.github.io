---
title: "Run Postgres Across Availability Zones with Databricks Lakebase"
date: 2026-12-30
author: "Rabindra Jaiswal"
description: "Databricks Lakebase introduces high availability for serverless Postgres by running warm secondaries across multiple availability zones. See how turning it on live affected write traffic and how read replicas doubled query throughput."
categories:
  - "Postgres"
  - "Databricks"
  - "Lakebase"
  - "High-availability"
  - "Database"
  - "Serverless"
tags:
  - "postgres"
  - "databricks"
  - "lakebase"
  - "high-availability"
  - "database"
  - "serverless"
source_url: "https://www.youtube.com/watch?v=uxqhEz2-_yU"
video_id: "uxqhEz2-_yU"
channel: "Databricks"
---

# Run Postgres Across Availability Zones with Databricks Lakebase

When you run a standard managed database instance, you usually run on a single machine in a single availability zone (AZ). If that data center has a network partition or hardware failure, your application stops until a new node boots up and restores state.

For internal tools or staging environments, a few minutes of downtime is usually tolerable. For customer-facing production systems, it is not.

Databricks Lakebase addresses this with built-in high availability (HA). It provisions warm secondary instances across different availability zones, automatically replicates transactions, and handles failovers without requiring connection string changes. Here is how Lakebase HA works under the hood and what happens when you switch it on while an application is actively writing.

---

## How Lakebase High Availability Works

In a standard setup, a single Lakebase compute handles both reads and writes. High availability expands that setup into a cluster containing one primary node and up to three secondary nodes, with each node placed in an isolated availability zone.

![High availability architecture diagram showing primary and secondaries across availability zones](/assets/images/2026-12-30-run-postgres-across-availability-zones-with-databricks-lakebase/shot_01_00-00-26.jpg)

The primary node continuously syncs changes to the secondaries. If the primary instance goes down:

1. Lakebase detects the failure.
2. It automatically promotes one of the warm secondaries to become the new primary.
3. Every committed transaction is preserved.
4. Your existing connection string stays the same—traffic routes to the new primary automatically.

The main trade-off comes down to cost and resource behavior. Standard Lakebase instances can scale down to zero when idle to save compute costs. In high availability mode, scale-to-zero is disabled because the secondaries must remain warm, running continuously so they are ready to take over without notice.

---

## Turning On High Availability During Active Writes

Enabling high availability on an existing database sounds like the kind of maintenance that requires a scheduled weekend outage. To test how disruptive the transition actually is, Databricks ran a test script inserting a record into a coffee shop orders table every 250 milliseconds over a standard connection.

While those inserts were running, HA was enabled directly from the compute settings.

![Lakebase Edit Compute configuration screen selecting High Availability and instance count](/assets/images/2026-12-30-run-postgres-across-availability-zones-with-databricks-lakebase/shot_02_00-01-19.jpg)

In the settings:
* The compute size remained at 2 compute units (CU).
* The compute type was switched to **High Availability**.
* Instance count was set to **3 instances** (1 primary and 2 secondaries).
* The option to **Allow read-only access to secondaries** was checked.

The impact on the live write stream was minimal: **exactly one write failed**, and write operations recovered after **1.7 seconds**. 

Within 60 seconds of saving, all three instances were active in the compute overview table.

![Compute status table displaying 1 primary read-write and 2 read-only secondaries](/assets/images/2026-12-30-run-postgres-across-availability-zones-with-databricks-lakebase/shot_03_00-01-45.jpg)

---

## Connection Endpoints and Replica Freshness

Once high availability is enabled with read access allowed, Lakebase splits your database connections into two distinct endpoints.

![Connection details showing both standard and -ro read-only connection strings](/assets/images/2026-12-30-run-postgres-across-availability-zones-with-databricks-lakebase/shot_04_00-02-08.jpg)

* **Primary Endpoint:** The original connection string remains unchanged and routes read-write traffic to the primary host.
* **Read-Only Endpoint (`-ro`):** A secondary endpoint ending in `-ro` automatically distributes incoming read queries across the available secondaries.

To verify the separation at the database engine level, you can query PostgreSQL's built-in recovery state:

```sql
SELECT pg_is_in_recovery();
```

The primary returns `false` (ready for writes), while the replicas return `true`. If an application attempts an `INSERT` or `UPDATE` statement against the `-ro` endpoint, Postgres explicitly rejects the command, preventing accidental split-brain writes.

Replication lag is also negligible. In a verification test writing a row to the primary and querying the replica immediately afterward five times in a row, the row appeared on the replica on the very first read each time—completing in roughly 200 milliseconds, which was simply the round-trip latency from the local client machine.

---

## Performance: Offloading Heavy Analytics

Warm secondaries are not just idle disaster-recovery insurance; they can actively take work off the primary compute.

To see this in practice, a benchmark simulated **16 concurrent analytics clients**, each running queries that aggregated 200,000 rows, while the application continued inserting records every 250 milliseconds.

![Analytics throughput comparison between primary compute and read-only secondaries](/assets/images/2026-12-30-run-postgres-across-availability-zones-with-databricks-lakebase/shot_05_00-03-15.jpg)

### Scenario A: Running Analytics on the Primary
When all 16 analytics queries hit the primary node alongside regular application writes, they competed for the same 2 compute units. 
* **Analytics throughput:** 15.3 queries per second (QPS), with each query taking about one second.
* **Write impact:** Primary write latencies fluctuated as CPU and memory were split between transactions and large aggregations.

### Scenario B: Pointing Analytics to the Read-Only Endpoint
Pointing the 16 analytics clients to the `-ro` endpoint instead shifted the entire aggregation load to the two secondaries.
* **Analytics throughput:** Jumped to **29.9 queries per second**—nearly double the throughput at roughly half the latency.
* **Write impact:** Application write latency on the primary held completely steady at around **165 milliseconds**, unaffected by the analytics workload.

By routing read-heavy dashboards, exports, and BI queries to the `-ro` connection string, the secondaries effectively pay for themselves in freed-up primary capacity.

---

## What Happens When a Primary Node Fails?

In the event of an unplanned host failure or zone outage, Lakebase detects the interruption and promotes one of the synced secondaries.

![Diagram demonstrating automated failover and secondary promotion behind the same connection string](/assets/images/2026-12-30-run-postgres-across-availability-zones-with-databricks-lakebase/shot_06_00-03-56.jpg)

Key aspects of how failover behaves:
* **No configuration changes:** Your primary connection string automatically routes to the newly promoted host.
* **Zero data loss:** Committed transactions are fully preserved across the synchronized instances.
* **Connection handling:** Open TCP connections to the old primary are dropped during failover. Your client application code should implement basic retry logic and TCP keepalives to reconnect cleanly within a few seconds.
* **Continuous read availability:** If you run two or more read secondaries, read queries to the `-ro` endpoint continue executing while Lakebase provisions a replacement node in the background to return the cluster to full strength.

---

## Key Takeaways

* **Low-impact upgrades:** Switching an active database to High Availability in Lakebase caused only one failed write and resumed traffic in 1.7 seconds.
* **Transparent routing:** Automatic failover preserves all committed data, and the primary connection string remains the same before and after promotion.
* **Doubled read throughput:** Using the `-ro` connection string doubled analytics performance (from 15.3 to 29.9 QPS) and kept primary write latency steady at ~165 ms.
* **Workload-based choice:** Use High Availability with two or more secondaries for production databases where uptime and read scaling matter. Stick with single-compute instances featuring scale-to-zero for development and staging environments.

---

*For a full video walkthrough and live terminal demo, watch the [original Databricks presentation on YouTube](https://www.youtube.com/watch?v=uxqhEz2-_yU).*
