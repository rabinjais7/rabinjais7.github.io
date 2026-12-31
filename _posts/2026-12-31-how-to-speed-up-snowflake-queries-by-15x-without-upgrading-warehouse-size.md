---
title: "How to Speed Up Snowflake Queries by 15x Without Upgrading Warehouse Size"
date: 2026-12-31
author: "Rabindra Jaiswal"
description: "Learn how to use Snowflake's Query Acceleration Service (QAS) to burst compute on large table scans, matching Extra Large warehouse speeds on an Extra Small budget."
categories:
  - "Snowflake"
  - "Data-engineering"
  - "Sql-performance"
  - "Cloud-data-warehouse"
  - "Query-acceleration"
tags:
  - "snowflake"
  - "data-engineering"
  - "sql-performance"
  - "cloud-data-warehouse"
  - "query-acceleration"
source_url: "https://www.youtube.com/watch?v=ScqF6h-duIM"
video_id: "ScqF6h-duIM"
channel: "Snowflake Developers"
---

# How to Speed Up Snowflake Queries by 15x Without Upgrading Warehouse Size

When a query against a multi-terabyte table starts dragging, the default reaction is usually to size up the warehouse. Going from an Extra Small (XS) to an Extra Large (XL) warehouse fixes the runtime, but it also multiplies your compute costs across everything running on that warehouse. 

Snowflake's **Query Acceleration Service (QAS)** offers a cleaner alternative. Instead of permanently keeping an oversized warehouse running, QAS offloads intensive, parallel operations—like massive table scans—to temporary serverless compute. 

Here is how QAS works, how to enable it in under five minutes, and what real-world performance looks like on a 19+ TB dataset.

---

## The Warehouse Bottleneck Problem

Normally, queries execute strictly within the bounds of your assigned virtual warehouse size. If you run an Extra Small warehouse (which uses 1 credit per hour), every table scan, filter, and join shares that single compute cluster.

When a query needs to scan terabytes of data, compute saturation creates a major bottleneck. Your query slows down, and other queries queue behind it.

![Overview diagram of Query Acceleration Service offloading work](/assets/images/2026-12-31-how-to-speed-up-snowflake-queries-by-15x-without-upgrading-warehouse-size/shot_01_00-00-45.jpg)

QAS solves this without requiring manual cluster resizing. When an eligible query hits the warehouse, Snowflake automatically allocates temporary, serverless compute resources to parallelize the scan phase. Once the scan finishes, the serverless resources disappear, and the warehouse reverts to running standard operations at baseline cost.

---

## Setting Up the Benchmark: XS vs. XL

To measure what QAS actually delivers, Tim Sander, Senior Product Manager at Snowflake, set up a performance test against a **19+ TB TPC-DS dataset**.

First, to make sure the numbers reflect pure compute and disk scanning rather than cached data, result caching was turned off across the test sessions:

```sql
ALTER SESSION SET USE_CACHED_RESULT = FALSE;
```

![Disabling query cache and setting up the Extra Small warehouse](/assets/images/2026-12-31-how-to-speed-up-snowflake-queries-by-15x-without-upgrading-warehouse-size/shot_02_00-01-35.jpg)

Next, the test ran identical queries across three different configurations:
1. Standard Extra Small (XS) warehouse (no QAS)
2. Standard Extra Large (XL) warehouse (no QAS)
3. Extra Small (XS) warehouse with QAS enabled

The query itself targeted the store sales table, filtering on specific transaction details like quantity, coupon amount, and discount amounts across more than 19 TB of records.

![Query execution over the 19+ TB TPC-DS dataset](/assets/images/2026-12-31-how-to-speed-up-snowflake-queries-by-15x-without-upgrading-warehouse-size/shot_03_00-02-20.jpg)

Running this query on a vanilla Extra Small warehouse meant waiting for a single small instance to chew through 19 TB of data. Running it on an Extra Large warehouse sped things up dramatically, but at a steady burn rate of 16 credits per hour.

---

## Enabling QAS on an Extra Small Warehouse

Configuring QAS requires no changes to your existing SQL queries. You enable it directly at the warehouse level using two parameters:

