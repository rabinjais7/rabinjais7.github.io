---
title: "Fine-Grained Access Control in Unity Catalog: Enforce Row and Column Security on External Engines"
date: 2026-12-30
author: "Rabindra Jaiswal"
description: "Learn how Databricks Unity Catalog applies attribute-based access control, row filters, and column masks identically across Databricks and open-source Apache Spark on EC2 using server-side scan planning and catalog-managed commits."
categories:
  - "Databricks"
  - "Unity-catalog"
  - "Apache-spark"
  - "Data-governance"
  - "Security"
  - "Delta-lake"
tags:
  - "databricks"
  - "unity-catalog"
  - "apache-spark"
  - "data-governance"
  - "security"
  - "delta-lake"
source_url: "https://www.youtube.com/watch?v=uWYM3Jan2bY"
video_id: "uWYM3Jan2bY"
channel: "Databricks"
---

# Fine-Grained Access Control in Unity Catalog: Enforce Row and Column Security on External Engines

Data architectures often end up trapped in silos. The moment a team decides to run an open-source Apache Spark cluster, a Trino query, or a standalone Python script alongside their central data platform, governance tends to break down.

Historically, the workaround was painful: duplicate the dataset, apply engine-specific access control lists (ACLs), or grant raw bucket credentials that expose entire storage partitions. Maintaining consistency across different compute environments was an operational nightmare.

Unity Catalog tackles this through open APIs, attribute-based access control (ABAC), and server-side scan planning. This setup lets you define security rules once and enforce them identically—whether querying inside Databricks or from a vanilla Apache Spark cluster running on an EC2 virtual machine.

---

## 1. Defining Tag-Based ABAC Policies

Instead of hardcoding security rules against specific table or column names, Unity Catalog uses Attribute-Based Access Control (ABAC) driven by governed tags. 

In this setup, a managed table named `finance_transactions` has semantic tags applied directly to its columns:
* `geo = region` on the region column
* `PII = account_number` on sensitive account identifiers
* `PII = amount` on monetary values

![Managed table schema with governed tags applied](/assets/images/2026-12-30-fine-grained-access-control-in-unity-catalog-enforce-row-and-column-security-on-external-engines/shot_01_00-01-14.jpg)

With tags attached to the schema, you can define reusable policies that bind to those tags rather than static field names:

1. **Row Filter (`geo = region`):** Restricts non-admin users so they can only view rows where the region equals `US`.
2. **Column Mask (`PII = account_number`):** Replaces the sensitive account number with a masked version displaying only the last four digits.
3. **Column Redaction (`PII = amount`):** Replaces the transaction amount entirely with `NULL`.

Because these policies evaluate against the tags, any new table created later with matching tags automatically inherits the exact same masking and row filtering rules.

---

## 2. The Baseline: Verification in Databricks Serverless SQL

To establish a baseline, run a standard `SELECT *` query against the `finance_transactions` table inside Databricks Serverless SQL.

![Databricks Serverless SQL baseline query results](/assets/images/2026-12-30-fine-grained-access-control-in-unity-catalog-enforce-row-and-column-security-on-external-engines/shot_02_00-02-25.jpg)

The result confirms the policies are functioning as expected:
* Every row returned is strictly within the `US` region.
* Account numbers are masked (e.g., `****-1234`).
* The transaction amounts return exclusively as `NULL`.

While native enforcement within Databricks is standard, the critical test is whether an independent, external engine outside the Databricks runtime can honor these exact rules without direct administrative oversight.

---

## 3. Querying from Open-Source Spark Outside Databricks

Next, consider an external environment: a vanilla Apache Spark session running on an AWS EC2 instance. This instance has no Databricks runtime (DBR) installed. It relies strictly on standard open-source Delta Spark and the open-source Unity Catalog Spark connector.

Normally, external engines require direct storage access, which bypasses platform-level row and column rules. Unity Catalog prevents this through **server-side scan planning**.

![External Apache Spark code configuring server-side planning](/assets/images/2026-12-30-fine-grained-access-control-in-unity-catalog-enforce-row-and-column-security-on-external-engines/shot_03_00-03-04.jpg)

In the Spark configuration, set:

```text
spark.databricks.unityCatalog.serverSidePlanning.enabled true
```

When an external query runs:
1. The external Spark engine delegates the scan plan to Unity Catalog’s serverless filtering fleet.
2. The filtering fleet evaluates the querying identity, matches ABAC tags, and generates an execution plan that applies row filters and column masks.
3. Unity Catalog vends short-lived, credential-scoped access tokens limited exclusively to the pre-filtered files.

The external engine never receives direct credentials to the raw, unmasked data in cloud storage.

![Identical query results on external OSS Spark session](/assets/images/2026-12-30-fine-grained-access-control-in-unity-catalog-enforce-row-and-column-security-on-external-engines/shot_04_00-03-33.jpg)

When the query executes on the remote EC2 instance, the Spark DataFrame output mirrors the Databricks SQL session: only `US` rows appear, account numbers are masked, and amounts remain `NULL`. The engine makes zero difference—the governance layer travels with the metadata.

---

## 4. Writing Back to Managed Tables with Catalog Commits

Governance is not just about read permissions; managing external writes is equally critical. In traditional object stores, uncoordinated concurrent writes from external engines can cause race conditions, transaction conflicts, or corrupted log states.

Unity Catalog resolves this through **Catalog-Managed Commits**. External engines can create and insert records into managed Delta tables while Unity Catalog serializes every transaction.

In the demo, the external Spark session creates a new managed table named `external_audit_log` and appends several audit log records:

![External Spark writing to a new managed table](/assets/images/2026-12-30-fine-grained-access-control-in-unity-catalog-enforce-row-and-column-security-on-external-engines/shot_05_00-04-20.jpg)

Because every write flows through the catalog's commit coordinator:
* **Transactions are safe:** Central serialization prevents commit collisions and metadata corruption.
* **Auditability is complete:** UC tracks every read and write operation, regardless of where the compute ran.
* **Continuous optimization remains active:** Predictive optimization, liquid clustering, automated compaction, and vacuuming run automatically on tables created outside Databricks.

Switching back to Databricks Serverless SQL confirms that the data inserted by the open-source EC2 Spark job is queryable immediately:

![Databricks SQL displaying rows written by external Spark](/assets/images/2026-12-30-fine-grained-access-control-in-unity-catalog-enforce-row-and-column-security-on-external-engines/shot_06_00-05-02.jpg)

---

## Key Takeaways

* **Define Once, Enforce Everywhere:** ABAC policies mapped to governed tags apply across both Databricks and third-party compute runtimes.
* **No Unfiltered Data Exposure:** By enabling server-side scan planning (`serverSidePlanning.enabled=true`), external engines interact only with pre-filtered data views backed by temporary, scoped storage credentials.
* **Full Read/Write Interoperability:** External compute is not limited to read-only queries. With catalog-managed commits, open-source engines can create and append to managed Delta tables safely.
* **Automated Table Maintenance:** Managed tables touched or created by external engines still benefit from serverless compaction, vacuuming, and clustering without manual tuning.

---

*For a step-by-step demonstration and code walkthrough, watch the full video on [YouTube](https://www.youtube.com/watch?v=uWYM3Jan2bY).*
