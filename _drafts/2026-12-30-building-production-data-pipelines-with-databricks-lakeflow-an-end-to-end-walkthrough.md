---
title: "Building Production Data Pipelines with Databricks Lakeflow: An End-to-End Walkthrough"
date: 2026-12-30
author: "Rabindra Jaiswal"
description: "See how Databricks Lakeflow unifies data engineering by combining incremental SaaS ingestion, AI-generated declarative pipelines with data quality checks, visual data prep, and native orchestration."
categories:
  - "Databricks"
  - "Lakeflow"
  - "Data Engineering"
  - "ETL"
  - "Spark"
  - "Unity Catalog"
tags:
  - "databricks"
  - "lakeflow"
  - "data engineering"
  - "etl"
  - "spark"
  - "unity catalog"
source_url: "https://www.youtube.com/watch?v=7VOt3TiHFM8"
video_id: "7VOt3TiHFM8"
channel: "Databricks"
---

# Building Production Data Pipelines with Databricks Lakeflow: An End-to-End Walkthrough

For many data teams, assembling a dependable pipeline means wrestling with tool sprawl. You might use a third-party service to extract CRM records, hand-roll Python scripts to transform data, spin up a separate GUI for business analyst prep, and rely on an external scheduler like Airflow to stitch everything together. When an upstream schema shifts or a job fails silently, tracing the break across multiple disconnected tools takes hours.

Databricks introduced Lakeflow to bring every phase of this lifecycle onto a single foundation. In a demonstration led by Tomasz Bacewicz, Databricks showed how Lakeflow handles an end-to-end Salesforce pipeline—from incremental ingestion and automated quality validation to visual data preparation and scheduled orchestration.

Here is a step-by-step breakdown of how the pieces fit together.

---

## The Lakeflow Architecture: Unifying the Engineering Lifecycle

Rather than jumping between different tools and services, Lakeflow consolidates data engineering inside the Databricks Data Intelligence Platform. The workspace integrates four complementary capabilities:

1. **Lakeflow Connect:** Native, managed connectors that extract data directly from enterprise SaaS tools and databases.
2. **Spark Declarative Pipelines (SDP) & Genie Code:** An engine for declaring robust transformations, schema joins, and data quality checks using natural language prompts.
3. **Lakeflow Designer:** A visual, no-code canvas designed for last-mile data preparation and downstream modeling.
4. **Lakeflow Jobs:** Built-in workflow orchestration that chains ingestion, transformation, and prep tasks into dependable schedules.

Because all four components interact natively with Unity Catalog, permissions, schemas, lineage, and operational event logs remain governed in one place.

---

## Step 1: Incremental Ingestion with Lakeflow Connect

Building a pipeline starts with getting raw data into storage safely and efficiently. Traditionally, pulling records from SaaS platforms like Salesforce requires setting up separate API extractors or third-party replication services. 

With Lakeflow Connect, you configure connections directly within the Databricks menu.

![Lakeflow Connect Source Selection Interface](/assets/images/2026-12-30-building-production-data-pipelines-with-databricks-lakeflow-an-end-to-end-walkthrough/shot_01_00-02-18.jpg)

When creating a new ingestion pipeline, you select your authenticated connection and specify an **event log destination**. This log automatically tracks runtime health, run frequency, and ingestion errors, saving you from setting up separate logging infrastructure.

Next, you select the specific objects to pull. For example, if you need sales tracking, you can pick the `Account` and `Opportunity` objects.

![Selecting Salesforce Objects and Column Configurations](/assets/images/2026-12-30-building-production-data-pipelines-with-databricks-lakeflow-an-end-to-end-walkthrough/shot_02_00-03-55.jpg)

Lakeflow Connect handles two common real-world operational problems automatically:

- **Schema Evolution:** A toggle switch allows the connector to detect newly added fields in Salesforce. If a CRM administrator adds a custom property next week, the pipeline absorbs the new column without throwing a breaking schema mismatch error.
- **Incremental Syncing:** Instead of running an expensive full-table dump on every trigger, the connector pulls only delta changes (inserts, updates, and deletes) since the previous sync.

![Completed Incremental Ingestion Pipeline Graph](/assets/images/2026-12-30-building-production-data-pipelines-with-databricks-lakeflow-an-end-to-end-walkthrough/shot_03_00-05-22.jpg)

The resulting output creates managed Delta tables in Unity Catalog that update incrementally with minimal compute overhead.

---

## Step 2: Declarative Transformations and Data Quality with Genie Code

Once raw source tables land in Unity Catalog, data engineers usually write SQL or PySpark notebooks to clean, join, and validate the records. While interactive notebooks work well for ad-hoc exploration, production pipelines require resilience, lineage tracking, and explicit data quality gates.

Databricks addresses this with **Spark Declarative Pipelines (SDP)**, paired with **Genie Code**.

