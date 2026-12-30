---
title: "How to Serve Lakehouse Data to Postgres Apps with Databricks Synced Tables"
date: 2026-12-30
author: "Rabindra Jaiswal"
description: "Databricks Lakebase synced tables offer managed reverse ETL that mirrors Delta tables into Postgres with sub-10-second lag and sub-millisecond query performance."
categories:
  - "Databricks"
  - "Lakebase"
  - "Postgres"
  - "Data-engineering"
  - "Lakehouse"
tags:
  - "databricks"
  - "lakebase"
  - "postgres"
  - "data-engineering"
  - "lakehouse"
source_url: "https://www.youtube.com/watch?v=KIls_q2P-pY"
video_id: "KIls_q2P-pY"
channel: "Databricks"
---

# Serving Lakehouse Data at App Speed with Lakebase Synced Tables

Most modern applications run on relational engines like Postgres. They need rock-solid transactional guarantees and fast, sub-millisecond queries when a user loads a page. 

The challenge comes when your app needs lakehouse intelligence. Machine learning models, aggregate customer scores, and personalized product recommendations usually live in Delta tables inside Unity Catalog. 

Historically, bridging this gap meant building a custom reverse ETL pipeline. You had to write an export job, schedule it, map data types, manage failed retries, and write custom monitoring scripts to make sure Postgres and your lakehouse stayed in sync.

Databricks Lakebase synced tables eliminate that operational overhead. They provide a managed replication pipeline that keeps a read-only copy of a Unity Catalog table up to date directly inside Postgres.

---

## Configuring a Synced Table in Catalog Explorer

Setting up a synced table takes place directly inside Catalog Explorer. 

Suppose you have a Delta table containing 25,000 customer profiles, complete with calculated loyalty tiers and dynamic checkout offers, keyed by `customer_id`. Instead of writing code to push this data into Postgres, you create a synced table right from the UI.

![Synced table creation modal in Databricks Catalog Explorer](/assets/images/2026-12-30-how-to-serve-lakehouse-data-to-postgres-apps-with-databricks-synced-tables/shot_01_00-01-12.jpg)

In the setup modal, you choose:
1. **Destination:** The Lakebase project (such as an autoscale branch) and the target Postgres database where your application tables already live.
2. **Target Schema & Table Name:** Where the table should land.
3. **Sync Mode:** Snapshot, Triggered, or Continuous.
4. **Primary Key:** Inherited directly from your Delta table's primary key.

Once you click **Create**, Databricks provisions compute for an underlying Lakeflow pipeline and executes the initial data load. 

![Unity Catalog synced table overview showing lineage and status](/assets/images/2026-12-30-how-to-serve-lakehouse-data-to-postgres-apps-with-databricks-synced-tables/shot_02_00-02-05.jpg)

In testing with 25,000 customer rows, the entire table came online roughly 25 seconds after clicking Create. Copying the 25,000 records took only 7 seconds. 

Because the destination is registered as a native Unity Catalog object, it maintains governance attributes like ownership, access permissions, and end-to-end data lineage. Behind the scenes, a managed Lakeflow pipeline continuously monitors the source Delta table for changes.

---

## Querying Lakehouse Data Beside Application Tables

On the Postgres side, the synced table appears as a standard relational table within the target schema. Data types map cleanly between engines without manual intervention:

* Delta `decimal` maps to Postgres `numeric`
* Delta `double` maps to Postgres `double precision`
* Primary keys are preserved for indexing

Because the synced data lives inside the same Postgres instance as your operational data, your backend services can query it using plain SQL joins.

![Postgres SQL editor showing a join query between synced profiles and app orders](/assets/images/2026-12-30-how-to-serve-lakehouse-data-to-postgres-apps-with-databricks-synced-tables/shot_03_00-02-52.jpg)

In the example above, an application queries a customer's profile alongside their recent order history in a single SQL statement. 

Because the primary key is indexed within Postgres, looking up a customer record takes just **0.2 milliseconds** inside the database engine. You get the benefit of lakehouse-scale calculations served at the sub-millisecond speeds your application demands.

---

