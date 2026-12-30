---
title: "What's New in Lakeflow Designer: AI Decisions, Custom Operators, and Enterprise Guardrails"
date: 2026-12-30
author: "Rabindra Jaiswal"
description: "Databricks recently introduced major updates to Lakeflow Designer, including the AI Decide operator, prompt-generated custom operators, native data quality guardrails, and multi-table joins. Here is a practical look at what changed and how it simplifies governed visual ETL."
categories:
  - "Databricks"
  - "Lakeflow Designer"
  - "ETL"
  - "Data Engineering"
  - "AI Functions"
tags:
  - "databricks"
  - "lakeflow designer"
  - "etl"
  - "data engineering"
  - "ai functions"
source_url: "https://www.youtube.com/watch?v=euq7RsZWjsw"
video_id: "euq7RsZWjsw"
channel: "Databricks"
---

# What's New in Lakeflow Designer: AI Decisions, Custom Operators, and Enterprise Guardrails

In most data teams, there is an ongoing tug-of-war between domain experts and data engineers. Business analysts know their metrics, edge cases, and business logic intimately, but turning that logic into reliable production pipelines usually requires complex PySpark, SQL scripts, and support tickets to an already overloaded engineering team.

When analysts turn to third-party visual or desktop data tools to move faster, data often leaves corporate security boundaries. Centralized governance vanishes, and engineers eventually have to rewrite the entire pipeline from scratch anyway.

Databricks built Lakeflow Designer to close that gap. Running directly on the platform and governed under Unity Catalog, it gives analysts a visual canvas to clean, transform, and join datasets without writing code. In a recent product walkthrough, Databricks Product Manager Jason Messer demonstrated a batch of upgrades designed to bring generative AI, data validation, and custom logic directly onto the visual canvas.

---

## Data Quality at the Node Level: The Guardrails Operator

Pipeline errors often go unnoticed until a faulty metric reaches an executive dashboard. While data teams frequently use external testing frameworks or write manual validation queries, Lakeflow Designer now bakes data quality directly into the transformation flow with the **Guardrails** operator.

The Guardrails operator evaluates incoming rows against rules you specify through a simple form:
- Column presence and non-null constraints
- Expected row counts
- Uniqueness checks
- Accepted value lists
- Custom SQL expressions

```
Incoming Records
       │
       ▼
 ┌───────────────┐
 │  Guardrails   │
 └───────┬───────┘
         ├────────────────────────┐
         ▼                        ▼
 [Passed Output]           [Failed Output]
  To Production             To Audit Table /
  Delta Tables              Alert Notifications
```

What makes this operator practical is how it handles failures. Instead of simply crashing the run, it offers three failure strategies:
1. **Warn and continue:** Passes clean records downstream while logging warnings.
2. **Warn and block:** Stops clean records from flowing downstream if any check fails, preventing contaminated table writes.
3. **Fail workflow:** Halts pipeline execution immediately and triggers an alert.

![Configuring data quality checks in the Guardrails operator](/assets/images/2026-12-30-what-s-new-in-lakeflow-designer-ai-decisions-custom-operators-and-enterprise-guardrails/shot_01_00-05-48.jpg)

Because the operator splits output into two branches (`passed` and `failed`), you can send clean rows straight to production storage while routing rejected rows to a separate quarantine table or pinging an on-call engineer via a notification operator.

---

## Embedded Visuals with the HTML Operator

Data preparation and reporting are usually separated into distinct tools. The new **HTML** operator lets you render custom HTML, styled snippets, and lightweight graphical elements directly inside the visual canvas.

![Rendering custom HTML visual reports on the canvas](/assets/images/2026-12-30-what-s-new-in-lakeflow-designer-ai-decisions-custom-operators-and-enterprise-guardrails/shot_02_00-07-50.jpg)

If you are joining regional demographics with sales figures, you can generate an inline bar chart or formatted scorecard directly on the canvas to inspect patterns visually. Databricks is also expanding this capability so teams can bundle canvas visualizations into distributable PDF reports directly from their pipelines.

---

## Everyday Transformations: Bulk Edits and Multi-Table Joins

Small repetitive steps eat up a surprising amount of time in data prep. The update brings two practical improvements to standard transformation nodes.

### Bulk Transformations and Multi-Column Formulas
In earlier versions, standardizing columns required adding transformations one field at a time. The updated **Prepare** operator introduces multi-select controls. If five incoming string fields need to be converted to uppercase or stripped of whitespace, you can select them all and apply the rule in a single step.

The same applies to mathematical adjustments. You can apply a formula across multiple numeric fields at once—such as rounding life expectancy and gross national product columns to the nearest integer—without duplicating formula nodes.

![Applying multi-column formulas in the Prepare operator](/assets/images/2026-12-30-what-s-new-in-lakeflow-designer-ai-decisions-custom-operators-and-enterprise-guardrails/shot_03_00-09-40.jpg)

