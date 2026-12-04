---
title: Genie Agents Can Now Analyse Files Stored in Unity Catalog Volumes (Generally Available)
date: 2026-12-04
author: Rabindra Jaiswal
categories:
  - Data Engineering
  - Data Architecture
  - Databricks
  - Unity Catalog
  - Genie Agents
  - Lakehouse
---

# Genie Agents Can Now Analyse Files Stored in Unity Catalog Volumes (Generally Available)

In modern data platforms, business questions rarely come from tables alone. Teams often need to combine structured data (sales numbers, customer records, metrics) with unstructured documents such as contracts, support tickets, policies, or presentation slides. Databricks has now made this capability generally available in Genie Agents.

Genie Agents can analyse files stored in Unity Catalog volumes. Users can attach volumes containing PDFs, Word documents, presentations, and images, and then ask questions that span both documents and structured tables in the same Agent mode conversation.

This is a practical step forward for organisations that already manage their data in the Databricks Lakehouse with Unity Catalog.

## What This Feature Does

An agent author attaches one or more Unity Catalog volumes to a Genie Agent. Databricks automatically parses the supported files, builds a searchable index, and keeps that index updated whenever files are added, changed, or removed.

Business users then open the agent, switch to Agent mode, and ask natural-language questions. The agent retrieves the most relevant passages from the files, combines them with data from the attached tables, and generates an answer with citations that point back to specific pages in the source documents.

Supported file types include:

- PDF
- Word documents (DOC, DOCX)
- PowerPoint presentations (PPT, PPTX)
- Images (JPG, JPEG, PNG, TIFF, TIF)
- Markdown and plain text (MD, TXT)

Other file types are skipped.

## Why This Matters for Data Architecture

In a well-designed modern data platform, both structured and unstructured data should live under the same governance layer. Unity Catalog already provides that for tables and for volumes. With this feature, Genie Agents can reason across both without moving data into a separate vector database or building custom RAG pipelines.

Key architectural benefits:

- **Single governance plane**: Permissions are respected at query time. The agent only sees volumes and files that the user has at least `READ VOLUME` permission on.
- **No separate index management**: Databricks handles parsing, indexing, and synchronisation. Data engineers do not need to maintain external search infrastructure.
- **Lower latency for large document sets**: Content search indexes the files so the agent retrieves relevant passages instead of loading entire documents.
- **Automatic freshness**: When files in the volume change, the index is updated automatically.

This pattern is useful for domain-specific agents—for example, a customer support agent that looks at ticket tables together with escalation PDFs, or a sales agent that combines opportunity tables with call notes and SOWs.

## How It Works in Practice

1. Prepare a Unity Catalog managed volume and place the relevant documents inside it.
2. Open the Genie Agent and go to the Sources tab.
3. Add the volume (up to 10 volumes per agent) and write a clear description of what the volume contains and how it should be used.
4. Users open the agent, enable Agent mode, and ask questions such as:
   - “Which regions have the highest churn, and what common themes appear in the exit survey documents?”
   - “Compare the key differences between these two statements of work.”
   - “What is the deadline for submitting gym reimbursements according to the policy files?”

The agent uses multi-step reasoning in Agent mode to pull the right file content, join it with structured data, and return a cited answer.

## Important Requirements and Limits

- Unity Catalog must be enabled.
- Only managed volumes are supported (external volumes and My Files are not).
- Maximum of 10 volumes per Genie Agent; up to 250 volumes per workspace.
- Each volume can contain up to 10,000 files by default (larger volumes need file events enabled).
- Files larger than 100 MB or with more than 500 pages are skipped.
- Users need both Workspace access and Databricks SQL access entitlements.
- The feature is not available on AWS GovCloud.

For best results, give each volume a descriptive name and description, avoid overlapping content across volumes, and keep only relevant files.

## Conclusion

The general availability of file analysis in Genie Agents closes an important gap in the modern data platform. Teams can now build agents that reason over governed tables and governed documents in one place, without extra infrastructure or separate permission models.

For data architects and engineers, this means less custom glue code and more consistent governance. For business users, it means they can ask questions that previously required switching between dashboards and document folders.

More details are available in the official documentation:  
https://docs.databricks.com/aws/en/genie-agents/volumes