## Freshness Benchmark: Sub-10-Second Sync Lag

Serving static data is easy, but operational apps need fresh updates. How quickly does a change made in the lakehouse show up in Postgres when running in **Continuous** mode?

To measure this, Databricks ran a test: updating a customer's special offer in the Delta table using a SQL warehouse, then polling the Postgres database five times per second to detect the exact moment the change appeared.

![Freshness test execution showing update commit times and Postgres latency](/assets/images/2026-12-30-how-to-serve-lakehouse-data-to-postgres-apps-with-databricks-synced-tables/shot_04_00-03-37.jpg)

Across five consecutive runs, the end-to-end latency measured:

* **Run 1:** 9.9 seconds
* **Run 2:** 8.6 seconds
* **Run 3:** 9.3 seconds
* **Run 4:** 9.4 seconds
* **Run 5:** 8.3 seconds

That works out to a **median latency of 9.3 seconds** from the moment a commit finishes on a lakehouse SQL warehouse to when the row is readable by your Postgres app. There are no cron jobs to trigger or batches to wait for; the pipeline captures the commit log and applies it automatically.

---

## Choosing the Right Sync Mode and Guardrails

Lakebase provides three distinct sync modes depending on your data volume, update frequency, and budget:

![Comparison guide for Snapshot, Triggered, and Continuous sync modes](/assets/images/2026-12-30-how-to-serve-lakehouse-data-to-postgres-apps-with-databricks-synced-tables/shot_05_00-04-32.jpg)

* **Snapshot:** Copies the entire table on every run. Best for nightly batch refreshes, small reference tables, views, or tables where the majority of rows change during each write cycle.
* **Triggered:** Incrementally copies only what changed since the last run. Best for updates that need to happen every few minutes, on a recurring schedule, or whenever upstream ingestion jobs finish.
* **Continuous:** Streams row changes as they commit. Best for workloads requiring sub-10-second freshness. This mode offers the lowest latency but keeps compute running continuously.

### Architectural Rules and Limits

Before rolling out synced tables, keep these operational boundaries in mind:

1. **Change Data Feed (CDF):** Both Triggered and Continuous modes require Change Data Feed to be enabled on the source Delta table.
2. **Fan-Out Limits:** A single source Delta table can replicate to a maximum of 20 synced tables.
3. **Database Connections:** Each active sync pipeline consumes up to 16 Postgres database connections.
4. **Schema Evolution:** For Triggered and Continuous modes, schema updates must be additive (such as adding new nullable columns).
5. **Read-Only Destination:** Synced tables in Postgres are strictly read-only for application code. Any updates or corrections must be written back to the source lakehouse table.

---

## Performance Summary

![Summary metrics slide highlighting 7s initial copy, 9s commit sync, and 0.2ms lookups](/assets/images/2026-12-30-how-to-serve-lakehouse-data-to-postgres-apps-with-databricks-synced-tables/shot_06_00-05-20.jpg)

By removing custom reverse ETL tooling, Lakebase synced tables bridge the gap between large-scale analytics and operational application layers. You configure the link once in a dialog box, and Databricks keeps your operational database populated with low-latency lakehouse data.

---

## Key Takeaways

* **Zero-Pipeline Reverse ETL:** Managed Lakeflow pipelines automate data replication, type casting, and schema mapping between Unity Catalog and Postgres.
* **Predictable Low-Latency Syncing:** In Continuous mode, source lakehouse commits appear in Postgres with a median delay of ~9.3 seconds.
* **App-Speed Query Performance:** Primary keys map directly to Postgres indexes, enabling 0.2 ms point lookups and native SQL joins against application tables.
* **Flexible Sync Strategies:** Pick Snapshot for bulk batch copies, Triggered for scheduled delta updates, or Continuous for real-time streaming.
* **Strict Source of Truth:** Destination tables are read-only, ensuring that Unity Catalog remains the definitive system of record for shared analytical data.

---

*Source: [Serve Lakehouse Data to Your App with Lakebase Synced Tables](https://www.youtube.com/watch?v=KIls_q2P-pY) on the Databricks YouTube channel.*
