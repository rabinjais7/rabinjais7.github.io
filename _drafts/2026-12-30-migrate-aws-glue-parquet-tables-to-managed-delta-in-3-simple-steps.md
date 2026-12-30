---
title: "Migrate AWS Glue Parquet Tables to Managed Delta in 3 Simple Steps"
date: 2026-12-30
author: "Rabindra Jaiswal"
description: "A practical guide to taking an existing AWS Glue Parquet table, federating it with Unity Catalog, fixing SerDe provider errors, and converting it into a fully managed Delta table."
categories:
  - "Databricks"
  - "Unity Catalog"
  - "Delta Lake"
  - "AWS Glue"
  - "Data Migration"
tags:
  - "databricks"
  - "unity catalog"
  - "delta lake"
  - "aws glue"
  - "data migration"
source_url: "https://www.youtube.com/watch?v=0suBlnwHLUY"
video_id: "0suBlnwHLUY"
channel: "Databricks"
---

# Migrate AWS Glue Parquet Tables to Managed Delta in 3 Simple Steps

Migrating legacy data pipelines between platforms often turns into a high-stakes, all-or-nothing project. If your teams rely on an AWS Glue Data Catalog backed by Parquet files stored in Amazon S3, you might want the governance and performance of Databricks Unity Catalog without breaking existing dashboards or halting daily write jobs.

In a recent Databricks walkthrough, Solution Architects Ryan Cicak and Michael Saltzman demonstrated an incremental migration pattern. Instead of running a heavy batch job to rewrite all your S3 files up front, you can federate Glue tables into Unity Catalog, enable write capabilities in place, and smoothly promote them to managed Delta tables.

Here is how the transition works from end to end.

---

## Step 1: Federate AWS Glue in Unity Catalog (Zero-Copy Read)

The migration starts with zero data movement. Databricks Lakehouse Federation lets you mount an external catalog directly inside Unity Catalog so you can query your data where it currently lives.

To see the starting state, Ryan ran a baseline query using open-source Apache Spark against an existing Glue catalog table named `customers` under the `federation_demo` database:

![OSS Spark query showing Glue catalog baseline data](/assets/images/2026-12-30-migrate-aws-glue-parquet-tables-to-managed-delta-in-3-simple-steps/shot_01_00-02-05.jpg)

To make this Glue table visible inside Databricks, navigate to **Data Explorer > Connections** and create a new connection:

- **Connection Type:** Hive Metastore (Databricks uses this driver to interface with AWS Glue)
- **Region:** Your AWS region (for example, `us-east-1`)
- **Credential:** An AWS IAM role configured with trust policies and an external ID permitting Databricks access

![Creating an AWS Glue connection in Unity Catalog](/assets/images/2026-12-30-migrate-aws-glue-parquet-tables-to-managed-delta-in-3-simple-steps/shot_02_00-02-07.jpg)

Once the connection is active, create a foreign catalog in Unity Catalog (for example, `federation_glue_demo`) and link it to your Glue connection.

When configuring the catalog, pay close attention to the storage paths:
1. **Authorized Paths:** The S3 location where your raw table data files live.
2. **Storage Location:** A dedicated S3 path where Unity Catalog will store metadata.

![Configuring the foreign catalog and storage locations](/assets/images/2026-12-30-migrate-aws-glue-parquet-tables-to-managed-delta-in-3-simple-steps/shot_03_00-03-02.jpg)

> **Architectural Tip:** Keep the IAM roles and S3 paths separate for data access and catalog metadata storage. Isolating read permissions from metadata storage avoids accidental permission leaks across environments.

After saving and granting team privileges, the Glue databases and tables appear instantly in the Databricks Data Explorer. You can preview sample rows immediately with no ETL pipeline required:

![Viewing federated Glue tables in Unity Catalog data explorer](/assets/images/2026-12-30-migrate-aws-glue-parquet-tables-to-managed-delta-in-3-simple-steps/shot_04_00-05-05.jpg)

At this stage, the table is strictly **read-only**. Downstream analysts can start querying the data in Databricks SQL, while your original data producers continue writing to S3 undisturbed.

---

## Step 2: Fix Hive SerDe Metadata and Promote to an External Table

Foreign federated tables prevent accidental overwrites, but eventually you will want to write to this table from Databricks.

If you try to convert a foreign Glue table directly into an external table using `ALTER TABLE ... SET EXTERNAL`, Databricks will likely throw an error:

```text
Unsupported provider: hive
```

