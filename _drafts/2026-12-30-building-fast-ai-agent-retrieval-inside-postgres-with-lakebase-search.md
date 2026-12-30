---
title: "Building Fast AI Agent Retrieval Inside Postgres with Lakebase Search"
date: 2026-12-30
author: "Rabindra Jaiswal"
description: "AI agents make search an intensive OLTP workload. Lakebase Search extends Postgres with RaBitQ vector quantization, native BM25 full-text scoring, and automated Spark embedding pipelines—without requiring a standalone vector database."
categories:
  - "Lakebase"
  - "Postgres"
  - "Vector Search"
  - "AI Agents"
  - "Hybrid Search"
  - "Databricks"
tags:
  - "lakebase"
  - "postgres"
  - "vector search"
  - "ai agents"
  - "hybrid search"
  - "databricks"
source_url: "https://www.youtube.com/watch?v=AbcoeO7iGGg"
video_id: "AbcoeO7iGGg"
channel: "Databricks"
---

# Building Fast AI Agent Retrieval Inside Postgres with Lakebase Search

When people build retrieval-augmented generation (RAG) systems, they usually think of search as a read-heavy analytical job: chunk a static folder of PDFs, embed them once, push them to a specialized vector database, and let users ask questions.

Autonomous AI agents break that assumption completely. 

An agent doesn't just read data. It constantly writes conversation logs, updates task state, and saves dynamic user memories. The moment an agent stores a new detail—like a user's recent purchase or a changed preference—that information must be immediately queryable. On top of that, an agent might fire dozens or hundreds of concurrent retrieval calls just to answer a single complex prompt.

Search for AI agents isn't an offline analytics task anymore; it has become an OLTP (online transaction processing) workload.

Here is a look at why traditional database setups struggle with agent workloads, and how Lakebase Search solves the problem directly inside Postgres.

---

## Why Agent Retrieval Breaks Standard Postgres

Most developers building agent backends start with Postgres. It handles transactional writes cleanly and offers familiar tooling. But as soon as you need rich search at scale, you hit two distinct walls:

1. **Memory limits with pgvector:** While `pgvector` is great for small-to-medium datasets, hierarchical navigable small world (HNSW) indexes demand massive amounts of RAM. Once an index grows too large to fit in memory, queries fall back to random disk access, and retrieval latency spikes.
2. **Missing BM25 scoring in tsvector:** Postgres has long supported keyword search via `tsvector`, but its ranking functions lack BM25 algorithms. Without BM25, the engine cannot properly evaluate term frequency against document length or term rarity across the corpus, leading to poor keyword relevance.

Many teams respond by bolting on a dedicated vector database alongside their primary operational database. That works initially, but it forces you to build, maintain, and debug fragile change data capture (CDC) pipelines just to keep vectors and relational tables in sync.

---

## Inside Lakebase Search: Vector and Text in One Engine

Lakebase Search removes this friction by introducing two core extensions directly into Lakebase Postgres: `lakebase_vector` and `lakebase_text`.

![Diagram introducing Lakebase Search with lakebase_vector and lakebase_text extensions](/assets/images/2026-12-30-building-fast-ai-agent-retrieval-inside-postgres-with-lakebase-search/shot_01_00-01-33.jpg)

These two extensions upgrade retrieval while maintaining standard SQL ergonomics:

* **`lakebase_vector`**: Fully compatible with existing `pgvector` operators and data types, but powered by vector quantization algorithms like **RaBitQ**. This compresses high-dimensional vectors inside the index, slashing memory footprints and speeding up approximate nearest-neighbor lookups without sacrificing accuracy.
* **`lakebase_text`**: Extends Postgres full-text search by adding native BM25 scoring and optimized top-K retrieval directly into the query planner.

Because both live inside your primary relational engine, you can run semantic similarity, exact keyword filtering, and relational joins in a single SQL query:

```sql
SELECT p.id, p.title, p.price
FROM products p
JOIN product_embeddings e ON p.id = e.product_id
WHERE p.in_stock = true
ORDER BY e.embedding <=> query_embedding
LIMIT 5;
```

---

## Hybrid Search and Agentic Retrieval

Vector search is great at understanding conceptual meaning, but it often stumbles on specific entity names, SKUs, or exact product codes. Keyword search excels at exact strings, but fails when a user phrases a question with synonyms. 

Practical agent retrieval requires both. Lakebase combines these approaches using **Reciprocal Rank Fusion (RRF)**.

![Explanation slide of Reciprocal Rank Fusion (RRF) combining vector and text rankings](/assets/images/2026-12-30-building-fast-ai-agent-retrieval-inside-postgres-with-lakebase-search/shot_02_00-03-22.jpg)

Rather than trying to normalize and blend completely different numerical scoring scales (cosine similarity vs. BM25 scores), RRF looks at the ordinal rank position of each document in both result sets. If a record ranks near the top of both the keyword search and the semantic vector search, its fused rank shoots upward.