Instead of writing boilerplate join queries and error-handling routines by hand, you can describe your transformation requirements to Genie Code in plain English:

> *"Join the Salesforce Opportunity and Account datasets on account ID. Drop any records missing an Account or Opportunity ID, and append historical backfill records from our migration table."*

![Genie Code Generating Spark Declarative Pipeline with Data Quality Rules](/assets/images/2026-12-30-building-production-data-pipelines-with-databricks-lakeflow-an-end-to-end-walkthrough/shot_04_00-10-40.jpg)

Genie analyzes the catalog schemas, determines the primary keys, and generates an SDP definition with built-in data quality expectations:

- **Declarative Quality Rules (`expect all or drop`):** The pipeline explicitly validates that `account_id IS NOT NULL` and `opportunity_id IS NOT NULL`. Bad records are automatically filtered out at the ingestion boundary rather than silently propagating to downstream dashboards.
- **Append Flows:** The pipeline unifies real-time streaming changes from the CRM with historical backfill data uploaded from legacy systems, combining them into one coherent enriched table.
- **Visual DAG Lineage:** The pipeline interface maps every dependency visually, letting engineers inspect processing times, row counts, and table schemas at each step.

---

## Step 3: Last-Mile Data Preparation in Lakeflow Designer

Data engineers frequently face requests from business analysts who need specialized views of cleansed tables—such as filtering specific market segments or calculating pipeline metrics by sales stage. Writing custom batch jobs for every minor reporting adjustment quickly creates a bottleneck.

**Lakeflow Designer** provides a visual, drag-and-drop canvas for data preparation. It allows analysts or engineers to build multi-step transformation graphs without writing custom code.

![Lakeflow Designer Visual Data Prep Canvas](/assets/images/2026-12-30-building-production-data-pipelines-with-databricks-lakeflow-an-end-to-end-walkthrough/shot_05_00-13-55.jpg)

You can build workflows manually by connecting modular operators (aggregations, joins, filters) or by prompting Genie:

1. **Source Node:** Connects directly to the enriched table produced by the Spark Declarative Pipeline.
2. **Filter Node:** Calculates the top 50% largest deals by dollar amount, immediately narrowing down the active record set (for example, filtering 62 input rows down to 26 high-value deals).
3. **Aggregate Node:** Groups the remaining opportunities by `stage_name` and calculates total values.
4. **Publish Node:** Emits the aggregated output as a governed **materialized view** ready for BI reporting tools.

Because Designer sits directly on the Databricks lakehouse engine, teams avoid exporting data into separate desktop tools or standalone spreadsheet workflows.

---

## Step 4: Orchestrating the Entire Workflow with Lakeflow Jobs

At this stage, the end-to-end flow consists of three distinct tasks:

1. Ingesting raw Salesforce tables incrementally via Lakeflow Connect.
2. Joining datasets, applying quality constraints, and appending backfills via Spark Declarative Pipelines.
3. Filtering and aggregating stage summaries via Lakeflow Designer.

To ensure these steps run sequentially without manual intervention, **Lakeflow Jobs** manages the workflow as a Directed Acyclic Graph (DAG).

![Configuring End-to-End Dependencies in Lakeflow Jobs](/assets/images/2026-12-30-building-production-data-pipelines-with-databricks-lakeflow-an-end-to-end-walkthrough/shot_06_00-17-05.jpg)

In the Lakeflow Jobs configuration panel, you link each task through a simple "depends on" hierarchy:

- The **Salesforce Ingestion** task runs first.
- The **Salesforce Transformations** task depends on ingestion completing successfully.
- The **Salesforce Designer** task depends on the transformation step.

Once configured, you attach a schedule trigger—such as running every morning at 6:00 AM or recurring hourly. If an upstream extraction fails, downstream transformations pause automatically, preventing corrupted views and alert noise.

---

## Key Takeaways

- **Eliminates Tool Sprawl:** Lakeflow connects source ingestion, declarative code generation, no-code data prep, and orchestration within a single environment.
- **Cost-Effective Ingestion:** Lakeflow Connect's automated incremental syncs capture delta changes rather than running costly full table dumps.
- **Built-in Quality Enforcement:** Spark Declarative Pipelines use explicit rules (like `expect all or drop`) to filter corrupted records before they reach production datasets.
- **Empowers Non-Programmers Safely:** Lakeflow Designer gives analysts visual tools to model and publish materialized views without bypassing Unity Catalog governance.
- **Reliable Automation:** Lakeflow Jobs coordinates dependencies across ingestion, PySpark logic, and visual flows under a single scheduler.

---

*For a detailed demonstration of these steps in action, watch Tomasz Bacewicz's full walkthrough on the [Databricks YouTube Channel](https://www.youtube.com/watch?v=7VOt3TiHFM8).*
