---
title: "Inside Databricks Lakebase: Serverless Postgres for Apps and AI Agents"
date: 2026-12-30
author: "Rabindra Jaiswal"
description: "Databricks introduced Lakebase, a managed serverless Postgres service built directly into the lakehouse. Here is how it eliminates the OLTP-OLAP divide for operational apps and human-in-the-loop AI workflows."
categories:
  - "Databricks"
  - "Lakebase"
  - "Postgres"
  - "Oltp"
  - "AI Agents"
  - "Lakehouse"
tags:
  - "databricks"
  - "lakebase"
  - "postgres"
  - "oltp"
  - "ai agents"
  - "lakehouse"
source_url: "https://www.youtube.com/watch?v=UQynsu6qklw"
video_id: "UQynsu6qklw"
channel: "Databricks"
---

# Inside Databricks Lakebase: Serverless Postgres for Apps and AI Agents

AI agents need access to fresh company data to evaluate situations and take action. At the same time, most real-world operational workflows require a human in the loop to review recommendations and make final calls.

Building internal tools for these workflows has always run into a stubborn architectural headache: data platforms excel at large-scale analytical processing (OLAP), but user-facing apps and real-time agents need high-concurrency, low-latency row lookups and updates (OLTP).

Databricks introduced **Lakebase** to solve that friction. By bringing managed serverless Postgres natively into the lakehouse ecosystem, teams can run operational applications and transactional AI workflows without building brittle sync pipelines across separate cloud providers.

Here is a look at how Lakebase works, why it is built on Postgres, and how it handles end-to-end operational flows.

---

## The Gap: Why Analytical Lakehouses Struggle with Operational Apps

Analytical systems and operational databases were built for completely different jobs. A Delta Lake table can effortlessly aggregate billions of customer records for reporting, but running sub-second row writes or interactive button clicks from a web app is not what it was designed to do.

Historically, bridging this divide required export jobs, external databases (like AWS RDS or Supabase), custom ETL scripts, and separate security policies across network boundaries.

![OLTP vs OLAP system boundaries diagram](/assets/images/2026-12-30-inside-databricks-lakebase-serverless-postgres-for-apps-and-ai-agents/shot_01_00-01-15.jpg)

Because syncing data across these boundaries is fragile, data often stays locked away in data warehouses where operational staff and real-time tools cannot touch it.

Lakebase removes this boundary. It keeps the data inside your Databricks environment under Unity Catalog governance while providing a genuine transactional layer.

---

## What is Lakebase? Serverless Postgres Meets the Lakehouse

Lakebase functions as both an OLTP database architecture and a managed Databricks service. Instead of inventing a proprietary query language or database engine, Lakebase is built on **Postgres**.

Postgres is the undisputed standard for modern application development. By sticking to open-source Postgres, Lakebase supports existing database drivers, developer tooling, and extensions like **pgvector** for hybrid transactional and vector search workflows (such as retrieval-augmented generation).

Crucially, Lakebase implements a **serverless Postgres** design that separates storage from compute. This architectural choice unlocks several capabilities that standard operational databases struggle to deliver:

- **Database branching:** Spin up lightweight copies of staging or development environments instantly without duplicating underlying storage.
- **Point-in-time recovery:** Roll back mistakes seamlessly if an automated task writes invalid records.
- **Time-travel queries:** Query past states of your operational tables directly.

---

## When Should You Use Lakebase?

Lakebase sits alongside Delta tables to power three primary application patterns:

![Three primary use cases slide for Lakebase](/assets/images/2026-12-30-inside-databricks-lakebase-serverless-postgres-for-apps-and-ai-agents/shot_02_00-03-40.jpg)

1. **Internal Operational Tools:** Web apps and dashboards where business operators read insights derived from the lakehouse and update transactional records in real time.
2. **AI Agent Memory and State:** Fast, transactional state storage where multi-step AI agents record scratchpad thoughts, intermediate actions, or tool call histories with minimal latency.
3. **Real-Time Feature Serving:** Sub-second feature lookups for production machine learning models during live inference requests.

