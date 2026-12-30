---
title: "How to Secure Lakehouse Data with Attribute-Based Access Control in Unity Catalog"
date: 2026-12-30
author: "Rabindra Jaiswal"
description: "Learn how Attribute-Based Access Control (ABAC) and automated data classification in Databricks Unity Catalog eliminate manual table-level permissions and dynamically mask sensitive data at scale."
categories:
  - "Databricks"
  - "Unity Catalog"
  - "Abac"
  - "Data Governance"
  - "Data Security"
tags:
  - "databricks"
  - "unity catalog"
  - "abac"
  - "data governance"
  - "data security"
source_url: "https://www.youtube.com/watch?v=2A3zCVVpqnY"
video_id: "2A3zCVVpqnY"
channel: "Databricks"
---

# Scaling Lakehouse Security: Tag-Driven Masking with Unity Catalog ABAC

Managing data permissions table by table works fine when you have a dozen datasets. But once your lakehouse grows into hundreds of schemas and thousands of tables, static grants turn into an operational bottleneck. When analysts need broad query access, sensitive fields like customer names and email addresses can easily end up exposed.

Traditional solutions—like building custom masked views or manually updating grants every time a table is added—are brittle and easy to misconfigure. 

With Attribute-Based Access Control (ABAC) in Databricks Unity Catalog, security rules attach to metadata tags instead of specific table objects. Once a centralized policy is defined, any column carrying that tag is protected across the entire catalog.

---

## The Baseline Problem: Exposed PII in Queries

Consider a common scenario: a user runs a standard query against a customer dataset. Without field-level guardrails, cleartext Personally Identifiable Information (PII) returns directly in the query workspace.

![Exposed PII in an unmasked customer table query](/assets/images/2026-12-30-how-to-secure-lakehouse-data-with-attribute-based-access-control-in-unity-catalog/shot_01_00-00-29.jpg)

If you have hundreds of tables containing customer names, writing individual row and column mask rules for each one creates unsustainable overhead. This is where ABAC shifts the governance model from manual object permissions to centralized, rule-driven security.

---

## Defining a Tag-Driven Masking Policy

Instead of setting rules on each table, Unity Catalog lets administrators author catalog-level policies.

When creating a policy, you specify two primary components:
1. **Target Audience:** Who the rule applies to (for example, applying the policy across all general account users while exempting compliance teams).
2. **Matching Criteria:** The attribute tag that triggers the mask (such as a tag named `my name tag` or `PII`).

![Unity Catalog policy creation interface](/assets/images/2026-12-30-how-to-secure-lakehouse-data-with-attribute-based-access-control-in-unity-catalog/shot_02_00-00-47.jpg)

Next, you select the masking transformation. You can use standard string masking—such as replacing values with asterisks—or configure more complex logic using AI-assisted rules or custom SQL functions.

![Selecting column masking logic and AI configuration](/assets/images/2026-12-30-how-to-secure-lakehouse-data-with-attribute-based-access-control-in-unity-catalog/shot_03_00-01-52.jpg)

Because this policy lives at the catalog level, it automatically cascades downward to any schema, table, or column that matches the criteria.

---

## Tagging Columns and Verifying Enforcement

Once the policy exists, activating it on a specific field takes only a single step: adding the corresponding tag to the column metadata.

In the Unity Catalog UI, navigating to the target table and applying `my name tag` directly to the `name` column binds the policy immediately.

![Assigning tags to a table column in Unity Catalog](/assets/images/2026-12-30-how-to-secure-lakehouse-data-with-attribute-based-access-control-in-unity-catalog/shot_04_00-02-19.jpg)

When an unauthorized user reruns the exact same query against the customer table, Unity Catalog dynamically masks the tagged column on the fly.

![Query results showing masked values](/assets/images/2026-12-30-how-to-secure-lakehouse-data-with-attribute-based-access-control-in-unity-catalog/shot_06_00-02-29.jpg)

No downstream views need to be rewritten, and existing query pipelines continue running without breakage.

---

## Scaling Governance with Automatic Data Classification

Tagging individual columns manually works for a handful of known tables, but it does not scale to an enterprise lakehouse ingesting dozens of tables daily.

To solve this, Unity Catalog includes automatic data classification. When enabled at the catalog level, the built-in scanner scans schemas and identifies patterns matching sensitive data types, such as emails, credit card numbers, or personal identifiers.

![Automatic data classification scan results detecting PII](/assets/images/2026-12-30-how-to-secure-lakehouse-data-with-attribute-based-access-control-in-unity-catalog/shot_05_00-02-22.jpg)

The scanner flags occurrences across your tables and automatically applies the appropriate system tags. Because your ABAC policies listen for those exact tags, newly scanned columns are masked immediately—without requiring data engineering teams to file security tickets or modify permissions by hand.

---

## Key Takeaways

- **Shift to dynamic policies:** ABAC decouples security logic from physical objects, replacing one-off table grants with reusable, tag-driven guardrails.
- **Inherited protection:** Policies created at the catalog level automatically apply to all underlying schemas and tables.
- **Dynamic masking without views:** Queries mask sensitive fields at runtime based on user identity, avoiding the sprawl of separate sanitized views.
- **Continuous discovery:** Automatic data classification continuously discovers and tags sensitive columns, ensuring new assets inherit security controls instantly.

---

*Source: [Databricks: Attribute Based Access Control in Unity Catalog](https://www.youtube.com/watch?v=2A3zCVVpqnY)*
