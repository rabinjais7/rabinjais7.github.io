---
title: "How to Connect Open-Source Spark to Databricks Unity Catalog via Iceberg REST"
date: 2026-12-30
author: "Rabindra Jaiswal"
description: "Learn how to use Databricks Unity Catalog's built-in Apache Iceberg REST Catalog endpoint to query, create, and write tables using a local, open-source Spark SQL instance."
categories:
  - "Apache Iceberg"
  - "Unity Catalog"
  - "Apache Spark"
  - "Databricks"
  - "Lakehouse"
tags:
  - "apache iceberg"
  - "unity catalog"
  - "apache spark"
  - "databricks"
  - "lakehouse"
source_url: "https://www.youtube.com/watch?v=IusbZuc-olw"
video_id: "IusbZuc-olw"
channel: "Databricks"
---

# How to Connect Open-Source Spark to Databricks Unity Catalog via Iceberg REST

For a long time, using a data catalog often meant choosing between tight platform integration and open-source freedom. If you stored your table metadata inside a cloud vendor's catalog, querying or modifying those tables from an external engine usually involved proprietary drivers, custom connectors, or complex syncing pipelines.

Databricks addressed this friction by embedding a native Apache Iceberg REST Catalog (IRC) endpoint directly into Unity Catalog. In a practical walk-through, Databricks Solutions Architect Ryan Cicak demonstrates what this means in practice: you can point a stock, open-source Apache Spark engine running on your laptop right at Unity Catalog, run standard SQL queries, create new Iceberg tables, and write records without vendor lock-in.

Here is a step-by-step breakdown of how it works.

---

## Why the Iceberg REST Catalog in Unity Catalog Matters

The Apache Iceberg REST Catalog specification standardizes how data engines talk to catalog servers. Instead of requiring specialized database drivers, any engine that speaks Iceberg REST—whether it is open-source Spark, Trino, DuckDB, or StarRocks—can discover schemas, read table metadata, and commit transactions over standard HTTP.

Because Unity Catalog exposes this REST endpoint natively, it treats third-party engines as first-class citizens. You get centralized governance, unified access control, and auditing across your lakehouse, while your engineers retain the flexibility to compute on whatever engine suits their workload.

---

## Configuring the Connection String and OAuth 2 Credentials

Connecting an external engine to Unity Catalog requires two primary elements:
1. The catalog endpoint URL.
2. An OAuth 2 token mapped to a service principal with proper catalog permissions.

The endpoint follows a predictable pattern across Databricks workspaces:

```text
https://<workspace-url>/api/2.1/unity-catalog/iceberg-rest
```

To authenticate, you supply an OAuth 2 client ID and client secret linked to a service principal configured in your Databricks account. The token exchange happens via the standard `/oidc/v1/token` endpoint.

![IRC connection parameters and Spark configurations](/assets/images/2026-12-30-how-to-connect-open-source-spark-to-databricks-unity-catalog-via-iceberg-rest/shot_01_00-02-25.jpg)

In Ryan's setup, these properties are packaged into a simple bash script that exports the catalog type (`spark.sql.catalog.<catalog-name> = org.apache.iceberg.spark.SparkCatalog`), the catalog implementation (`REST`), the catalog URI, and the OAuth credentials before launching `spark-sql`.

---

## Querying Unity Catalog from Local OSS Spark SQL

Before running commands from the terminal, taking a look at Databricks Catalog Explorer establishes our baseline. The workspace shows an existing catalog (`cicak_test_catalog`) and a `default` schema containing a set of pre-existing tables.

![Databricks Catalog Explorer baseline view](/assets/images/2026-12-30-how-to-connect-open-source-spark-to-databricks-unity-catalog-via-iceberg-rest/shot_02_00-03-05.jpg)

Once Ryan launches open-source Spark SQL locally on his MacBook using the exported connection flags, he runs:

```sql
SHOW TABLES;
```

The output in the terminal mirrors the exact tables visible inside the Databricks UI.

![Local Spark SQL terminal running SHOW TABLES](/assets/images/2026-12-30-how-to-connect-open-source-spark-to-databricks-unity-catalog-via-iceberg-rest/shot_03_00-03-55.jpg)

Running a standard `SELECT * FROM abcdefg` in the local terminal pulls the records immediately. Running the identical query in a Databricks SQL notebook returns the exact same three rows. The open-source Spark engine reads the underlying Parquet files directly through the metadata delivered by Unity Catalog's REST endpoint.

---

## Creating New Iceberg Tables via External Spark

Interoperability is not just about reading data; external engines can also manage data definitions. From the local Spark SQL shell, Ryan runs a standard DDL statement:

```sql
CREATE TABLE test (
  id INT,
  name STRING
) USING iceberg;
```

![Executing CREATE TABLE in local Spark SQL terminal](/assets/images/2026-12-30-how-to-connect-open-source-spark-to-databricks-unity-catalog-via-iceberg-rest/shot_04_00-05-35.jpg)

The command executes instantly. When you switch back over to the Databricks Catalog Explorer, the `test` table appears immediately in the schema list.

![Newly created table in Databricks UI showing service principal owner](/assets/images/2026-12-30-how-to-connect-open-source-spark-to-databricks-unity-catalog-via-iceberg-rest/shot_05_00-05-55.jpg)

Notice the governance details captured in the UI:
- **Table Format:** Iceberg
- **Owner:** The service principal associated with the OAuth credentials, rather than a human user account.

This automated attribution ensures that even when jobs run outside Databricks on developer laptops or remote Kubernetes clusters, the catalog maintains an accurate audit trail.

---

## Inserting Records and Verifying Synchronization

To test writes, Ryan executes an `INSERT INTO` statement directly from the local open-source Spark prompt:

```sql
INSERT INTO test VALUES
  (0, 'Rupert'),
  (1, 'Nigel');
```

Local Spark writes the data files and commits the new snapshot back to Unity Catalog via the REST API. 

![Query results showing inserted data in local terminal and Databricks](/assets/images/2026-12-30-how-to-connect-open-source-spark-to-databricks-unity-catalog-via-iceberg-rest/shot_06_00-07-05.jpg)

Querying the `test` table in Databricks displays `Rupert` and `Nigel` right away. There is no cache invalidation step, sync delay, or manual catalog refresh needed.

---

## Key Takeaways

- **Built-in Open Standard:** Unity Catalog provides a native Apache Iceberg REST Catalog endpoint at `/api/2.1/unity-catalog/iceberg-rest`.
- **Zero Proprietary Drivers:** Any tool or engine with an Iceberg REST catalog connector can query and write to Unity Catalog out of the box.
- **Enterprise-Grade Auth:** External engines authenticate securely through OAuth 2 using service principal credentials, keeping your data perimeter secure.
- **Full DDL & DML Support:** External engines can create tables (`USING iceberg`), insert rows, and manage metadata just like native Databricks clusters.
- **Unified Governance:** Third-party compute activities remain fully audited, tagged, and permission-controlled under a single catalog.

---

*Source: [Databricks YouTube Channel](https://www.youtube.com/watch?v=IusbZuc-olw), presented by Ryan Cicak.*