---

## Walkthrough: Building a Human-in-the-Loop App with Casper's Kitchen

To demonstrate Lakebase in action, Databricks shared a reference implementation called **Casper's Kitchen**, a simulated ghost kitchen handling food delivery logistics.

When delivery drivers hit unexpected delays, late meals trigger customer dissatisfaction. Casper's Kitchen deploys an AI agent to inspect delivered orders, determine whether an order arrived unreasonably late, and calculate a recommended refund.

### 1. Generating Agent Recommendations in the Pipeline

Incoming order events flow through a Databricks streaming pipeline. The stream filters for delivered meals (skipping orders still cooking in the kitchen) and sends the event data to a Databricks Model Serving endpoint via a chat completion call.

![Databricks pipeline code showing refund recommender stream](/assets/images/2026-12-30-inside-databricks-lakebase-serverless-postgres-for-apps-and-ai-agents/shot_03_00-05-30.jpg)

The agent writes its recommendation—including the suggested refund amount and an explanation—to a Delta table called `refund_recommendations`.

### 2. Reverse ETL via Synchronized Tables

Instead of writing custom API integration scripts to shuttle those recommendations to an external database, Lakebase uses **Synchronized Tables**. 

In Unity Catalog, you create a synced Postgres table (`pg_recommendations`) pointed at the Delta source table.

![Unity Catalog view of the Synced Table PG Recommendations](/assets/images/2026-12-30-inside-databricks-lakebase-serverless-postgres-for-apps-and-ai-agents/shot_04_00-06-55.jpg)

The lakehouse automatically keeps the Postgres table synchronized. This native "reverse ETL" means the moment the streaming pipeline records an agent recommendation, it is accessible inside the Lakebase database instance with sub-second read latency.

Inside the Databricks compute tab, administrators can manage the underlying serverless Lakebase instance, configure resources, and grab standard connection credentials.

![Lakebase database instance compute configuration tab](/assets/images/2026-12-30-inside-databricks-lakebase-serverless-postgres-for-apps-and-ai-agents/shot_05_00-07-20.jpg)

### 3. The Refund Manager Application

With data residing in serverless Postgres, Casper's Kitchen runs an interactive Databricks App called the **Casper Refund Manager**.

![Casper Refund Manager Databricks App interface](/assets/images/2026-12-30-inside-databricks-lakebase-serverless-postgres-for-apps-and-ai-agents/shot_06_00-08-50.jpg)

Support operators open the web app to view pending refund suggestions. An operator can review the agent's reasoning, adjust the dollar amount if needed, and click **Apply**.

When the operator approves a refund, the application writes that decision directly into a companion Postgres table (`refunds_decisions`). The loop is complete:

1. Operational streaming events land in Delta Lake.
2. An LLM agent calculates recommendations.
3. Native table synchronization moves records into Lakebase Postgres.
4. Human operators review and commit transactional decisions via an internal app.

---

## Key Takeaways

- **Natively closes the OLTP-OLAP gap:** Lakebase provides low-latency, high-concurrency transactional storage without requiring external managed databases outside your Databricks workspace.
- **Serverless Postgres architecture:** Separating storage from compute introduces modern database features like instant branching, point-in-time recovery, and elastic scaling.
- **Built-in Reverse ETL:** Synchronized Tables automatically mirror curated analytical and streaming Delta Lake tables into Postgres without third-party integration pipelines.
- **Standard Postgres compatibility:** Works with existing Postgres client libraries and ecosystem extensions like `pgvector`.
- **Ideal for Agentic workflows:** Acts as the shared data plane where autonomous agents write suggestions and human operators review and approve them in real time.

---

*For technical code samples and implementation details, check out the [Casper's Kitchen GitHub repository](https://github.com/databricks-solutions/caspers-kitchens) or watch the original walkthrough on [YouTube](https://www.youtube.com/watch?v=UQynsu6qklw).*
