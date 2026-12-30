---
title: "From Raw Data to AI Agents: Building Grounded Campaigns with Databricks Lakeflow"
date: 2026-12-30
author: "Rabindra Jaiswal"
description: "A practical walkthrough of how Databricks Lakeflow, SQL AI functions, and Unity Catalog connect real-time streaming data directly to foundation models and autonomous AI agents."
categories:
  - "Databricks"
  - "Lakeflow"
  - "AI Agents"
  - "Unity Catalog"
  - "SQL"
  - "Generative AI"
tags:
  - "databricks"
  - "lakeflow"
  - "ai agents"
  - "unity catalog"
  - "sql"
  - "generative ai"
source_url: "https://www.youtube.com/watch?v=gskeFczSLko"
video_id: "gskeFczSLko"
channel: "Databricks"
---

# From Raw Data to AI Agents: Building Grounded Campaigns with Databricks Lakeflow

Most teams trying to build generative AI applications face the same hurdle: connecting internal, frequently changing business data to large language models without creating messy, brittle glue code. 

If you prompt an off-the-shelf model about your specific business operations, it will happily invent confident, generic answers. But when you ground that model directly in live data pipelines and provide it with governed tools, it turns into a reliable engine for real-world decisions.

In a recent demonstration, Frank from Databricks showed how their new data integration engine, Lakeflow, works alongside SQL-native AI functions and Unity Catalog to bridge raw data ingestion and autonomous agents.

---

## The Business View: Live AI/BI in Databricks One

Before getting into pipeline code and DAGs, it helps to see what the business user actually interacts with. 

Databricks One offers a clean surface for business users. It gathers dashboards, Genie conversational spaces, and internal apps in one place, stripping away underlying cluster configs, catalog paths, and job schedules.

![Databricks One AI/BI dashboard showing real-time sales and generated marketing campaigns](/assets/images/2026-12-30-from-raw-data-to-ai-agents-building-grounded-campaigns-with-databricks-lakeflow/shot_01_00-00-42.jpg)

In this example, an AI/BI dashboard displays live sales data updating every second across retail store locations. 

Alongside real-time sales metrics, the dashboard presents automated, hyper-local marketing campaigns. For instance, the system notices sales patterns at a Bondi Beach location and automatically generates a campaign tailored to cold-water surfers recommending medium-calorie snacks. 

To serve a global audience safely, the pipeline automatically translates copy into Spanish and runs a brand-safety sentiment analysis check before publishing. Business stakeholders see only the finished results: accurate, local copy with sentiment scores attached.

---

## Pipeline Architecture: Lakeflow Connect, Declarative ETL, and Jobs

The foundation powering these dynamic campaigns is an orchestration workflow managed inside **Lakeflow Jobs**. 

Instead of juggling separate ingestion tools, batch schedules, and streaming frameworks, Lakeflow unifies these steps into a single dependency graph.

![Lakeflow Jobs orchestration graph running ingestion and ETL pipelines](/assets/images/2026-12-30-from-raw-data-to-ai-agents-building-grounded-campaigns-with-databricks-lakeflow/shot_02_00-02-02.jpg)

The job kicks off by running three **Lakeflow Connect** ingestion pipelines concurrently. As fresh records stream in from source systems, a downstream Spark Declarative Pipeline triggers automatically to handle data transformations.

The Lakeflow editor supports both SQL and Python notebooks within a unified interface. A particularly helpful feature for pipeline developers is immediate node inspection: clicking any step in the pipeline DAG displays a live data preview right below the query.

![Lakeflow declarative ETL pipeline editor with real-time data inspection preview](/assets/images/2026-12-30-from-raw-data-to-ai-agents-building-grounded-campaigns-with-databricks-lakeflow/shot_03_00-02-31.jpg)

Instead of running full pipeline passes and printing logs to catch schema mismatches or null values, you can inspect intermediate tables at each transformation stage as the DAG runs.

---

## SQL-Native GenAI: Running Inference with AI Functions

Once your data is cleaned and aggregated, bringing generative AI into the pipeline does not require sending batch API requests to external model providers via Python scripts. You can run inference directly inside standard SQL queries using Databricks AI functions.

There are two primary ways to run model inference in your queries:

### 1. Flexible Prompt Engineering with `ai_query`

When you need custom logic or localized copy generation, you can define a reusable SQL function wrapped around `ai_query`.

![SQL definition of gen_marketing_campaign function utilizing ai_query](/assets/images/2026-12-30-from-raw-data-to-ai-agents-building-grounded-campaigns-with-databricks-lakeflow/shot_04_00-03-06.jpg)

As shown above, the `gen_marketing_campaign` function accepts structured attributes like `district`, `city`, `country`, and `ingredient`. It interpolates those columns into a formatted prompt template and sends it directly to a hosted foundation model endpoint (such as Claude 3.7 or another model in the Databricks Model Serving catalog). 

Because the endpoint name is just a parameter in the function call, switching models across entire pipelines takes only a one-line SQL update.

### 2. Built-in Task Functions: `ai_translate` and `ai_analyze_sentiment`

For common natural language tasks, Databricks provides managed, single-purpose functions that eliminate manual prompt engineering altogether.

To translate campaign copy or assess customer tone, you can add them directly to a `CREATE TABLE` statement:

```sql
SELECT 
  campaign_id,
  ai_translate(campaign_description, 'es') AS description_es,
  ai_analyze_sentiment(transcription) AS sentiment_score
FROM silver_campaign_staging;
```

These task-specific functions handle model selection, latency tuning, and retries under the hood.

---

## From Raw LLM to Grounded Agent: Tool Calling via Unity Catalog

While batch SQL inference works well for precomputed dashboards, ad-hoc questions require an agentic approach. 

If you ask an ungrounded LLM in the Databricks Playground to *"generate matcha drink campaigns for the gourmet pipeline,"* it hallucinates generic advice on influencer partnerships, event planning, and social media schedules. It does this because it has no access to your internal catalog.

To fix this, you give the LLM a **tool** backed by a Unity Catalog function.

![Databricks Playground showing agent tool invocation and parameter extraction](/assets/images/2026-12-30-from-raw-data-to-ai-agents-building-grounded-campaigns-with-databricks-lakeflow/shot_05_00-05-28.jpg)

When the function is assigned to the model in the Playground, the agent inspects the user prompt, determines that it needs internal context, and invokes the Unity Catalog function. It parses arguments from natural language—mapping the user's intent to inputs like city, ingredient, and region—and queries the underlying tables to craft an accurate, grounded recommendation.

### Why Function Comments Matter

For this interaction to work seamlessly, the agent has to know *when* and *how* to use the function. It reads that context directly from the metadata registered in Unity Catalog.

![Unity Catalog function metadata showing comments and schemas for agent discovery](/assets/images/2026-12-30-from-raw-data-to-ai-agents-building-grounded-campaigns-with-databricks-lakeflow/shot_06_00-06-33.jpg)

The SQL comments, argument names, and descriptions you write when creating the function serve as the API contract for the LLM. If your comments clearly explain what the function produces and what arguments it expects, the model can select the right tool and supply valid arguments without manual configuration.

Once you verify the agent's behavior in the visual playground, Databricks lets you export the entire setup into a template notebook. That notebook includes testing setups and integration with the Databricks Agent Evaluation framework, making it easy to transition from interactive exploration to governed production deployments.

---

## Key Takeaways

- **Lakeflow unifies the stack:** Ingestion (Lakeflow Connect), transformation (Spark Declarative Pipelines), and scheduling (Lakeflow Jobs) run together under a single DAG with live data inspection at every node.
- **SQL-first AI execution:** Native functions like `ai_query`, `ai_translate`, and `ai_analyze_sentiment` let you apply hosted LLM models directly inside standard SQL tables without writing external orchestration glue.
- **Tools turn LLMs into reliable agents:** Foundation models lack internal enterprise context. Registering Unity Catalog functions as agent tools grounds their answers in real-time company data.
- **Comments are tool documentation:** LLMs rely on schema definitions and SQL comments in Unity Catalog to decide which functions to call and how to structure arguments.
- **Built-in evaluation paths:** Prototype agents built in the visual playground can be exported into production notebooks complete with automated agent evaluation.

---

*Source: [Databricks YouTube Channel](https://www.youtube.com/watch?v=gskeFczSLko)*
