---
title: "What's New in Postgres 19: REPACK, Query Plan Advice, and Parallel Autovacuum"
date: 2026-12-30
author: "Rabindra Jaiswal"
description: "Postgres 19 delivers critical operational upgrades focused on database maintenance and stability, including native concurrent table repacking, extensions for query plan stability, and parallel autovacuum workers."
categories:
  - "Postgresql"
  - "Postgres19"
  - "Databases"
  - "Performance"
  - "Databricks"
tags:
  - "postgresql"
  - "postgres19"
  - "databases"
  - "performance"
  - "databricks"
source_url: "https://www.youtube.com/watch?v=bJ1-Q1QF538"
video_id: "bJ1-Q1QF538"
channel: "Databricks"
---

# What's New in Postgres 19: Smarter Maintenance, Leaner Tables, and Predictable Query Plans

Postgres 19 is officially out, and it brings a set of updates aimed directly at database administrators and engineers who deal with the day-to-day realities of running databases in production.

![Postgres 19 announcement on Lakebase](/assets/images/2026-12-30-what-s-new-in-postgres-19-repack-query-plan-advice-and-parallel-autovacuum/shot_01_00-00-02.jpg)

While every major database release usually arrives with headline-grabbing feature lists, Postgres 19 took a slightly different path. The release landed later than normal, and several ambitious additions were held back. Understanding why explains a lot about the current state of database engineering.

## Why Postgres 19 Was Different

The development cycle for Postgres 19 faced an unusual dynamic: automated AI testing tools began discovering bugs and edge cases across the codebase faster than ever before. 

![Why Postgres 19 was delayed due to AI bug discovery](/assets/images/2026-12-30-what-s-new-in-postgres-19-repack-query-plan-advice-and-parallel-autovacuum/shot_02_00-00-20.jpg)

While automated tools can spot problems in seconds, every single bug fix still requires careful human review, regression testing, and code audits from core maintainers. That triage work took significant time and mental bandwidth away from reviewing and polishing new features.

Instead of shipping unfinished work, the community chose stability. The improvements that did land in Postgres 19 focus heavily on operational health: reclaiming bloated disk space, keeping query performance predictable, and accelerating background maintenance.

---

## 1. Reclaiming Table Bloat with REPACK

Because of PostgreSQL's multi-version concurrency control (MVCC) architecture, modifying data doesn't overwrite it in place. Frequent `UPDATE` and `DELETE` queries leave behind dead row versions (tuples). Over weeks and months, these dead rows create bloat—wasted disk space that makes sequential scans slower and backups larger.

Until now, clearing severe bloat usually meant taking an exclusive lock with `VACUUM FULL` (which blocks normal application queries) or relying on third-party tools like `pg_repack`.

![REPACK feature demonstration for space reclamation](/assets/images/2026-12-30-what-s-new-in-postgres-19-repack-query-plan-advice-and-parallel-autovacuum/shot_03_00-00-38.jpg)

Postgres 19 tackles this by incorporating `REPACK`. 

With `REPACK CONCURRENTLY`, you can reorganize tables and rebuild indexes in the background while your application continues reading and writing to them.

### A Practical Example
Imagine an e-commerce order table processing 50,000 updates an hour as orders cycle from *placed* to *processing* to *shipped*. Each state transition leaves a dead tuple behind. Running `REPACK CONCURRENTLY` compacts the table back down to its minimal storage footprint on disk without having to schedule a late-night maintenance window or lock checkout transactions.

---

## 2. Predictable Query Execution with pg_plan_advice and pg_stash_advice

The Postgres cost-based query planner is usually remarkably good at choosing the most efficient way to retrieve your data. However, as tables grow or data distributions shift, table statistics can temporarily mislead the planner into picking an inefficient execution path.

Postgres 19 introduces two new extensions to give operators fine-grained control:
- **`pg_plan_advice`**: Lets you provide explicit hints or guidance on how Postgres should plan a specific query.
- **`pg_stash_advice`**: Allows you to save that plan guidance and have Postgres apply it automatically whenever that specific query signature runs.

![Query plan stability using pg_plan_advice and pg_stash_advice](/assets/images/2026-12-30-what-s-new-in-postgres-19-repack-query-plan-advice-and-parallel-autovacuum/shot_04_00-01-05.jpg)

### A Practical Example
Suppose you have an end-of-month billing query that usually runs an index scan in 40 milliseconds. One day, a sudden influx of sign-ups skews the planner's row count estimates, causing it to flip to a full sequential table scan that spikes CPU and takes 12 seconds. 

By pairing `pg_plan_advice` with `pg_stash_advice`, you can lock in the preferred index scan strategy. The guidance persists across sessions and restarts, ensuring your critical endpoints stay fast and predictable.

---

## 3. Faster Index Cleanup with Parallel Autovacuum

Autovacuum is the engine room of Postgres health. It works silently in the background to freeze transaction IDs, remove dead rows, and clean up index pointers. But on very large databases, autovacuum often struggles to keep up with heavy write traffic.

![Parallel autovacuum cleaning multiple indexes concurrently](/assets/images/2026-12-30-what-s-new-in-postgres-19-repack-query-plan-advice-and-parallel-autovacuum/shot_05_00-01-35.jpg)

Postgres 19 upgrades autovacuum in two key areas:
1. **Parallel Worker Processes for Indexes**: Autovacuum can now spawn multiple parallel worker processes to vacuum secondary indexes concurrently rather than processing them sequentially one by one.
2. **Intelligent Prioritization**: The autovacuum daemon uses smarter heuristics to prioritize tables with the highest bloat or transaction age risk, preventing backlog pileups.

### A Practical Example
Consider an analytics event log table with 200 million rows and four separate indexes (e.g., `user_id`, `created_at`, `event_type`, and `device_id`). In prior releases, cleaning dead pointers across all four indexes happened sequentially in a single process. In Postgres 19, autovacuum can distribute index cleanup across available worker threads simultaneously, cutting total vacuum duration down to a fraction of the time.

---

## Additional Updates and Trying It on Lakebase

Beyond maintenance and query planning, Postgres 19 brings:
- Performance tuning and conflict handling improvements in **logical replication**.
- Incremental **SQL standard enhancements** to make writing complex analytical queries simpler.

Because engineers from the Lakebase team contributed directly to the Postgres 19 release cycle, the engine is already available out of the box on Databricks Lakebase.

![Creating a Postgres 19 project in Lakebase](/assets/images/2026-12-30-what-s-new-in-postgres-19-repack-query-plan-advice-and-parallel-autovacuum/shot_06_00-02-10.jpg)

If you want to test these capabilities against your existing workloads, you can spin up a new Lakebase project and select Postgres 19 during creation.

---

## Key Takeaways

- **Concurrent REPACK:** Reclaim dead disk space caused by high-volume updates and deletes without taking exclusive table locks.
- **Query Plan Stability:** Use `pg_plan_advice` and `pg_stash_advice` to prevent plan regressions and lock down reliable execution paths.
- **Parallel Autovacuum:** Multi-threaded index cleanup keeps large, write-heavy tables healthy and reduces vacuum bottlenecks.
- **Production-Ready Today:** Postgres 19 is live and ready for testing on Databricks Lakebase Postgres.

---

*Source: Summarized from the [Databricks announcement video on YouTube](https://www.youtube.com/watch?v=bJ1-Q1QF538).*