### Visual Multi-Table Joins
Combining three or more tables visually used to require chaining multiple join nodes pairwise or dropping into a custom SQL block. 

The updated **Join** operator supports multi-table joins within a single node. You can drag lines from multiple data sources into one join operator, and the canvas automatically analyzes common keys across the schemas to set up the join conditions.

![Visual multi-table join connecting multiple data sources](/assets/images/2026-12-30-what-s-new-in-lakeflow-designer-ai-decisions-custom-operators-and-enterprise-guardrails/shot_04_00-10-40.jpg)

---

## AI Decide: Running Language Models Inside Pipelines

Applying large language models to tabular data usually means spinning up inference endpoints, managing API quotas, or writing custom Python batch jobs. 

Lakeflow Designer incorporates language models directly through the **AI Decide** operator. Powered by fast foundation models, it evaluates natural language text columns and assigns them to categories or answers specific questions about each record.

For example, imagine processing customer support tickets with unformatted text columns:

```
┌───────────┬──────────────────────────────────────────┬─────────────────────┐
│ Ticket ID │ Customer Message                         │ AI Decide Output    │
├───────────┼──────────────────────────────────────────┼─────────────────────┤
│ #401      │ "My credit card was charged twice"       │ Billing             │
│ #402      │ "The dashboard crashes when exporting"   │ Product Feedback    │
│ #403      │ "Need to reset my admin password"        │ Account Management  │
└───────────┴──────────────────────────────────────────┴─────────────────────┘
```

![AI Decide operator classifying ticket text into routing categories](/assets/images/2026-12-30-what-s-new-in-lakeflow-designer-ai-decisions-custom-operators-and-enterprise-guardrails/shot_05_00-12-18.jpg)

To configure it, you select the text column, provide your question (e.g., *"Which team should we route this support ticket to?"*), and list the allowed multiple-choice options. The operator appends a new decision column to each row in seconds, letting you route tickets or score sentiment without prompt boilerplate.

---

## Custom Operators from Plain-English Prompts

Pre-built operators rarely cover every unique transformation an organization needs. Previously, extending Lakeflow Designer required writing and maintaining custom YAML configuration files.

The new workflow lets you generate reusable custom operators by describing what you need in plain English.

![Natural language custom operator generation and preview modal](/assets/images/2026-12-30-what-s-new-in-lakeflow-designer-ai-decisions-custom-operators-and-enterprise-guardrails/shot_06_00-15-38.jpg)

You simply provide a prompt like:

> *"Ask me for the data type and starting value, then add a unique identifier to every single row in a new column."*

Lakeflow Designer generates the transformation logic on the fly and presents a live preview of the output table. Once approved, the new node behaves like any standard operator. 

From there, you can:
- Use it locally within your current flow.
- Save it to your personal profile across flows.
- Publish it workspace-wide so other analysts can use the vetted logic in their own work.

---

## Performance and Quality-of-Life Polish

Visual data canvases can bog down when pipelines expand to hundreds of nodes. To keep large projects responsive, several architecture and interface refinements were introduced:

- **Node Checkpointing (Result Caching):** Operators now include a checkpoint setting (`Auto`, `On`, or `Off`). When working with computationally heavy operations like large joins or AI inference, intermediate outputs are cached. Downstream tweaks pull from the cache rather than recalculating the entire upstream graph.
- **Improved Large Canvas Rendering:** Faster initial load times and smoother panning/zooming for enterprise pipelines with over 1,000 operators.
- **Revamped Home Screen:** The empty-state screen now centers on data onboarding, offering quick access to recently queried tables, direct file uploads, and external database connectors (Postgres, MySQL, Snowflake, BigQuery, Redshift).
- **Canvas Organization:** Operators can be visually grouped with custom background colors, individual groups can be auto-formatted without disrupting the rest of the canvas, and CSV files can be dragged directly from workspace folders onto the canvas.
- **Run to Selected Node:** You can right-click any operator and execute only the upstream path leading to it, speeding up iterative debugging.

---

## Key Takeaways

- **Governed Visual Data Prep:** Lakeflow Designer allows analysts to build data workflows visually while executing entirely inside Unity Catalog security boundaries.
- **Integrated Quality Control:** The Guardrails operator splits data streams into passed and failed paths based on validation checks, preventing faulty records from reaching production tables.
- **Native Pipeline AI:** The AI Decide operator lets you classify and categorize messy text fields without building external LLM pipelines or writing custom code.
- **Prompt-to-Operator:** You can create and publish custom transformation nodes across your workspace simply by describing the logic in English.
- **Scale-Ready Canvas:** Checkpoint caching and group auto-layout keep the authoring environment responsive, even on enterprise workflows exceeding 1,000 operators.

---

*For a full video walkthrough and interface demonstration, watch the complete session hosted by Youssef Mrini and Jason Messer on the [Databricks YouTube Channel](https://www.youtube.com/watch?v=euq7RsZWjsw).*