```sql
CREATE OR REPLACE WAREHOUSE test_xs_qas WITH
  WAREHOUSE_SIZE = 'XSMALL'
  ENABLE_QUERY_ACCELERATION = TRUE
  QUERY_ACCELERATION_MAX_SCALE_FACTOR = 15;
```

![SQL configuration for enabling QAS and setting scale factor to 15](/assets/images/2026-12-31-how-to-speed-up-snowflake-queries-by-15x-without-upgrading-warehouse-size/shot_04_00-03-08.jpg)

Here is what these settings do:
* **`ENABLE_QUERY_ACCELERATION = TRUE`**: Instructs Snowflake to evaluate incoming queries and lease serverless compute for parallelizable parts of the plan.
* **`QUERY_ACCELERATION_MAX_SCALE_FACTOR = 15`**: Caps the maximum burst capacity. A scale factor of 15 means Snowflake can burst this XS warehouse up to roughly 15x compute power during a heavy scan—matching the capacity of an Extra Large warehouse.

This scale factor acts as a hard budget ceiling. You get Extra Large performance during the heaviest slices of the query, but even if QAS hits the maximum scale factor, your compute spend never exceeds what an Extra Large warehouse would have cost. When the burst phase finishes, billing drops right back to the XS rate of 1 credit per hour.

---

## What Makes a Query Eligible for QAS?

Within milliseconds of execution, Snowflake's query planner evaluates the query profile to determine if QAS can help.

![Query profile showing QAS parallel execution](/assets/images/2026-12-31-how-to-speed-up-snowflake-queries-by-15x-without-upgrading-warehouse-size/shot_05_00-04-08.jpg)

QAS provides the biggest gains under specific workload conditions:
* **Selective filters on unclustered columns:** In the benchmark, the query filtered for specific discount and coupon amounts. Because the table was not clustered on those columns, the warehouse had to scan almost the entire 19 TB dataset to find a small set of matching rows.
* **Large table scans:** Queries that spend most of their execution time reading micro-partitions from remote storage benefit immediately from being carved up across dozens of serverless workers.
* **Eliminating ad-hoc clustering costs:** Instead of maintaining expensive automatic clustering on columns that are only queried occasionally, you can let QAS handle the infrequent full-table scans.

---

## Benchmark Results: 30x Faster on an XS Warehouse

The final run times demonstrate just how effective serverless offloading can be:

![Final benchmark comparison: XS with QAS vs XL vs standard XS](/assets/images/2026-12-31-how-to-speed-up-snowflake-queries-by-15x-without-upgrading-warehouse-size/shot_06_00-05-15.jpg)

* **Extra Small (Baseline):** Would take dozens of minutes to grind through 19 TB sequentially.
* **Extra Large:** Powered through the scan in roughly 1 minute and 40 seconds, but burned 16 credits/hour the entire time the warehouse sat active.
* **Extra Small with QAS:** Scanned all 19+ TB in **1 minute and 43 seconds**—beating the standard XS warehouse by more than **30x** and matching the Extra Large warehouse's speed.

By leaning on temporary serverless compute only when scanning, the XS warehouse matched XL execution speeds while leaving baseline warehouse costs untouched for regular queries.

---

## Key Takeaways

* **Targeted Serverless Compute:** QAS dynamically assigns burst compute only to operations that can run in parallel (such as full table scans), leaving the rest of your workload at standard warehouse pricing.
* **Simple Two-Line Setup:** You can enable QAS on any warehouse with `ENABLE_QUERY_ACCELERATION = TRUE` and manage burst capacity with `QUERY_ACCELERATION_MAX_SCALE_FACTOR`.
* **Built-in Cost Ceilings:** The scale factor guarantees you never pay more than the equivalent higher warehouse tier, preventing surprise cloud bills.
* **Best on Unclustered Scans:** QAS shines on queries that scan large volumes of data to return a small percentage of rows, especially when filtering on unclustered columns.

---

*For full SQL examples and further technical details, check out the original walkthrough on [YouTube](https://www.youtube.com/watch?v=ScqF6h-duIM).*
