---
title: "Stop Managing Table Grants: Automate Data Masking with Unity Catalog ABAC"
date: 2026-12-30
author: "Rabindra Jaiswal"
description: "Databricks Unity Catalog's Attribute-Based Access Control (ABAC) replaces tedious table-by-table permission management with dynamic, metadata-driven policies that automatically mask sensitive data across your entire lakehouse."
categories:
  - "Databricks"
  - "Unity Catalog"
  - "Abac"
  - "Data Governance"
  - "Data Masking"
  - "Lakehouse"
tags:
  - "databricks"
  - "unity catalog"
  - "abac"
  - "data governance"
  - "data masking"
  - "lakehouse"
source_url: "https://www.youtube.com/watch?v=EH208ljANzo"
video_id: "EH208ljANzo"
channel: "Databricks"
---

# Stop Managing Table Grants: Automate Data Masking with Unity Catalog ABAC

As data platforms expand from a handful of core tables into hundreds of schemas and thousands of datasets, traditional security models break down. Granting permissions and applying masking rules table-by-table quickly turns into an administrative bottleneck. Miss a single new table, and sensitive customer information can slip through unnoticed.

Attribute-Based Access Control (ABAC) in Databricks Unity Catalog changes this dynamic. Instead of attaching security rules to individual physical tables, ABAC evaluates rules dynamically at query time using metadata attributes—specifically data tags and user group memberships. 

Here is how you can use ABAC to enforce dynamic column masking across an entire catalog, generate masking logic with built-in AI tools, and automate tag discovery at scale.

---

## The Scenario: Exposed PII in Customer Data

To see ABAC in action, consider a fictitious organization named Lumina Technologies. Within their `lumina_technologies` catalog and `operations` schema sits a standard `customers` table.

A quick preview of the table reveals plain-text Personally Identifiable Information (PII): customer email addresses are fully visible.

![Sample customer table showing exposed email PII](/assets/images/2026-12-30-stop-managing-table-grants-automate-data-masking-with-unity-catalog-abac/shot_01_00-00-38.jpg)

The governance requirement is straightforward:
- Standard analysts querying the table should only see masked email addresses.
- Members of the `service_agents` group need full, unmasked access to assist customers.

Under a legacy Role-Based Access Control (RBAC) model, a data engineer would have to write custom views or attach specific masking policies directly to the `customers` table. If the team creates five new tables containing email fields next week, someone has to remember to apply the exact same logic five more times.

---

## Defining Cascading Policies with ABAC

With ABAC, you shift governance to the catalog level. Policies defined at the root catalog automatically cascade down to every child schema and every table within them.

Instead of hardcoding a column name like `customer_email`, the policy targets an attribute tag: `email`.

![Catalog-level policy configuration interface](/assets/images/2026-12-30-stop-managing-table-grants-automate-data-masking-with-unity-catalog-abac/shot_02_00-01-15.jpg)

The policy setup relies on two core attributes:
1. **The Data Attribute (Tag):** The rule automatically attaches itself to any column tagged with `email`, regardless of what the column is named or which table it lives in.
2. **The User Attribute (Group Filter):** A simple filter applies the mask to everyone *unless* the querying user belongs to the `service_agents` group.

By decoupling the rule from physical tables, you define governance once and let Unity Catalog enforce it across your entire estate.

---

## Authoring Masking Logic with Databricks Assistant

Once the policy conditions are set, Unity Catalog needs to know *how* to mask the data. Dynamic masking rules rely on reusable SQL User-Defined Functions (UDFs).

Rather than writing custom SQL string-manipulation routines from scratch, you can prompt the built-in Databricks Assistant right inside the policy configuration window.

![Databricks Assistant generating a SQL masking function](/assets/images/2026-12-30-stop-managing-table-grants-automate-data-masking-with-unity-catalog-abac/shot_03_00-01-50.jpg)

You can ask the assistant to generate a function that replaces the email string with asterisks (or preserves domain extensions like `@company.com` depending on your requirements). Crucially, you can run test inputs against the function in the UI to confirm the output looks correct before publishing the policy.

---

## Dynamic Enforcement at Query Time

Once the policy is published, protection happens instantly at runtime. When an analyst without service agent privileges queries the `customers` table, the email values return fully masked.

![Customer table query results showing masked email values](/assets/images/2026-12-30-stop-managing-table-grants-automate-data-masking-with-unity-catalog-abac/shot_04_00-02-08.jpg)

Two critical details make this approach powerful:
- **No data alteration:** The underlying Parquet or Delta files stored in your lakehouse remain completely untouched. The masking evaluation happens on the fly as queries run.
- **Context-aware visibility:** If an authorized user from the `service_agents` group runs the exact same `SELECT * FROM customers` query, Unity Catalog detects their group membership and returns the cleartext emails without any manual schema switching.

---

## Scaling Protection with Automated Data Classification

An attribute-based policy is only as effective as the metadata tags applied to your data. Manually labeling every column across hundreds of production tables would recreate the exact manual burden ABAC aims to eliminate.

To close this gap, Unity Catalog includes built-in **Data Classification**.

![Unity Catalog automated data classification overview](/assets/images/2026-12-30-stop-managing-table-grants-automate-data-masking-with-unity-catalog-abac/shot_05_00-02-27.jpg)

You can trigger a classification scan at the catalog level. The scanner inspects your schemas, evaluates column names and data patterns, and automatically identifies columns that match common PII formats like emails, phone numbers, and addresses.

![Reviewing and approving suggested PII tags](/assets/images/2026-12-30-stop-managing-table-grants-automate-data-masking-with-unity-catalog-abac/shot_06_00-02-44.jpg)

Administrators simply review the scan results and approve the suggested tags. The moment you accept the `email` tag on a newly discovered column, your existing ABAC policy instantly attaches to it. No custom SQL scripts, no manual view creation, and no table-level grants required.

---

## Key Takeaways

- **Attribute-Based Governance:** ABAC shifts access management from static, table-level grants to dynamic rules based on metadata tags and user groups.
- **Cascading Policies:** Defining security rules at the catalog root ensures they automatically propagate across schemas and tables.
- **Preserved Underlying Data:** Masking is evaluated dynamically at query runtime; your source lakehouse storage remains unmodified.
- **AI-Assisted Function Creation:** Databricks Assistant allows teams to write, validate, and publish reusable SQL masking routines without leaving the governance UI.
- **Automated Discovery:** Unity Catalog’s data classification scans detect sensitive columns automatically, activating ABAC protections as soon as tags are approved.

---

*For a step-by-step visual demonstration of setting up ABAC policies and running data classification, watch the full walkthrough on [YouTube](https://www.youtube.com/watch?v=EH208ljANzo).*
