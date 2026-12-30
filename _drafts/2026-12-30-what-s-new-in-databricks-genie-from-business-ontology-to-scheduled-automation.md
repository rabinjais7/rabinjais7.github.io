---
title: "What's New in Databricks Genie: From Business Ontology to Scheduled Automation"
date: 2026-12-30
author: "Rabindra Jaiswal"
description: "Databricks Genie One transitions conversational BI from one-off prompts to automated data workflows, introducing default business ontologies, Unity Catalog querying, asynchronous PDF parsing, and scheduled tasks."
categories:
  - "Databricks"
  - "Databricks Genie"
  - "Unity Catalog"
  - "Workflow Automation"
  - "Business Intelligence"
  - "AI Agents"
tags:
  - "databricks"
  - "databricks genie"
  - "unity catalog"
  - "workflow automation"
  - "business intelligence"
  - "ai agents"
source_url: "https://www.youtube.com/watch?v=hRayT1rQPcA"
video_id: "hRayT1rQPcA"
channel: "Databricks"
---

# What's New in Databricks Genie: From Business Ontology to Scheduled Automation

Most AI-assisted data tools look impressive during a simple demo: you ask for last quarter's revenue, and a clean bar chart pops up. 

In day-to-day enterprise work, however, questions are rarely that simple. A data analyst usually needs to combine static documents with live production tables, follow specific company metric definitions, collaborate with colleagues, and re-run that exact report every Monday morning. 

Databricks Genie One introduced several updates designed to bridge that gap. Rather than acting as a standalone chat window, Genie is shifting into an execution engine that moves your work from ad hoc questions to governed, repeatable workflows.

---

## Grounding Conversations in Business Context

An AI tool cannot give useful answers if it does not understand your internal vocabulary. If your team defines an "active customer" as someone with activity in the last 60 days, while another team uses 90 days, queries quickly fall out of sync.

Databricks addresses this by enabling **Genie Ontology** by default. This provides Genie with an immediate understanding of your organization's business terms right out of the box.

![Genie Ontology and Workspace Instructions configuration](/assets/images/2026-12-30-what-s-new-in-databricks-genie-from-business-ontology-to-scheduled-automation/shot_01_00-00-22.jpg)

Alongside the ontology layer, **workspace instructions** allow platform administrators to enforce data conventions and response formats across every user prompt. Whether your organization requires specific currency conversions, date formatting, or strict compliance guidelines, the rules stay active without anyone needing to copy and paste system prompts into their chats.

---

## Blending Reference Files with Live Unity Catalog Tables

Real analysis rarely lives entirely inside a data warehouse. You might receive a vendor PDF report, a spreadsheet from finance, or an internal strategy document in Word.

Genie One now supports uploading Word documents, images, spreadsheets, and CSVs directly into the conversation. For large reference materials, Genie parses PDFs asynchronously in the background. You can drop a 50-page financial filing into the chat and immediately keep querying other metrics while Genie indexes the file without freezing the interface.

![Asynchronous PDF and document file upload in Genie chat](/assets/images/2026-12-30-what-s-new-in-databricks-genie-from-business-ontology-to-scheduled-automation/shot_02_00-00-47.jpg)

When you need to verify those reference files against production figures, you can query live **Unity Catalog** tables directly within Genie. 

![Unity Catalog schema preview and query launch interface](/assets/images/2026-12-30-what-s-new-in-databricks-genie-from-business-ontology-to-scheduled-automation/shot_03_00-01-05.jpg)

You can inspect schema details side by side with your chat, launch tables found through the Discover panel, and request access permissions in a single click if you hit a table you do not have rights to view yet.

---

## Collaboration and External Actions with MCP

Analysis is a team sport, and copying chart screenshots into separate messaging apps often loses the original context. 

Genie now includes in-thread collaboration features. You can tag teammates with `@user` mentions inside document comments to review assumptions, verify outliers, or ask for a sanity check on a SQL calculation. Once the findings are finalized, you can export the thread into a formatted PDF report for stakeholders outside the Databricks workspace.

![Team collaboration using @user mentions in chat comments](/assets/images/2026-12-30-what-s-new-in-databricks-genie-from-business-ontology-to-scheduled-automation/shot_04_00-01-23.jpg)

Beyond reading and discussing data, Genie is expanding into execution. Through support for **Model Context Protocol (MCP) writes** (currently in beta), Genie can interact with external systems under Unity Catalog governance. For example, if an analyst spots a sudden inventory shortage in a production table, Genie can trigger an update or create a tracking ticket in a connected project management tool directly from the thread.

---

## Putting Recurring Analyses on Autopilot

Running multi-step reports manually every week eats up hours of repetitive effort. Genie One introduces **scheduled tasks** to turn ad hoc explorations into automated routines.

![Scheduled task automated email output with charts and PDF attachments](/assets/images/2026-12-30-what-s-new-in-databricks-genie-from-business-ontology-to-scheduled-automation/shot_05_00-01-58.jpg)

Scheduled tasks can reference previous runs to maintain analytical consistency over time. Instead of requiring someone to log into Databricks every Monday morning, the system runs the query pipeline automatically and emails the results. The delivery arrives complete with embedded data charts and an attached PDF for offline review.

---

## Working Across Devices

To make these automated workflows practical for distributed teams, Databricks expanded where and how you can access Genie.

![Genie One macOS desktop client and mobile interface overview](/assets/images/2026-12-30-what-s-new-in-databricks-genie-from-business-ontology-to-scheduled-automation/shot_06_00-02-20.jpg)

Key platform updates include:

- **macOS Desktop App**: A native desktop client built for focused querying and monitoring without keeping a browser tab open.
- **Mobile Upgrades**: Set up scheduled tasks from your phone, switch between development and production environments with a single tap, and connect through corporate VPNs.
- **Workspace Organization**: Keep important ongoing projects accessible by pinning and renaming chats directly in the sidebar.

---

## Key Takeaways

- **Default Business Context**: Genie Ontology is enabled automatically, pairing with workspace instructions to enforce consistent organizational definitions across all prompts.
- **Unified Data Inputs**: Background PDF parsing lets you analyze unstructured documents alongside live, governed Unity Catalog tables.
- **Integrated Action**: In-thread `@mentions` simplify peer review, while beta MCP writes allow Genie to execute changes in connected business systems.
- **Automated Delivery**: Scheduled tasks run recurring workflows automatically, sending data visualizations and PDF summaries straight to your inbox.
- **Multi-Device Support**: A native macOS client and an updated mobile interface let you monitor production and dev pipelines from anywhere.

---

*For a full walkthrough of these features in action, watch the complete video on the [Databricks YouTube Channel](https://www.youtube.com/watch?v=hRayT1rQPcA).*
