---
title: "Find and Fix Postgres Problems Before Your Users Do with Lakebase Insights"
date: 2026-12-30
author: "Rabindra Jaiswal"
description: "Lakebase Insights continuously monitors your Postgres telemetry in the background to spot deadlocks, missing indexes, and schema breaks before they impact users."
categories:
  - "Postgres"
  - "Lakebase"
  - "Databricks"
  - "Database Monitoring"
  - "AI Agents"
tags:
  - "postgres"
  - "lakebase"
  - "databricks"
  - "database monitoring"
  - "ai agents"
source_url: "https://www.youtube.com/watch?v=Tt4Yuzj6Ba8"
video_id: "Tt4Yuzj6Ba8"
channel: "Databricks"
---

# Find and Fix Postgres Problems Before Your Users Do with Lakebase Insights

Most database monitoring dashboards show you that an issue happened, but they leave you guessing about what actually went wrong. A latency chart spikes or CPU utilization reaches 99%, and suddenly engineering teams are left digging through hundreds of log lines and execution plans trying to diagnose the root cause. Often, the alert only arrives after frustrated users start filing tickets.

Databricks introduced Lakebase Insights to tackle this debugging friction directly. It acts as an autonomous background agent that reviews your Postgres telemetry, surfaces critical problems early, and provides direct paths to fix them.

![Lakebase Insights continuously reviews database telemetry in the background](/assets/images/2026-12-30-find-and-fix-postgres-problems-before-your-users-do-with-lakebase-insights/shot_01_00-00-07.jpg)

## The Gap in Traditional Database Telemetry

Telemetry data is everywhere in modern infrastructure, but raw telemetry is noisy. Standard metrics tell you that database connections were maxed out at 2:15 PM, but they rarely pinpoint which query caused the connection pileup or what missing index allowed a table scan to run wild.

Lakebase Postgres automatically tracks query execution plans, schema migrations, and engine logs directly into built-in system tables. 

![Telemetric data pipeline collecting logs, query plans, and schema changes into system tables](/assets/images/2026-12-30-find-and-fix-postgres-problems-before-your-users-do-with-lakebase-insights/shot_02_00-00-22.jpg)

Rather than forcing developers to write custom queries against these internal diagnostic tables, Lakebase Insights runs on a schedule or on demand. It reads through the collected telemetry to uncover common operational roadblocks, including:

- **Slow queries:** Identifying long-running transactions that degrade overall throughput.
- **Deadlocks:** Spotting concurrent transactions that block each other and fail silently.
- **Missing indexes:** Highlighting tables experiencing frequent sequential scans during high-traffic reads.

## Inside the Insights Tab: Findings Backed by Evidence

Within the Lakebase user interface under the **Monitoring** section, developers will find the **Insights** tab. 

![The Insights dashboard showing detected issues ranked by severity](/assets/images/2026-12-30-find-and-fix-postgres-problems-before-your-users-do-with-lakebase-insights/shot_03_00-00-41.jpg)

Instead of dumping an unorganized list of errors, Insights ranks issues by severity. This helps teams immediately see what demands immediate attention versus what can wait for the next maintenance window.

Clicking into a critical finding shows a clear breakdown:

![Detailed view of a critical finding with evidence and recommended actions](/assets/images/2026-12-30-find-and-fix-postgres-problems-before-your-users-do-with-lakebase-insights/shot_04_00-00-51.jpg)

In this example, Insights detected that missing schema objects were actively breaking API calls on the mobile backend. Each finding contains three components:

1. **A plain-language summary:** An easy-to-read description of the issue so anyone on the team can understand the impact immediately.
2. **The evidence:** The specific query plans, error codes, and log entries that triggered the warning.
3. **The recommendation:** Concrete steps or SQL statements needed to resolve the problem.

## Resolving Issues with Genie

Once you understand what broke, you have two options for resolving it. You can review the recommendation and manually apply the SQL fix via your standard deployment pipeline, or you can use the built-in AI assistant by clicking **Fix with Genie**.

![Fix with Genie panel carrying over the full context of the database finding](/assets/images/2026-12-30-find-and-fix-postgres-problems-before-your-users-do-with-lakebase-insights/shot_05_00-01-03.jpg)

When you hand a finding off to Genie, the assistant inherits the full context of the incident—including the affected tables, recent query plans, and recommended remedies. You can ask follow-up questions to understand why a query plan changed, or ask Genie to generate and execute the migration script for you.

## Key Takeaways

- **Proactive detection:** Lakebase Insights inspects telemetry in the background so you can address database issues before end users experience downtime.
- **Contextual findings:** Rather than showing isolated metric spikes, Insights translates system table data into plain-language summaries ranked by severity.
- **Actionable fixes:** Every finding includes supporting diagnostic evidence and a concrete fix.
- **Assisted remediation:** Engineers can apply suggested fixes manually or delegate the task directly to Genie with full incident context preserved.

---

*Lakebase Insights is currently available in beta for Lakebase projects. Watch the full walkthrough on the [Databricks YouTube Channel](https://www.youtube.com/watch?v=Tt4Yuzj6Ba8).*
