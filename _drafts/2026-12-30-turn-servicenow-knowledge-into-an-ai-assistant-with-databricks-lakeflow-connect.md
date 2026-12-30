---
title: "Turn ServiceNow Knowledge into an AI Assistant with Databricks Lakeflow Connect"
date: 2026-12-30
author: "Rabindra Jaiswal"
description: "A step-by-step guide to ingesting ServiceNow knowledge base articles into Databricks using Lakeflow Connect, indexing them with Vector Search, and deploying a citation-backed support chatbot with Agent Bricks."
categories:
  - "Databricks"
  - "Lakeflow Connect"
  - "Servicenow"
  - "Agent Bricks"
  - "Rag"
  - "Vector Search"
tags:
  - "databricks"
  - "lakeflow connect"
  - "servicenow"
  - "agent bricks"
  - "rag"
  - "vector search"
source_url: "https://www.youtube.com/watch?v=436IaP-R8SM"
video_id: "436IaP-R8SM"
channel: "Databricks"
---

# Turn ServiceNow Knowledge into an AI Assistant with Databricks Lakeflow Connect

Valuable technical solutions often get trapped inside enterprise service desks. Engineers write troubleshooting guides, support teams document workarounds, and incident responders record post-mortems in ServiceNow. Yet finding that knowledge when an outage hits usually feels like hunting for a needle in a haystack.

In a recent demonstration, Databricks Solutions Architect Romy showed how to solve this problem by connecting ServiceNow directly to Databricks. Using Lakeflow Connect, Unity Catalog, and Agent Bricks, you can pull your existing service desk articles into an automated pipeline and build a self-service AI assistant with verifiable source citations.

---

## Architecture Overview: From Service Desk to AI Agent

Building a reliable retrieval-augmented generation (RAG) assistant requires three distinct stages: moving data reliably, preparing text for semantic retrieval, and configuring the agent layer.

![High-level architecture diagram](/assets/images/2026-12-30-turn-servicenow-knowledge-into-an-ai-assistant-with-databricks-lakeflow-connect/shot_01_00-01-44.jpg)

The pipeline works through three clean handoffs:

1. **Lakeflow Connect** extracts ServiceNow objects incrementally and loads them directly into Unity Catalog tables.
2. **Databricks Vector Search** splits long-form articles into manageable text chunks, runs them through an embedding model, and maintains an updated index.
3. **Agent Bricks** orchestrates the knowledge assistant, querying both the ServiceNow index and official documentation while automatically benchmarking quality and cost.

---

## Ingesting ServiceNow Data with Lakeflow Connect

Connecting external SaaS platforms to a data lakehouse used to require custom API scripts, third-party ingestion tools, or complex maintenance routines. Lakeflow Connect replaces custom code with managed, low-code connectors built straight into Databricks.

To begin, you create an ingestion pipeline and select the ServiceNow connector. After supplying standard OAuth credentials and your instance host name, you select the specific objects you want to bring across.

![Selecting ServiceNow objects in Lakeflow Connect](/assets/images/2026-12-30-turn-servicenow-knowledge-into-an-ai-assistant-with-databricks-lakeflow-connect/shot_02_00-03-10.jpg)

For a support knowledge base, three tables are particularly useful:
- `kb_knowledge`: The core article bodies, titles, and IDs.
- `kb_feedback`: User ratings, comments, and helpfulness flags.
- `kb_use`: View counts and access histories.

You then define the target Unity Catalog schema, configure an ingestion schedule (such as hourly incremental updates), and set up email notifications for pipeline alerts.

![Lakeflow ingestion pipeline run details](/assets/images/2026-12-30-turn-servicenow-knowledge-into-an-ai-assistant-with-databricks-lakeflow-connect/shot_03_00-04-25.jpg)

Once triggered, Lakeflow initializes resources, builds the target Delta tables, and upserts data incrementally. Because everything lands directly in Unity Catalog, data teams can immediately run governance audits or build analytics dashboards to monitor knowledge base health and user feedback.

![Databricks dashboard on ServiceNow KB metrics](/assets/images/2026-12-30-turn-servicenow-knowledge-into-an-ai-assistant-with-databricks-lakeflow-connect/shot_04_00-05-40.jpg)

---

## Preparing Articles with Vector Search

Raw database records rarely work well with large language models right out of the box. A complete troubleshooting guide might run several thousand words long, making it too broad for precise context injection.

Standard keyword search also falls short. If an engineer asks, *"How do I inspect file formats in my catalog?"*, a traditional search might miss an article titled *"List all available tables and source formats in Unity Catalog"* because the phrasing doesn't match word-for-word.

Vector search resolves this by matching intent and semantics:

1. **Chunking**: A notebook splits lengthy ServiceNow articles into smaller, self-contained text segments while preserving article IDs.
2. **Embeddings**: An embedding model converts each chunk into numerical vectors representing its semantic meaning.
3. **Index Synchronization**: The vector search index continuously listens to the underlying Unity Catalog table, updating embeddings whenever Lakeflow syncs new or edited articles.

---

## Building the Assistant with Agent Bricks

Once the vector index is live, the next step is assembling the conversational layer. Databricks introduced **Agent Bricks** to streamline this process, removing the need to manually wire together orchestrators, retrieval chains, and evaluation harnesses.

![Agent Bricks configuration interface](/assets/images/2026-12-30-turn-servicenow-knowledge-into-an-ai-assistant-with-databricks-lakeflow-connect/shot_05_00-07-50.jpg)

Inside Agent Bricks, you choose the **Knowledge Assistant** template and supply high-level configuration details:
- **System Instructions**: Define what the assistant should do, how it should format answers, and when it should defer to support staff.
- **Data Sources**: Link your vector search indexes. In this setup, the assistant connects to both the ServiceNow knowledge base index and an index built from official Databricks documentation. You can also point directly to PDF files stored in Unity Catalog volumes.
- **Automated Benchmarking**: Agent Bricks evaluates potential model configurations against cost and answer quality, picking the most efficient setup without tedious manual prompt engineering.

---

## The Support Bot in Action

When put to the test, the resulting assistant handles broad technical questions as easily as niche troubleshooting tasks.

![Live chat interface showing answers with cited KB footnotes](/assets/images/2026-12-30-turn-servicenow-knowledge-into-an-ai-assistant-with-databricks-lakeflow-connect/shot_06_00-09-25.jpg)

When asked general questions like *"What is Unity Catalog?"*, the assistant answers using official documentation and includes footnote links back to the source manuals.

When asked a tactical troubleshooting question—such as *"How can I list all available tables and their source formats in Unity Catalog?"*—it provides the exact SQL query required. Crucially, the footnote references the internal ServiceNow knowledge base article ID where that solution was originally documented.

This eliminates hallucination risks by grounding every answer in your team's verified internal notes.

---

## Key Takeaways

- **No Custom Connectors Needed**: Lakeflow Connect provides managed, scheduled ingestion from ServiceNow into Unity Catalog without writing custom API integration code.
- **Multi-Purpose Ingestion**: Ingested data immediately serves both operational BI dashboards (tracking article usage and feedback) and downstream AI workflows.
- **Smarter Retrieval**: Chunking text and creating vector search indexes enables semantic matching, ensuring users find answers even when they don't know the exact article title.
- **Faster Agent Delivery**: Agent Bricks removes boilerplate RAG code and automatically benchmarks retrieval quality against token costs, providing production-ready support assistants with built-in citations.

---

*Source: [Databricks: Demo - ServiceNow connector from Lakeflow Connect](https://www.youtube.com/watch?v=436IaP-R8SM)*
