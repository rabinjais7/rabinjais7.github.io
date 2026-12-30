---
title: "Beyond HTAP: How Databricks LTAP Unifies Postgres and the Lakehouse"
date: 2026-12-30
author: "Rabindra Jaiswal"
description: "Databricks introduced Lake Transactional/Analytical Processing (LTAP), an architecture that unifies operational Postgres (Lakebase) with analytical Lakehouses by transcoding row data to columnar formats directly on storage nodes."
categories:
  - "Databricks"
  - "Ltap"
  - "Lakehouse"
  - "Postgres"
  - "Data-engineering"
  - "Oltp"
tags:
  - "databricks"
  - "ltap"
  - "lakehouse"
  - "postgres"
  - "data-engineering"
  - "oltp"
source_url: "https://www.youtube.com/watch?v=9J2-PovJppA"
video_id: "9J2-PovJppA"
channel: "Databricks"
---

# Beyond HTAP: How Databricks LTAP Unifies Postgres and the Lakehouse

If you manage data systems, your architecture almost certainly lives across two separate continents. 

On one continent sits your operational database (OLTP)—usually something like Postgres or MySQL—where your web apps record user actions, process payments, and store state. On the other continent sits your analytical data lake or warehouse (OLAP), where your BI dashboards and machine learning models chew through millions of rows.

Connecting these two worlds usually requires Change Data Capture (CDC) pipelines. And if you've ever had your phone ring at 3:00 AM because an upstream schema change broke your CDC tool and de-synchronized production records, you know how fragile this setup can be.

At Databricks' recent event, Co-founder and Chief Architect Reynold Xin joked that inside the company, CDC doesn't stand for Change Data Capture—it stands for **"Continuous Data Corruption."**

![Slide highlighting the fragility of CDC pipelines](/assets/images/2026-12-30-beyond-htap-how-databricks-ltap-unifies-postgres-and-the-lakehouse/shot_01_00-01-08.jpg)

Vendors often promise relief through "Zero-ETL" or "data mirroring," but under the hood, these are usually just managed CDC pipelines with the plumbing hidden behind a console. When schemas drift or workloads spike, the exact same failure modes crop up.

The database industry previously tried to fix this with **HTAP** (Hybrid Transactional/Analytical Processing): building a single query engine to handle both transactions and large analytical scans. In practice, HTAP largely failed. A query engine optimized to look up a single user record by ID (needle-in-a-haystack) cannot easily optimize for a scan across 500 million transactions without stealing resources and degrading both workloads.

Databricks' answer to this problem is a new pattern called **LTAP (Lake Transactional/Analytical Processing)**. Instead of forcing one query engine to handle two opposing workloads, LTAP attacks the bottleneck at the storage tier.

---

## The Core Trick: Storage-Level Transcoding

To understand how LTAP works, it helps to look at the storage fundamentals. 

- **OLTP engines** require row-oriented storage. When an account balance updates, the database must write that complete row as fast as possible.
- **Analytics engines** require columnar storage (like Parquet). Scanning single columns across billions of records is orders of magnitude faster and compresses far better than reading row by row.

When building Lakebase—Databricks' managed serverless Postgres service—the team profiled the underlying storage nodes (the "safe keepers" and "page servers" handling write-ahead logs and database pages). 

They noticed a surprising pattern: **these storage nodes were heavily I/O-bound, but their CPUs were sitting mostly idle.**

![Architecture diagram of storage servers and row-to-column transcoding](/assets/images/2026-12-30-beyond-htap-how-databricks-ltap-unifies-postgres-and-the-lakehouse/shot_02_00-03-00.jpg)

Because storage nodes only shuffle bytes across local disks and the network, they have plenty of spare CPU headroom. 

LTAP takes advantage of those idle cycles. The moment a transaction writes to Lakebase in row format, the storage node automatically transcodes those incoming rows into open columnar formats (Delta Lake and Apache Iceberg) on the fly.

Because columnar data compresses dramatically better than raw database pages—often between **10:1 and 100:1**—transcoding actually reduces the overall disk and network I/O. The result is net-neutral on performance: the transactional engine experiences zero write penalty, but the data lands in object storage as an analytics-ready Parquet table.

