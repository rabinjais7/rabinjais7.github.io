---
title: "Why the Creator of Delta Lake Wants You to Stop Writing Procedural ETL"
date: 2026-12-30
author: "Rabindra Jaiswal"
description: "Michael Armbrust explains why traditional procedural data pipelines break down at scale, and how Spark Declarative Pipelines (SDP) and Lakeflow let you declare target tables while the engine automates incremental execution, recovery, and CDC."
categories:
  - "Spark"
  - "Delta Lake"
  - "Lakeflow"
  - "ETL"
  - "Data Engineering"
  - "Dbt"
tags:
  - "spark"
  - "delta lake"
  - "lakeflow"
  - "etl"
  - "data engineering"
  - "dbt"
source_url: "https://www.youtube.com/watch?v=Po-6sHFJBl4"
video_id: "Po-6sHFJBl4"
channel: "Databricks"
---

# Why the Creator of Delta Lake Wants You to Stop Writing Procedural ETL

For over a decade, building a production data pipeline has felt more like plumbing than data engineering. 

Instead of telling your platform what final dataset you need—like an aggregated customer summary or a deduplicated fact table—you spend your time scripting the exact steps to build it. You write scripts that read files from cloud storage, manually loop through partitions, track checkpoints, configure retry policies, and pray that late-arriving records don't poison your downstream tables.

Michael Armbrust, the creator of Spark SQL, the Catalyst optimizer, and Delta Lake, believes this procedural approach is fundamentally broken. In a conversation with Databricks hosts Youssef Mrini and Alexandra Chashchina, Armbrust unpacked **Spark Declarative Pipelines (SDP)**—an open-source framework contributed to Apache Spark—and **Lakeflow**, its managed counterpart in Databricks.

His core premise is straightforward: you should declare what data should exist, and the engine should figure out how to materialize, optimize, and recover it.

---

## The Evolution from Procedural Plumbing to Declarative ETL

Most existing data pipelines are procedural. If you use a notebook or a PySpark script, you write an imperative series of commands: *read this directory, cast this column, join these two DataFrames, overwrite that partition*. 

When an upstream source changes format or a cluster dies mid-write, your script has no built-in awareness of the broader dependency graph. You are on the hook for manual cleanup, checkpoint surgery, and partial-write repairs.

![Michael Armbrust introducing the declarative philosophy of SDP](/assets/images/2026-12-30-why-the-creator-of-delta-lake-wants-you-to-stop-writing-procedural-etl/shot_01_00-01-30.jpg)

Declarative data engineering flips that responsibility. 

Instead of scripting each mechanical action, you define tables as standalone targets using SQL or Python DataFrame transformations. The engine inspects table dependencies, figures out execution order, handles retries, and computes incremental updates on its own.

Think of it like modern container orchestration. You do not manually write shell scripts that run on bare metal servers to restart crashed web processes; you declare your desired container state in Kubernetes and let the orchestrator maintain that state. SDP applies that same thinking to data tables.

---

## Under the Hood: Enzyme, Materialized Views, and Streaming Parity

When SDP was initially conceived (originally evolving out of Delta Live Tables), the early focus was simplifying real-time streaming jobs. Streaming required massive operational toil: managing query listeners, configuring state stores, and babysitting checkpoint directories. 

However, pure streaming logic often limits what you can express. Complex outer joins, deduplication, and slowly changing dimensions become difficult when bound by streaming watermarks.

![Discussion of the Enzyme optimizer and materialized views](/assets/images/2026-12-30-why-the-creator-of-delta-lake-wants-you-to-stop-writing-procedural-etl/shot_02_00-05-30.jpg)

To solve this, SDP shifted toward **materialized views** powered by an incremental optimizer called **Enzyme**. 

Enzyme sits on top of Apache Spark's Catalyst optimizer. Traditional query optimizers ask: *"How do I compute this query once from scratch?"* Enzyme instead asks: *"Given that I already computed this answer yesterday, how do I update it efficiently using only the new data that landed today?"*

Consider an account balance ledger. In a traditional batch pipeline, recalculating daily balances often means re-summing transaction logs from day zero, which gets progressively more expensive. With Enzyme, the engine inspects the query structure and updates the existing materialized balance table using incoming change feeds, guaranteeing the exact same mathematical result as a full recompute without the runtime cost.

### How SDP Differs from dbt Core

Many data teams use dbt Core for declarative table modeling, but Armbrust points out a significant architectural distinction when it comes to incremental updates.

![Comparison breakdown between SDP and dbt Core templating](/assets/images/2026-12-30-why-the-creator-of-delta-lake-wants-you-to-stop-writing-procedural-etl/shot_03_00-08-35.jpg)

In dbt, incrementalization relies on Jinja templating. You write conditional blocks like `{% if is_incremental() %}` and must manually designate a monotonic sequence column (such as `updated_at`) to filter new rows. You essentially write the procedural fallback logic yourself inside embedded Python templates.

SDP removes that templating layer. You write standard SQL or DataFrame code without incremental branching logic. The engine inspects the source tables, extracts change feeds under the hood, and applies the necessary changes directly to the target.

---

## Language Flexibility: SQL Simplicity and Python Power

Data teams often debate whether declarative frameworks are meant for SQL-first analysts or Python-oriented data engineers. Armbrust emphasizes that SDP supports both:

* **Pure SQL for Simplicity:** Writing `CREATE MATERIALIZED VIEW` yields an automated, incremental pipeline without touching infrastructure settings.
* **PySpark Decorators for Metaprogramming:** If you need to generate hundreds of staging tables dynamically across disparate API endpoints, you can loop over metadata configurations in Python and use SDP decorators to construct the pipeline.

