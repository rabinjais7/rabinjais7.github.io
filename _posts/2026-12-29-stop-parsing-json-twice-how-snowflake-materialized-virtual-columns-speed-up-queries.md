---
title: "Stop Parsing JSON Twice: How Snowflake Materialized Virtual Columns Speed Up Queries"
date: 2026-12-29
author: "Rabindra Jaiswal"
description: "Parsing JSON attributes and complex expressions over and over drives up compute costs and slows down queries. Materialized Virtual Columns solve this by evaluating expressions once at ingestion and storing the results directly in micro-partitions."
categories:
  - "Snowflake"
  - "SQL"
  - "Data-engineering"
  - "Json-optimization"
  - "Performance-tuning"
tags:
  - "snowflake"
  - "sql"
  - "data-engineering"
  - "json-optimization"
  - "performance-tuning"
source_url: "https://www.youtube.com/watch?v=RQDtGrFkU-4"
video_id: "RQDtGrFkU-4"
channel: "Snowflake Developers"
---

# Stop Parsing JSON Twice: How Snowflake Materialized Virtual Columns Speed Up Queries

Your data lands in your warehouse once. So why should your queries parse the exact same JSON payload every single time they run?

When you stream semi-structured data—like application logs, third-party webhook payloads, and clickstream events—into Snowflake `VARIANT` columns, repeated extraction quickly turns into a quiet compute sink. Every dashboard refresh and ad-hoc query that pulls `raw_payload:user_id::string` or parses a nested timestamp forces Snowflake to re-evaluate the raw structure from scratch.

Snowflake Product Manager Vignesh Siva walked through a clean solution to this pattern: **Materialized Virtual Columns**. Here is how they work, how they differ from materialized views, and how you can add them to an active table without breaking running pipelines.

---

## The Hidden Cost of Repeated JSON Extraction

Modern data architectures rely heavily on ingestion patterns where raw, schemaless records land directly into a table column. 

![The problem of repeated JSON parsing across streaming logs and API payloads](/assets/images/2026-12-29-stop-parsing-json-twice-how-snowflake-materialized-virtual-columns-speed-up-queries/shot_01_00-00-24.jpg)

While dumping raw JSON into a `VARIANT` column makes ingestion simple, reading that data repeatedly is expensive:

* **Repeated compute:** If dozens of queries filter on `payload:status::string`, Snowflake unpacks the JSON structure for every matched row on every query execution.
* **Sluggish query response:** Parsing semi-structured data on the fly consumes warehouse CPU cycles that could otherwise be used for joins and aggregations.
* **Higher cloud costs:** Repeated compute translates directly to longer warehouse runtimes and higher credit consumption.

Historically, teams tackled this by building downstream materialized views, dynamic tables, or custom transformation pipelines to pull out frequently accessed keys into standalone relational columns.

![Drawbacks of using materialized views and dynamic tables for JSON extraction](/assets/images/2026-12-29-stop-parsing-json-twice-how-snowflake-materialized-virtual-columns-speed-up-queries/shot_02_00-00-55.jpg)

While downstream tables solve the read latency issue, they create operational headaches:

1. **Maintenance overhead:** You now have extra database objects, DAG dependencies, and refresh schedules to monitor.
2. **Schema drift fragility:** The moment an upstream service introduces a new key or changes a payload structure, your downstream view or pipeline often breaks and needs to be rebuilt from scratch.

---

## What Are Materialized Virtual Columns?

A materialized virtual column is a table column derived from an expression, but unlike a standard virtual column, its result is **physically persisted** directly inside Snowflake's micro-partitions.

![Architecture diagram of Materialized Virtual Columns storing values in micro-partitions](/assets/images/2026-12-29-stop-parsing-json-twice-how-snowflake-materialized-virtual-columns-speed-up-queries/shot_03_00-01-18.jpg)

Instead of recalculating an expression during query execution, Snowflake follows a "store once, read many" approach:

1. When new data is written to the table, Snowflake computes the expression once at ingestion.
2. The evaluated result is stored alongside the rest of the table data in each micro-partition.
3. Subsequent queries reading that column treat it like a native, physical column—avoiding the overhead of parsing raw JSON.