### Letting the Agent Pick the Tool

Instead of hardcoding whether an application should run vector, full-text, or hybrid retrieval, you can expose all three mechanisms as callable tools for an LLM agent.

![Demo interface showing AI support agent performing agentic multi-tool retrieval](/assets/images/2026-12-30-building-fast-ai-agent-retrieval-inside-postgres-with-lakebase-search/shot_03_00-04-50.jpg)

Consider a customer asking: *"Find me a soundbar that works with the TV I bought last year."*

An agent handling this query doesn't just run one generic search:
1. It queries its **memory table** to find out which TV model the user purchased.
2. It runs a **keyword search** with the exact model number to extract the TV's audio output specifications (e.g., eARC, optical).
3. It runs a **hybrid search** across the product catalog to locate matching soundbars that pair with those exact ports.

Because each lookup executes against the same database within milliseconds, the agent resolves the entire multi-step chain without leaving the user waiting.

---

## Decoupled Architecture and Scale-to-Zero

Running large vector indexes usually requires paying for big, always-on database instances with huge RAM allocations. Lakebase changes this equation by decoupling compute from durable storage.

![Decoupled storage and compute architecture diagram showing cache, page server, and durable storage](/assets/images/2026-12-30-building-fast-ai-agent-retrieval-inside-postgres-with-lakebase-search/shot_04_00-06-00.jpg)

Frequently accessed index pages sit in local memory or an SSD cache. If a query hits a page that isn't cached locally, Lakebase pulls that specific page from a shared page server backing durable storage.

This architecture offers two practical advantages:
1. **Indexes can exceed available RAM:** You are no longer constrained by the memory limits of a single node.
2. **True scale-to-zero compute:** When an internal agent sits idle overnight, compute automatically winds down to zero. The vector and text indexes remain intact in durable storage. When the first query hits the database in the morning, compute spins back up instantly without needing to rebuild indexes from scratch.

---

## Continuous Ingestion: Offloading Embeddings to Spark

Indexing simple chat strings in Postgres is straightforward. But what happens when an agent modifies structured documentation, or an internal knowledge base updates continuously?

Splitting documents into chunks, invoking embedding models, and building indexes are compute-heavy operations. If you run those transformations inside your transactional database, you risk stalling user-facing OLTP queries.

Lakebase uses a lakehouse transactional-analytical pattern (LTAP) to split the work: transactional queries stay in Lakebase Postgres, while document processing runs on Spark.

![End-to-end automated embedding architecture diagram with CDF, Spark, and Synced Tables](/assets/images/2026-12-30-building-fast-ai-agent-retrieval-inside-postgres-with-lakebase-search/shot_05_00-08-50.jpg)

The automated ingestion pipeline works in four steps:

1. **Change Data Feed (CDF):** Documents live in a Delta table managed by Unity Catalog. Change Data Feed records every row insert, update, or deletion.
2. **Lakeflow Trigger:** Any update to the table automatically triggers a Spark Declarative Pipeline.
3. **Semantic Chunking and Embedding:** Spark processes the incoming diff using native Databricks AI functions: `ai_prep_search()` chunks the text semantically, and `ai_query()` calls an embedding model at scale.
4. **Synced Tables to Lakebase:** The generated embeddings are written to a Materialized View and streamed into Lakebase Postgres as a read-only Synced Table.

![Spark Declarative Pipeline code view using ai_prep_search and ai_query SQL functions](/assets/images/2026-12-30-building-fast-ai-agent-retrieval-inside-postgres-with-lakebase-search/shot_06_00-11-15.jpg)

When an agent edits a product guide or uploads a troubleshooting manual, the background pipeline picks up the diff, produces new vector embeddings, and synchronizes them straight into Postgres. The updated knowledge becomes queryable via hybrid search within seconds—all without manual cron jobs or custom ETL code.

---

## Key Takeaways

* **Search is an OLTP workload for AI agents:** Agents write states and memories continuously and need to retrieve that data instantly across high-concurrency loops.
* **Lakebase Search closes the Postgres gap:** `lakebase_vector` uses RaBitQ compression to scale indexes beyond RAM, while `lakebase_text` delivers native BM25 relevance scoring.
* **Hybrid search balances intent and precision:** Reciprocal Rank Fusion merges semantic understanding and exact keyword queries into a single ranked list using position, avoiding score mismatch problems.
* **Decoupled storage cuts costs:** Compute can scale to zero during idle periods without needing to rebuild or rehydrate vector indexes on restart.
* **Separation of concerns with Spark:** Heavy semantic chunking (`ai_prep_search`) and embedding generation (`ai_query`) run on Spark pipelines, keeping the transactional Postgres engine fast and responsive.

---

*For a complete walkthrough and downloadable sample notebooks, check out the original video on the [Databricks YouTube Channel](https://www.youtube.com/watch?v=AbcoeO7iGGg).*