![LTAP concept slide unifying Lakehouse and Lakebase](/assets/images/2026-12-30-beyond-htap-how-databricks-ltap-unifies-postgres-and-the-lakehouse/shot_03_00-05-10.jpg)

By keeping the query engines decoupled, transactions run on standard Postgres compute, while analytical queries run on separate lakehouse compute—both pointing at the exact same physical storage.

To support this open ecosystem, Databricks also announced that they are open-sourcing the fundamental library that handles this Postgres-to-Parquet conversion.

![Announcement slide of the open-source Postgres-to-Parquet writer library](/assets/images/2026-12-30-beyond-htap-how-databricks-ltap-unifies-postgres-and-the-lakehouse/shot_04_00-06-18.jpg)

---

## Live Benchmark: Catching VIP Customers in Real Time

To see why this architectural distinction matters, Developer Relations engineer Holly Smith demonstrated a practical banking scenario.

**The Scenario:** A retail bank processes millions of transactions a day. When a high-net-worth customer walks up to a branch teller, an automated system needs to run a complex historical balance query, identify the customer as an outlier VIP, and flag an advisor before the customer leaves the counter.

Holly tested three different ways to run this heavy analytical query against production data.

### 1. Querying Native OLTP Directly
First, an agent tried running the complex analytical query directly against the operational Lakebase compute.

The query ground production to a halt. It took **over a minute** to complete. More critically, the transactions per second (TPS) on the operational database cratered as the analytical scan consumed CPU and locked resources. 

![Demo dashboard showing query latency spike and dropping TPS on OLTP compute](/assets/images/2026-12-30-beyond-htap-how-databricks-ltap-unifies-postgres-and-the-lakehouse/shot_05_00-11-25.jpg)

In a live banking environment, running a few dozen of these queries simultaneously would trigger a production outage at the teller window.

### 2. Traditional CDC / Change Data Feed
Next, Holly used a Change Data Feed (CDC) approach to replicate the data into an analytics store.

The query ran faster—finishing in 13 seconds—and the operational TPS remained steady because the analytical query ran on a separate replica. However, the data was already **25 seconds stale**. In customer-facing workflows, a 25-second pipeline delay means the customer has already completed their deposit and walked out the door before the advisor gets the alert.

### 3. The LTAP Approach
Finally, Holly ran the query using LTAP. 

Because Lakebase automatically writes columnar Delta and Iceberg files directly to S3 via Unity Catalog, the query was submitted through a Databricks Real-Time Warehouse.

![Demo dashboard showing sub-second execution and steady TPS under LTAP](/assets/images/2026-12-30-beyond-htap-how-databricks-ltap-unifies-postgres-and-the-lakehouse/shot_06_00-13-20.jpg)

The difference was stark:
- **Execution Time:** The query finished in **milliseconds**.
- **Data Staleness:** Dropped to **0 seconds** (instant access to the freshest commit).
- **Production Impact:** The TPS line stayed completely flat.

Because the query executed in milliseconds instead of minutes, the overall compute cost dropped significantly, all without a single pipeline, replication task, or glue script running in the background.

---

## Key Takeaways

- **CDC is a fragile bridge:** Traditional pipelines that replicate transaction logs into analytical tables add maintenance overhead, introduce minutes of lag, and frequently break during schema evolution.
- **HTAP tackled the wrong layer:** Trying to build a single query engine that handles both low-latency row lookups and high-throughput columnar scans resulted in proprietary systems that compromised both workloads.
- **Storage-level transcoding is the differentiator:** LTAP offloads row-to-column conversion to idle CPU cycles on storage servers. Because columnar data compresses up to 100:1, transcoding reduces total I/O without hurting transactional throughput.
- **Zero ETL, open formats:** Tables written in Lakebase automatically appear in Unity Catalog as Delta Lake and Apache Iceberg tables stored on open object storage (S3), ready to be queried by open-source engines like Apache Spark.

---

*Source: [Databricks YouTube Channel — Introducing LTAP](https://www.youtube.com/watch?v=9J2-PovJppA)*
