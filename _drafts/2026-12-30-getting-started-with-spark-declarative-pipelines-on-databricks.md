---
title: "Getting Started with Spark Declarative Pipelines on Databricks"
date: 2026-12-30
author: "Rabindra Jaiswal"
description: "Learn how Spark declarative pipelines simplify ETL in Databricks by turning standard Python functions into a managed medallion architecture with built-in data quality checks."
categories:
  - "Databricks"
  - "Apache Spark"
  - "Data Engineering"
  - "Delta Live Tables"
  - "ETL"
tags:
  - "databricks"
  - "apache spark"
  - "data engineering"
  - "delta live tables"
  - "etl"
source_url: "https://www.youtube.com/watch?v=bsPBdKnZkr0"
video_id: "bsPBdKnZkr0"
channel: "Databricks"
---

# Getting Started with Spark Declarative Pipelines on Databricks

Building production ETL pipelines often comes with a lot of boilerplate. Between configuring orchestration schedules, managing state, handling failures, and verifying data quality, writing the actual transformation logic can feel like the smallest part of the job.

Spark declarative pipelines (the syntax behind Delta Live Tables) flip that dynamic. Instead of writing step-by-step instructions on *how* to run your cluster or schedule your tasks, you write Python functions declaring *what* data transformations you want. Spark handles the orchestration, execution order, and lineage tracking behind the scenes.

In a short hands-on tutorial from Databricks, the team demonstrated how this works by building an end-to-end Medallion pipeline—Bronze, Silver, and Gold—using minimal code.

---

## What Are Declarative Pipelines?

In a traditional imperative pipeline, you are responsible for everything: triggering reads, writing to storage formats, wiring up checkpoints, and specifying execution order. If Table C depends on Table B, you have to ensure Table B finishes successfully first.

With declarative pipelines, you write plain Python functions that return DataFrames and annotate them with decorators like `@dp.table`. 

![Declarative pipeline definition concept overview](/assets/images/2026-12-30-getting-started-with-spark-declarative-pipelines-on-databricks/shot_01_00-00-23.jpg)

The framework parses your code, detects which tables read from which upstream sources, and automatically builds an execution graph. You define the end state, and the runtime figures out the optimal path to get there.

---

## Ingesting Raw Streams: The Bronze Layer

The Medallion architecture starts with the **Bronze layer**, which stores raw, unmodified data ingested directly from external sources.

In the example walk-through, raw telemetry streams are pulled into Bronze from cloud storage.

![Bronze layer streaming ingestion code snippet](/assets/images/2026-12-30-getting-started-with-spark-declarative-pipelines-on-databricks/shot_02_00-00-38.jpg)

Here is what that looks like conceptually:

```python
import dlt as dp

@dp.table
def bronze_telemetry_raw():
    return (
        spark.readStream
        .format("cloudFiles")
        .option("cloudFiles.format", "json")
        .load("/mnt/raw-telemetry/")
    )
```

Adding `@dp.table` tells Databricks to manage this function as a managed pipeline table. You don't have to write `.writeStream.start()`, manage checkpoint directories manually, or configure retry policies. The platform manages table creation and ongoing stream checkpoints for you.

---

## Enforcing Data Quality: The Silver Layer

Once raw telemetry lands in Bronze, the next step is cleaning, validating, and enriching it in the **Silver layer**.

Bad data—like records with null timestamps, missing device IDs, or impossible sensor readings—can corrupt downstream reports. Declarative pipelines solve this using built-in quality rules called expectations.

![Silver layer data quality rule with expect_all_or_drop](/assets/images/2026-12-30-getting-started-with-spark-declarative-pipelines-on-databricks/shot_03_00-00-55.jpg)

With rules like `dp.expect_all_or_drop`, you set expectations directly above your function:

```python
rules = {
    "valid_device_id": "device_id IS NOT NULL",
    "positive_reading": "reading_value >= 0"
}

@dp.table
@dp.expect_all_or_drop(rules)
def silver_telemetry_cleaned():
    return (
        dp.read_stream("bronze_telemetry_raw")
        .join(dp.read("dim_devices"), "device_id")
    )
```

If a row violates any condition in your dictionary, Databricks automatically drops that row and records the failure metrics in pipeline logs. You can also configure rules to warn or fail the entire pipeline depending on your business requirements.

---

## Aggregating Insights: The Gold Layer

The **Gold layer** powers final dashboards, analytics, and business intelligence models. Tables here are typically joined and aggregated along specific business dimensions.

*[Visual note: Gold layer aggregation code referencing Silver tables]*

To build a Gold table, you simply query the validated Silver tables using `dp.read()`:

```python
@dp.table
def gold_device_daily_summary():
    return (
        dp.read("silver_telemetry_cleaned")
        .groupBy("device_id", "date")
        .agg({"reading_value": "avg"})
    )
```

Because your code directly references upstream table names through the declarative API, the framework automatically understands that this table depends on `silver_telemetry_cleaned`.

---

## Visualizing the Complete Data Flow Graph

One of the biggest advantages of writing declarative pipelines is the automatic execution graph. You do not need to maintain separate Airflow DAG files or third-party workflow diagrams.

*[Visual note: Databricks visual pipeline graph showing end-to-end data lineage]*

When you deploy your pipeline, Databricks reads the function references and draws an interactive Directed Acyclic Graph (DAG) directly in your workspace. You can watch records flow in real time from cloud files through Bronze ingestion, into Silver quality filtering, and straight into your Gold aggregates.

---

## Key Takeaways

- **Less orchestration boilerplate:** Defining tables with `@dp.table` lets the runtime handle streaming checkpoints, state stores, and update schedules automatically.
- **Built-in data validation:** Using expectations like `dp.expect_all_or_drop` keeps corrupted data out of analytical datasets without writing custom quarantine scripts.
- **Automatic dependency resolution:** Databricks tracks references between tables to determine the correct execution order and renders a visual lineage graph out of the box.

---

*This article is based on the Databricks tutorial ["Spark Declarative Pipelines Tutorial | Hands-On Challenge Day 2/12"](https://www.youtube.com/watch?v=bsPBdKnZkr0).*

## Additional Visuals from the Video

![Gold layer aggregation code referencing Silver tables (01:08)](/assets/images/2026-12-30-getting-started-with-spark-declarative-pipelines-on-databricks/shot_04_00-01-08.jpg)

![Databricks visual pipeline graph showing end-to-end data lineage (01:19)](/assets/images/2026-12-30-getting-started-with-spark-declarative-pipelines-on-databricks/shot_05_00-01-19.jpg)