This error happens because AWS Glue frequently registers tables using legacy Hive Serializer/Deserializer (SerDe) definitions. Unity Catalog needs standard Spark table metadata before it can alter the storage format.

To fix this, add two table properties to the customer table metadata:

```sql
ALTER TABLE federation_glue_demo.federation_demo.customers
SET TBLPROPERTIES (
  'spark.sql.sources.provider' = 'parquet',
  'spark.sql.sources.schema' = '<json_schema_definition>'
);
```

![Configuring Spark SQL source provider table properties](/assets/images/2026-12-30-migrate-aws-glue-parquet-tables-to-managed-delta-in-3-simple-steps/shot_05_00-07-10.jpg)

With those properties in place, Databricks recognizes the table as standard Parquet. Now, run the conversion command:

```sql
ALTER TABLE federation_glue_demo.federation_demo.customers SET EXTERNAL;
```

This command upgrades the table from a read-only foreign catalog link into a read/write external table in Unity Catalog. The underlying data files remain in their original S3 bucket, but Databricks can now insert or update rows directly. 

Michael confirmed this by inserting 10 test records, bringing the row count from 500 up to 510:

```sql
INSERT INTO federation_glue_demo.federation_demo.customers
VALUES (...);
```

---

## Step 3: Convert to Delta and Promote to a Managed Table

Now that you have read and write permissions, you can take full advantage of Delta Lake's ACID transactions and optimization features.

### Convert Parquet to Delta In-Place

Instead of copying data to a new destination, run `CONVERT TO DELTA`:

```sql
CONVERT TO DELTA federation_glue_demo.federation_demo.customers;
```

In just a few seconds, Databricks inspects the existing Parquet files and constructs a `_delta_log` directory alongside them. You get immediate support for schema validation, time travel, and concurrent writes without paying the computational cost of rewriting the dataset.

### Promote to a Managed Table

The final phase is transferring lifecycle management entirely to Unity Catalog:

```sql
ALTER TABLE federation_glue_demo.federation_demo.customers SET MANAGED;
```

![Executing CONVERT TO DELTA and promoting table to managed](/assets/images/2026-12-30-migrate-aws-glue-parquet-tables-to-managed-delta-in-3-simple-steps/shot_06_00-08-35.jpg)

### Why Go Fully Managed?

External tables leave file management up to you. Managed tables, on the other hand, allow Unity Catalog to handle the underlying storage lifecycle automatically. This transition unlocks two major features:

- **Liquid Clustering:** Replaces rigid directory-based partitioning schemes with dynamic clustering that adapts to query filter patterns.
- **Predictive Optimization:** Databricks automatically monitors read/write velocity and runs background file compactions and cleanup (`OPTIMIZE` and `VACUUM`) without manual job orchestration.

---

## The Migration Pattern: Updating Producers and Consumers

When planning your migration, keep one critical operational detail in mind: **running `SET MANAGED` physically moves your data**.

When a table becomes managed, Unity Catalog transfers the underlying files out of your original Glue S3 folder and into the Unity Catalog root storage path. 

To prevent downtime, follow this migration sequence:

1. **Federate First:** Mount Glue tables as foreign catalogs. Let downstream teams begin testing Databricks SQL queries on the live Glue data without altering write pipelines.
2. **Promote to External:** Fix the SerDe properties and convert to external. This gives engineering teams read/write capabilities from Databricks while keeping data in the original S3 paths.
3. **Convert to Delta:** Add the Delta transaction log in-place.
4. **Repoint Ingestion and Promote to Managed:** Point your upstream producer jobs (such as streaming or micro-batch pipelines) to the new Unity Catalog target, update your downstream BI tools, and run `ALTER TABLE ... SET MANAGED`.

---

## Key Takeaways

- **No upfront data copying:** Lakehouse Federation lets you mount AWS Glue databases in minutes, giving Databricks users read-only access to existing Parquet files without duplicating data.
- **Fix legacy SerDe metadata:** When encountering the `unsupported provider hive` error, set `spark.sql.sources.provider = 'parquet'` along with the JSON schema in the table properties.
- **Upgrade in stages:** Moving from *Foreign* (read-only) &rarr; *External* (read/write in original location) &rarr; *Managed Delta* (UC-governed storage) ensures you can test at each step with zero production disruption.
- **Mind file locations:** Promoting a table to managed relocates its underlying data files into Unity Catalog storage, so coordinate the timing with updates to upstream producers and downstream consumers.

---

*Source: [Migrate from Foreign Parquet to Managed Delta in 3 simple steps](https://www.youtube.com/watch?v=0suBlnwHLUY) by Databricks.*
