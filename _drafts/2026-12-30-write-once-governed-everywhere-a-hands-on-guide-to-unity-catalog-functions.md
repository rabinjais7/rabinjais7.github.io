---
title: "Write Once, Governed Everywhere: A Hands-On Guide to Unity Catalog Functions"
date: 2026-12-30
author: "Rabindra Jaiswal"
description: "Learn how to build reusable SQL functions in Databricks Unity Catalog to standardize business logic, mask sensitive PII, construct governed views, and track automatic lineage."
categories:
  - "Databricks"
  - "Unity Catalog"
  - "Data Governance"
  - "SQL"
  - "Data Engineering"
tags:
  - "databricks"
  - "unity catalog"
  - "data governance"
  - "sql"
  - "data engineering"
source_url: "https://www.youtube.com/watch?v=vRng7u6ZBGs"
video_id: "vRng7u6ZBGs"
channel: "Databricks"
---

# Write Once, Governed Everywhere: A Hands-On Guide to Unity Catalog Functions

When multiple analysts and data engineers write their own transformations, subtle inconsistencies creep in. A data masking rule written in Python inside one notebook rarely matches the SQL snippet someone copied into a dashboard query. Worse, relying on individual analysts to remember to mask sensitive customer data is an open invitation for privacy leaks.

Unity Catalog functions solve this by storing reusable, governed functions directly inside your catalog schemas. You write the logic once in standard SQL, register it centrally, and make it available across every workspace, notebook, and query.

Here is a step-by-step walkthrough of how to build, test, and govern your data using Unity Catalog functions, based on a hands-on Databricks tutorial.

---

## The Challenge: Masking Data at Scale

To see this in action, imagine managing data for Santa’s workshop. Millions of letters pour in containing children's names and wishlist requests. The analytics team needs to analyze product demand without exposing children's personally identifiable information (PII).

The goal is to anonymize the names while preserving enough structure so analysts can still distinguish records—for instance, turning `"Alexander"` into `"A*******r"`.

---

## Step 1: Create a Reusable Masking Function

Instead of writing a custom regex or substring expression inside every downstream query, you can define a scalar function in Unity Catalog using standard SQL.

```sql
CREATE OR REPLACE FUNCTION mask_name(name STRING)
RETURNS STRING
LANGUAGE SQL
DETERMINISTIC
CONTAINS SQL
COMMENT 'Masks all characters except first and last'
RETURN CASE 
  WHEN length(name) <= 2 THEN name
  ELSE concat(
    substr(name, 1, 1),
    repeat('*', length(name) - 2),
    substr(name, length(name), 1)
  )
END;
```

![SQL definition of the mask_name function in Databricks notebook](/assets/images/2026-12-30-write-once-governed-everywhere-a-hands-on-guide-to-unity-catalog-functions/shot_01_00-00-36.jpg)

Because the function lives in a Unity Catalog catalog and schema, anyone with `EXECUTE` permissions on that schema can call it immediately.

You can verify the logic on test values right in your notebook:

![Test output showing masked names](/assets/images/2026-12-30-write-once-governed-everywhere-a-hands-on-guide-to-unity-catalog-functions/shot_02_00-00-44.jpg)

Names like `Emily` and `Jacob` are cleanly transformed into `E***y` and `J***b`.

---

## Step 2: Compose Functions for Safe Search

Unity Catalog functions can also be nested inside more complex workflows. Suppose an elf in inventory needs to see how many kids asked for a bicycle, but should never see raw full names in the query results.

You can write a table-valued function or modular search routine, such as `search_letters`, that automatically applies `mask_name` to the recipient column while filtering on keyword parameters:

![Search letters function executing with masked output](/assets/images/2026-12-30-write-once-governed-everywhere-a-hands-on-guide-to-unity-catalog-functions/shot_03_00-00-55.jpg)

Running `SELECT * FROM search_letters('bicycle')` returns the matching wishlist records with all names pre-masked. The person querying the data does not need to know how the masking algorithm works; they simply call the search routine.

---

## Step 3: Enforce Protection with Governed Views

Even with a dedicated function, you cannot always count on every query author to remember to call `mask_name(child_name)`. If someone writes `SELECT * FROM raw_letters`, raw personal data still gets exposed.

To close that loophole, wrap the masking function directly inside a governed view:

```sql
CREATE OR REPLACE VIEW v_safe_letters AS
SELECT 
  mask_name(child_name) AS child_name,
  letter_text,
  received_date
FROM raw_letters;
```

![Creating a governed view using the mask function](/assets/images/2026-12-30-write-once-governed-everywhere-a-hands-on-guide-to-unity-catalog-functions/shot_04_00-01-15.jpg)

When analysts inspect this view in the Unity Catalog table browser or query it from BI tools, the masked logic executes automatically.

![Previewing masked data in the Unity Catalog table browser](/assets/images/2026-12-30-write-once-governed-everywhere-a-hands-on-guide-to-unity-catalog-functions/shot_05_00-01-26.jpg)

By granting users access to `v_safe_letters` instead of the underlying `raw_letters` table, compliance becomes the default behavior rather than an afterthought.

---

## Step 4: Track Upstream and Downstream Lineage

Centralizing your logic inside Unity Catalog provides an immediate auditing advantage: automatic dependency tracking.

Whenever you create a view or function that references underlying tables, Databricks tracks how data moves between assets. Clicking the **Lineage** tab on any table or view reveals the full flow:

![Unity Catalog lineage graph showing upstream and downstream dependencies](/assets/images/2026-12-30-write-once-governed-everywhere-a-hands-on-guide-to-unity-catalog-functions/shot_06_00-01-36.jpg)

In this graph:
- **Upstream** shows the raw source tables feeding the dataset.
- **Downstream** highlights which views, dashboards, and notebooks consume it.

If an audit requires you to prove how sensitive columns are transformed before reaching end users, the lineage graph provides clear visual documentation without requiring manual flowcharts.

---

## Key Takeaways

- **Write once, use everywhere:** Storing SQL functions in Unity Catalog eliminates duplicate transformation code across notebooks and teams.
- **Bake security into views:** Calling your custom functions inside view definitions ensures sensitive data like PII is protected by default.
- **Automated visibility:** Unity Catalog automatically maps lineage between source tables, transformations, and downstream consumers, making compliance checks straightforward.

---

*Source: [Unity Catalog Functions Tutorial | Hands-On Challenge Day 5/12](https://www.youtube.com/watch?v=vRng7u6ZBGs) by Databricks.*
