---
title: "Inside Apache Iceberg V3 on Databricks: Semi-Structured Ingestion, Concurrent Writes, and True Portability"
date: 2026-12-30
author: "Rabindra Jaiswal"
description: "A practical walkthrough of Apache Iceberg V3 on Databricks, covering native JSON ingestion via the VARIANT type, lock-free row-level concurrency, and querying data from vanilla open-source Spark using Unity Catalog credential vending."
categories:
  - "Apache Iceberg"
  - "Databricks"
  - "Lakehouse"
  - "Spark"
  - "Unity Catalog"
  - "Data Engineering"
tags:
  - "apache iceberg"
  - "databricks"
  - "lakehouse"
  - "spark"
  - "unity catalog"
  - "data engineering"
source_url: "https://www.youtube.com/watch?v=keJAI2BIsaU"
video_id: "keJAI2BIsaU"
channel: "Databricks"
---

# Inside Apache Iceberg V3 on Databricks: Semi-Structured Ingestion, Concurrent Writes, and True Portability

Most real-world data pipelines inevitably run into two painful problems: messy, evolving schemas and concurrency bottlenecks.

Consider an everyday scenario: Lumina Technologies runs training programs and collects attendee feedback. These responses land as JSON files in an Amazon S3 bucket. Because submissions come from different apps and legacy systems, no two payloads look exactly alike. One user submits a single text comment, another includes nested category sub-ratings, and a third adds mobile device metadata. 

Traditionally, dealing with this meant choosing between two bad options: write brittle schema evolution rules that constantly break, or dump raw JSON strings into a column and pay a heavy query performance penalty later.

Databricks recently walked through an end-to-end architecture demonstrating how **Apache Iceberg V3** addresses these exact headaches—from ingestion to BI reporting, all the way to querying the same table using an external, open-source Spark session.

---

## 1. Semi-Structured Ingestion Without Schema Fragility: The `VARIANT` Type

Iceberg V3 introduces native support for the `VARIANT` data type. Instead of forcing you to flatten ragged JSON structures or define rigid schemas upfront, `VARIANT` stores semi-structured payloads directly in an efficient binary format.

```sql
CREATE TABLE feedback_iceberg (
  submission_id STRING,
  session_id STRING,
  attendee_id STRING,
  submitted_at TIMESTAMP,
  rating INT,
  review_data VARIANT
)
USING ICEBERG;
```

![Iceberg V3 table creation showing the VARIANT column type](/assets/images/2026-12-30-inside-apache-iceberg-v3-on-databricks-semi-structured-ingestion-concurrent-writes-and-true/shot_01_00-00-50.jpg)

Using Databricks Auto Loader, new JSON files arriving in S3 are ingested directly into this table. Auto Loader takes care of file discovery and incremental checkpointing, while the `review_data` column absorbs whatever nested fields happen to show up in each payload.

---

## 2. Querying Ragged Data with Plain SQL Dot Notation

Once the data is ingested, downstream analysts do not need custom JSON parsing functions or complex explode expressions. You can query nested properties using straightforward dot notation.

```sql
SELECT
  submission_id,
  review_data.comments AS attendee_comments,
  CAST(review_data.sub_ratings.content_quality AS INT) AS content_quality_score,
  review_data.tags[0] AS primary_tag
FROM feedback_iceberg;
```

![SQL query using dot notation to query semi-structured VARIANT data](/assets/images/2026-12-30-inside-apache-iceberg-v3-on-databricks-semi-structured-ingestion-concurrent-writes-and-true/shot_02_00-01-16.jpg)

If a field is missing from a specific row, SQL returns `NULL` rather than failing the job. When a nested field does exist, you can cast it into standard scalar types (like `INT` or `DOUBLE`) on the fly. 

This gives you the flexibility of a document store paired with the performance and rigor of a columnar lakehouse format.

---

## 3. Row-Level Concurrency: Running Updates and Appends at the Same Time

Data pipelines regularly suffer from commit collisions. Imagine an ingestion job is writing a new batch of 30 feedback records into your table. At the same moment, a data steward spots bad data: a legacy integration sent scores on a 1-to-10 scale instead of the standard 1-to-5 scale, so ratings of 7, 8, and 9 need to be adjusted via a `MERGE` statement.

In older table formats, writing while updating would trigger an optimistic concurrency conflict. One of the jobs would fail, requiring retries or strict queue management.

![Concurrent execution of INSERT and MERGE statements](/assets/images/2026-12-30-inside-apache-iceberg-v3-on-databricks-semi-structured-ingestion-concurrent-writes-and-true/shot_03_00-02-37.jpg)