```python
import dlt
from pyspark.sql.functions import col

@dlt.table(
    comment="Cleaned orders dataset"
)
def clean_orders():
    return (
        dlt.read("raw_orders")
        .filter(col("order_status") != "CANCELLED")
    )
```

Declarative pipelines also serve as a cleaner target for AI-generated code. When an LLM writes 200 lines of procedural PySpark, verifying whether edge cases, partition overwrites, and state management are handled correctly is difficult. When an LLM writes declarative SQL table statements, inspecting the logic and verifying correctness takes seconds.

### Escape Hatches for Complex Logic

A common concern with declarative frameworks is the loss of flexibility. Turing-complete languages like Python let you build arbitrary custom routines; purely declarative frameworks intentionally constrain syntax to enable query optimization.

To avoid hitting a wall, SDP provides escape hatches:
1. **`foreachBatch`:** Lets you run arbitrary Spark routines against each incoming micro-batch.
2. **SDP Hooks and Tasks:** An upcoming mechanism allowing custom Python functions to hook directly into the declarative dependency graph. This lets you run custom external alerts or specialized processing steps while letting the pipeline coordinate execution order and failure handling.

---

## Production Resilience: Auto CDC and One-Click Rewind

Writing merge logic for Change Data Capture (CDC) feeds is historically error-prone. A typical handwritten `MERGE INTO` statement looks simple in staging, but subtle race conditions emerge when updates and deletes arrive out of order from streaming message brokers.

![Explanation of Auto CDC and Bitemporal SCD Type 2](/assets/images/2026-12-30-why-the-creator-of-delta-lake-wants-you-to-stop-writing-procedural-etl/shot_05_00-25-30.jpg)

SDP replaces brittle merge scripts with **Auto CDC**, which natively supports:
* **SCD Type 1:** Automatically mirrors updates in place, reconciling out-of-order records so the table always reflects the true latest state.
* **SCD Type 2:** Maintains complete historical audit trails by appending row validity intervals (`start_date` and `end_date`).
* **Bitemporal SCD Type 2:** Tracks both the event timestamp (when the action occurred in the real world) and the system timestamp (when your database learned about it), crucial for financial audits and regulated reporting.

Instead of writing hundreds of lines of merge join conditions, you specify the pattern declaratively (for example, `STORED AS SCD TYPE 2`), and the engine handles the underlying state machine.

### Recovering from Schema Drift with Pipeline Rewind

One of the worst operational headaches in streaming pipelines occurs when an upstream client silently changes a payload schema—like altering a timestamp format from ISO-8601 to an epoch integer.

Bad data flows through your downstream tables before anyone notices. Fixing the code is only half the battle; you still have to clean corrupted tables, roll back streaming checkpoints, and manually reinject lost events.

![Deep dive into Pipeline Rewind and Replay recovery](/assets/images/2026-12-30-why-the-creator-of-delta-lake-wants-you-to-stop-writing-procedural-etl/shot_04_00-18-25.jpg)

SDP addresses this with **Pipeline Rewind and Replay**. Because the platform coordinates both Delta Lake transaction logs and streaming checkpoints, it can perform a synchronized rollback across the entire DAG to a globally consistent snapshot. 

You fix your parsing transformation, click rewind, and the engine reprocesses the corrected stream forward without requiring manual storage intervention.

---

## Testing, Observability, and Future Scale

In standard PySpark pipelines, debugging often involves temporary `print()` or `.collect()` statements. While handy in a local terminal, adding these to production jobs triggers heavy cluster computation, slows throughput, and creates zero persistent audit history.

SDP replaces ad-hoc print debugging with declarative **Expectations**:

```sql
CONSTRAINT valid_amount EXPECT (amount > 0) ON VIOLATION DROP ROW
```

Under the hood, the engine injects an `OBSERVE` operator directly into the Spark Catalyst query plan. It collects real-time data quality metrics during the main execution pass with near-zero overhead. If a row violates a rule, SDP can log provenance metadata—retaining the original malformed string for debugging—without halting the pipeline.

![Future roadmap: Spark Connect and multi-cluster automated scaling](/assets/images/2026-12-30-why-the-creator-of-delta-lake-wants-you-to-stop-writing-procedural-etl/shot_06_00-32-25.jpg)

Looking ahead, the SDP roadmap is addressing multi-cluster scaling using **Spark Connect** and serverless infrastructure. 

Today, data engineers must balance pipeline size against Spark driver memory limits. In the future, the SDP control plane will automatically partition massive declarative DAGs across multiple physical clusters. If a pipeline contains 10,000 tables, the framework will bin-pack small workloads and distribute heavy transformation layers dynamically without requiring engineers to manually carve their pipelines into separate projects.

---

## Key Takeaways

* **Declare the "what", not the "how":** Shift away from manual partition overwrites, retry loops, and checkpoint directories. Let the engine orchestrate execution based on table relationships.
* **Enzyme automates incremental computation:** By inspecting query trees, Enzyme updates materialized views using change feeds while preserving standard batch SQL results.
* **No more brittle merge logic:** Auto CDC handles out-of-order records and maintains SCD Type 1, Type 2, and bitemporal history with simple configuration directives.
* **Fast recovery with Pipeline Rewind:** When upstream schema drift breaks production, rewind simultaneously rolls back Delta transaction logs and checkpoints to a consistent point in time.
* **Safe escape hatches:** Features like `foreachBatch` and upcoming SDP hooks allow teams to drop into custom Python whenever declarative abstractions are not enough.

---

*Source: [Databricks YouTube Channel — Why the Creator of Delta Lake Says: Stop Writing ETL](https://www.youtube.com/watch?v=Po-6sHFJBl4)*
