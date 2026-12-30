---
title: "Ingesting SharePoint Files Directly into Databricks with Lakeflow Connect"
date: 2026-12-30
author: "Rabindra Jaiswal"
description: "Databricks released a beta SharePoint connector in Lakeflow Connect, letting teams ingest documents, PDFs, and spreadsheets directly into managed tables without staging files in cloud buckets first."
categories:
  - "Databricks"
  - "Lakeflow"
  - "Sharepoint"
  - "Generative-ai"
  - "Data-engineering"
tags:
  - "databricks"
  - "lakeflow"
  - "sharepoint"
  - "generative-ai"
  - "data-engineering"
source_url: "https://www.youtube.com/watch?v=YYZaKHwJtVo"
video_id: "YYZaKHwJtVo"
channel: "Databricks"
---

# Ingesting SharePoint Documents Directly into Databricks (No S3 Staging Required)

Getting internal enterprise documents into a data platform has always been surprisingly clunky. If your company runs on Microsoft 365, critical operational information lives scattered across SharePoint sites—PDF policy manuals, financial spreadsheets, vendor contracts, and meeting decks.

Until recently, getting those files into Databricks meant building custom glue code: an Azure Function, a Logic App, or a recurring script to export files from SharePoint, dump them into an intermediate Amazon S3 or Azure Blob container, and finally load them into your lakehouse. 

![Introducing the Lakeflow SharePoint connector beta](/assets/images/2026-12-30-ingesting-sharepoint-files-directly-into-databricks-with-lakeflow-connect/shot_01_00-00-12.jpg)

Databricks just introduced a native SharePoint connector in public beta as part of **Lakeflow Connect**, removing that intermediate storage step entirely.

---

## Direct Ingestion: Skipping the S3 Landing Zone

The primary appeal of this connector is architectural simplicity. Instead of managing a separate landing bucket, handling IAM sync permissions, and scheduling multiple ingestion jobs, Lakeflow connects straight to SharePoint sites and document drives.

![Direct ingestion bypassing intermediate storage](/assets/images/2026-12-30-ingesting-sharepoint-files-directly-into-databricks-with-lakeflow-connect/shot_02_00-00-28.jpg)

The connector supports common office and document formats out of the box:
- PDFs
- Microsoft Word documents (`.docx`)
- PowerPoint presentations (`.pptx`)
- Excel workbooks (`.xlsx`)
- Plain text and CSV files

If you are setting up a retrieval-augmented generation (RAG) system for an internal AI chatbot, you can point Databricks directly at the SharePoint folder your teams already update, without touching object storage manually.

---

## How SharePoint Maps to Databricks Objects

To keep permissions and data organization clean, the connector applies a clean structural hierarchy: **Sites map to Schemas, and Drives map to Tables.**

![Whiteboard breakdown showing how SharePoint sites map to schemas and drives map to tables](/assets/images/2026-12-30-ingesting-sharepoint-files-directly-into-databricks-with-lakeflow-connect/shot_05_00-01-40.jpg)

Here is a practical way to visualize it:

* **SharePoint Site $\rightarrow$ Databricks Schema:** If you have a site named `Legal_Contracts`, Lakeflow creates or maps to a schema named `legal_contracts`.
* **Document Drive $\rightarrow$ Databricks Table:** Inside that site, if you have a drive named `Vendor_Agreements`, it populates a table named `legal_contracts.vendor_agreements`.

This gives you built-in site-level isolation. You can apply Unity Catalog governance and access control policies directly at the schema level, mirroring the boundaries your organization already relies on in SharePoint.

---

## Schema Design and Built-in Change Tracking

When Lakeflow syncs a drive into a Databricks table, it does not just drop the raw binary. It builds a structured table containing the file payload alongside critical metadata for downstream processing.

![Detailed look at table schema attributes including file ID, content, and deletion flags](/assets/images/2026-12-30-ingesting-sharepoint-files-directly-into-databricks-with-lakeflow-connect/shot_03_00-00-42.jpg)

Each record includes:
* **`file_id`:** A unique identifier for the document.
* **`content`:** The raw file payload, ready for parsing, text chunking, or feature extraction.
* **`metadata` & `source_metadata`:** Information such as file names, extensions, author attributes, and last-modified dates.
* **`sequencer_id`:** Helps determine version order when documents are updated frequently.
* **Deletion markers:** Tracks when an item is removed from SharePoint.

Tracking deletions and versions natively is especially critical for AI pipelines. If an HR rep replaces a 2024 policy PDF with a 2025 version or deletes an outdated document, your pipeline registers the change via change data capture (CDC). Downstream vector indexes can immediately prune obsolete embeddings rather than serving stale answers.

---

## Setup in the Lakeflow UI

Like the existing connectors for platforms such as Salesforce and Workday, the SharePoint connector lives natively inside the Lakeflow Connect user interface.

![Lakeflow Connect interface overview](/assets/images/2026-12-30-ingesting-sharepoint-files-directly-into-databricks-with-lakeflow-connect/shot_04_00-01-15.jpg)

You authenticate, select the target SharePoint sites and drives, choose your destination catalog and schema, and let Lakeflow handle scheduling and synchronization. It turns what used to be a custom infrastructure project into a managed point-and-click ingestion pipeline.

---

## Key Takeaways

* **Native SharePoint Beta:** Available in Lakeflow Connect for ingesting documents and spreadsheets directly.
* **No Intermediate Staging:** Eliminates custom export scripts and temporary S3 or Blob landing buckets.
* **Intuitive Mapping:** SharePoint Sites automatically map to Databricks Schemas, and Drives map to Tables.
* **Change-Aware Tables:** Records track file IDs, raw content, sequencer timestamps, and deletions, making downstream RAG and vector updates reliable.

---

*For technical prerequisites and configuration steps, check out the official [Databricks Lakeflow SharePoint documentation](https://docs.databricks.com/aws/en/ingestion/lakeflow-connect/sharepoint-reference) or watch the original announcement on [YouTube](https://www.youtube.com/watch?v=YYZaKHwJtVo).*