Iceberg V3 introduces **row-level concurrency**. Because the update modifies older, existing records while the insert only writes new rows, the engine commits both transactions simultaneously without lock contention. 

Both the 30 new rows and the cleanup query succeed together, bringing the table cleanly from 150 to 180 valid rows with no scores above 5. Writers no longer block other writers.

---

## 4. Serving Fresh Analytics with Incremental Materialized Views

To serve analytics without running heavy aggregations over the raw data repeatedly, you can place a materialized view on top of the Iceberg table.

```sql
CREATE MATERIALIZED VIEW feedback_summary AS
SELECT
  session_id,
  COUNT(submission_id) AS total_feedback,
  AVG(rating) AS avg_rating,
  AVG(CAST(review_data.sub_ratings.content_quality AS INT)) AS avg_quality
FROM feedback_iceberg
GROUP BY session_id;
```

![AI/BI dashboard powered by incremental materialized views](/assets/images/2026-12-30-inside-apache-iceberg-v3-on-databricks-semi-structured-ingestion-concurrent-writes-and-true/shot_04_00-03-18.jpg)

When this view powers a Databricks AI/BI dashboard, updates propagate automatically. As new batches arrive, the materialized view processes only the incremental changes rather than rescanning the whole history. The downstream charts refresh immediately with zero manual maintenance.

---

## 5. Multi-Engine Portability: Vanilla Spark via the Iceberg REST Catalog

A major promise of open data formats is avoiding vendor lock-in. If your organization has other data processing jobs running outside Databricks—such as an Amazon EMR cluster, an on-premises Hadoop environment, or a local developer machine—those engines should be able to read and write the exact same tables.

To prove this works without proprietary hooks, you can launch a vanilla, open-source Apache Spark session equipped only with the standard open-source `iceberg-spark-runtime` JAR.

```bash
spark-shell \
  --packages org.apache.iceberg:iceberg-spark-runtime-3.5_2.12:1.5.0 \
  --conf spark.sql.catalog.uc=org.apache.iceberg.spark.SparkCatalog \
  --conf spark.sql.catalog.uc.catalog-impl=org.apache.iceberg.rest.RESTCatalog \
  --conf spark.sql.catalog.uc.uri=https://<workspace-id>.databricks.com/api/2.1/unity-catalog/iceberg \
  --conf spark.sql.catalog.uc.credential=<service-principal-oauth-token>
```

![Vanilla open-source Spark session connecting via Iceberg REST Catalog](/assets/images/2026-12-30-inside-apache-iceberg-v3-on-databricks-semi-structured-ingestion-concurrent-writes-and-true/shot_05_00-04-05.jpg)

Once authenticated via OAuth 2, the open-source Spark session lists the Unity Catalog schema and executes the exact same analytical queries that were run inside Databricks.

### How Credential Vending Works

How does an external Spark cluster read raw Parquet files from an S3 bucket without needing static AWS access keys or hardcoded IAM credentials?

The answer is **Unity Catalog credential vending**.

![Architecture diagram illustrating Unity Catalog governance and credential vending](/assets/images/2026-12-30-inside-apache-iceberg-v3-on-databricks-semi-structured-ingestion-concurrent-writes-and-true/shot_06_00-04-50.jpg)

1. The external compute engine requests access to a table using the standard Iceberg REST Catalog specification.
2. Unity Catalog checks table-level permissions for that service principal.
3. If approved, Unity Catalog generates and vends a **temporary, scoped cloud storage token** valid only for the paths needed by that specific table.
4. The client reads the Parquet data directly from S3 using that short-lived credential.

You maintain centralized governance in one place, avoid distributing static IAM keys across your organization, and ensure your data remains accessible to any tool that speaks open Iceberg.

---

## Key Takeaways

* **Flexible Ingestion:** Iceberg V3's `VARIANT` type allows heterogeneous JSON payloads to be ingested without flattening or fragile schema drift fixes.
* **Dot-Notation Access:** Semi-structured fields can be traversed and cast directly inside standard SQL queries without custom parsing code.
* **True Concurrent Writes:** Row-level concurrency means real-time data ingestion and maintenance tasks (like `MERGE` corrections) can commit at the same time without locking each other out.
* **Fast Dashboards:** Incremental materialized views keep aggregate dashboard metrics up-to-date automatically as new files arrive.
* **Zero Lock-In:** Unity Catalog implements the open Iceberg REST Catalog API and vends temporary storage credentials, letting vanilla open-source engines like Apache Spark read data directly from cloud storage.

---

*Source: [Apache Iceberg V3 on Databricks: From Ingestion to Analytics](https://www.youtube.com/watch?v=keJAI2BIsaU), published by Databricks.*