This gives you the read performance and micro-partition pruning of a materialized view, but inside your existing table and without any extra pipelines to manage.

---

## Adding a Column with Zero Downtime

One of the biggest advantages of materialized virtual columns is how easy they are to implement. You can add one with a single `ALTER TABLE` statement using the `MATERIALIZED` keyword:

```sql
ALTER TABLE events 
ADD COLUMN user_id VARCHAR 
AS (raw_payload:user_id::string) MATERIALIZED;
```

![ALTER TABLE SQL syntax for adding a materialized virtual column](/assets/images/2026-12-29-stop-parsing-json-twice-how-snowflake-materialized-virtual-columns-speed-up-queries/shot_04_00-01-40.jpg)

Applying this change takes only a few seconds because it is purely a **metadata-only operation**:

* **No exclusive table locks:** Readers and writers continue working without interruption.
* **No ingestion downtime:** If you are streaming records using Snowpipe Streaming or Kafka, your writes keep flowing uninterrupted.
* **No mandatory upfront backfill:** You do not need to lock the table and run a massive update statement across billions of historical rows.

### How Historical Data Is Handled

What happens to rows that were ingested before you ran the `ALTER TABLE` command?

![How existing historical data and background processes handle materialized columns](/assets/images/2026-12-29-stop-parsing-json-twice-how-snowflake-materialized-virtual-columns-speed-up-queries/shot_05_00-02-15.jpg)

Snowflake handles historical data gracefully through a hybrid execution model:

* **On-the-fly read fallback:** When a query scans older micro-partitions created before the column was added, Snowflake evaluates the expression dynamically during query runtime.
* **Background convergence:** As background operations—such as automatic clustering, micro-partition compaction, or standard DML updates—rewrite older files over time, they automatically compute and physically write the materialized column values.

---

## Beyond JSON: Smarter Partition Pruning and Faster Regex

Materialized virtual columns are not limited to unpacking `VARIANT` data. They also provide significant gains for expensive SQL expressions, like regular expressions, substring parsing, or case conversions.

For example, if you frequently run queries with string filters like:

```sql
WHERE UPPER(status_code) = 'FAILED'
```

Normally, Snowflake has to run `UPPER()` against every record during the scan to determine matches. Materializing that expression computes the uppercase string at ingestion.

![Micro-partition pruning visualization with min and max metadata tracking](/assets/images/2026-12-29-stop-parsing-json-twice-how-snowflake-materialized-virtual-columns-speed-up-queries/shot_06_00-02-35.jpg)

More importantly, materialization unlocks **micro-partition pruning**.

For every micro-partition written, Snowflake automatically collects metadata, including the minimum and maximum values of each column. When an expression is materialized:

1. Snowflake records the `min` and `max` values of that computed expression inside the micro-partition metadata.
2. When a query filters against that expression (e.g., `WHERE status_code = 'FAILED'`), the query optimizer reads the metadata first.
3. Partitions that definitely do not contain the target value are completely skipped.

Fewer micro-partitions scanned means lower data transfer, less I/O, and substantially faster query results.

---

## Key Takeaways

* **Compute once, read many:** Materialized virtual columns evaluate expressions during ingestion and store the output physically inside micro-partitions.
* **Eliminates pipeline sprawl:** You get the performance of materialized views without creating extra tables, dynamic tables, or downstream sync jobs.
* **Metadata-only changes:** Adding a column takes seconds via `ALTER TABLE`, requires no table locks, and allows streaming ingestion to continue without pauses.
* **Built-in migration path:** Historical partitions evaluate expressions on read until background micro-partition rewrites store the physical values.
* **Smarter pruning:** Snowflake tracks min/max metadata on materialized expressions, allowing queries with regex or string transformations to prune unneeded micro-partitions effectively.

---

*For a hands-on walkthrough, check out the original video on the [Snowflake Developers YouTube channel](https://www.youtube.com/watch?v=RQDtGrFkU-4).*
