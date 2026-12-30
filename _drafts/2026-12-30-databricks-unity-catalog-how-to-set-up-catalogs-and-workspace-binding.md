---
title: "Databricks Unity Catalog: How to Set Up Catalogs and Workspace Binding"
date: 2026-12-30
author: "Rabindra Jaiswal"
description: "Learn how to organize multi-environment Databricks deployments using Unity Catalog and workspace binding, including how to safely expose production data to development workspaces as read-only."
categories:
  - "Databricks"
  - "Unity Catalog"
  - "Data Governance"
  - "Workspace Binding"
  - "Lakehouse"
tags:
  - "databricks"
  - "unity catalog"
  - "data governance"
  - "workspace binding"
  - "lakehouse"
source_url: "https://www.youtube.com/watch?v=aZ831_CiqZ0"
video_id: "aZ831_CiqZ0"
channel: "Databricks"
---

# Databricks Unity Catalog: How to Set Up Catalogs and Workspace Binding

When managing data across multiple software development lifecycle (SDLC) stages—like development, staging, and production—data platform teams run into a classic problem: developers often need realistic production data to build and debug pipelines, but giving a development environment write access to production storage is an accident waiting to happen.

Databricks Unity Catalog solves this through a feature called **workspace binding**. By default, catalogs can be seen by every workspace attached to a Unity Catalog metastore. With workspace binding, you can restrict catalogs to specific workspaces and even mount a production catalog into a development workspace in strictly read-only mode.

Here is a step-by-step walkthrough of how the architecture works and how to set it up.

---

## Unity Catalog's Three-Level Namespace

Before configuring isolation, it helps to understand how Unity Catalog structures data.

Unity Catalog operates at the Databricks account level. At the top sits a **Metastore**, which is a regional construct—typically one per cloud region (such as `us-east-1`). All your workspaces in that region attach to this single metastore.

Underneath the metastore sits a three-level namespace:

1. **Catalog:** The primary logical container for organizing data domains or environments (for example, `dev_catalog` vs. `prod_catalog`).
2. **Schema (or Database):** Logical groupings of related assets within a catalog (such as `sales` or `marketing`).
3. **Data Assets:** The actual tables, views, models, and volumes.

![Three-level namespace hierarchy overview](/assets/images/2026-12-30-databricks-unity-catalog-how-to-set-up-catalogs-and-workspace-binding/shot_01_00-00-38.jpg)

To query an asset from anywhere in the platform, you reference its full path:

```sql
SELECT * FROM prod_catalog.sales.customers;
```

Because permissions cascade down this tree (catalog &rarr; schema &rarr; table), granting access at the catalog level automatically flows down to the objects inside it.

---

## Inspecting an Isolated Development Catalog

Let's look at how an environment-specific catalog is typically configured in a dev workspace.

In this setup, a `dev_catalog` points to dedicated cloud storage—an Amazon S3 bucket managed through a Unity Catalog external location and storage credentials. 

![Dev catalog details tab and S3 storage location](/assets/images/2026-12-30-databricks-unity-catalog-how-to-set-up-catalogs-and-workspace-binding/shot_02_00-01-46.jpg)

By default, any new catalog in Unity Catalog allows access from every workspace connected to that metastore. To keep development separate from production, we can open the **Workspaces** tab on `dev_catalog`.

![Dev catalog workspace binding tab](/assets/images/2026-12-30-databricks-unity-catalog-how-to-set-up-catalogs-and-workspace-binding/shot_03_00-02-16.jpg)

By unchecking "All workspaces have access" and explicitly assigning only the development workspace with **Read & Write** permissions, we ensure our dev catalog cannot be accessed or modified from staging or production workspaces.

---

## Creating the Production Catalog with Dedicated Storage

Next, switch over to your production workspace to set up the production side. 

First, ensure you have an external location pointing to your production storage bucket (e.g., `prod-catalog-external-location` pointing to `s3://prod-catalog-bucket/...`).

To create the catalog:
1. Open the **Catalog** menu and click **Create a catalog**.
2. Name the catalog (for instance, `prod_catalog`).
3. Set the type to **Standard**.
4. Uncheck **Use default storage** and select your dedicated production external location.

![Creating prod catalog with external location selector](/assets/images/2026-12-30-databricks-unity-catalog-how-to-set-up-catalogs-and-workspace-binding/shot_04_00-02-55.jpg)

Click **Create**. The production catalog is now created and backed directly by its isolated production S3 bucket.

---

## Configuring Workspace Binding for Safe Read-Only Access

Once `prod_catalog` exists, open its **Workspaces** tab. Just like before, the metastore defaults to allowing all workspaces access.

To lock this down:
1. Uncheck **All workspaces have access**.
2. Click **Assign to workspaces**.
3. Select both the production workspace and the development workspace.
4. Set the production workspace to **Read & Write**.
5. Select the development workspace, click **Manage access level**, and change it to **Read-Only**.

![Updating dev workspace access to Read-Only](/assets/images/2026-12-30-databricks-unity-catalog-how-to-set-up-catalogs-and-workspace-binding/shot_05_00-03-55.jpg)

Click **Apply**. Now, Unity Catalog enforces this rule at the platform level: users in the development workspace can query tables in `prod_catalog`, but they cannot write, update, alter, or drop any data.

---

## Verifying Guardrails in the Dev Environment

To see the guardrail in action, navigate back to your development workspace and refresh the catalog explorer.

You will see `prod_catalog` appear in the catalog list alongside your `dev_catalog`. However, when inspecting the workspaces setting or looking at the schema view, it is clearly designated as read-only.

![Read-only catalog badge in dev workspace UI](/assets/images/2026-12-30-databricks-unity-catalog-how-to-set-up-catalogs-and-workspace-binding/shot_06_00-04-18.jpg)

If a developer runs queries against tables in `prod_catalog`, the query executes without issue. But if someone attempts to run a `CREATE TABLE`, `INSERT`, `DROP`, or `UPDATE` command against that catalog from the dev workspace, Databricks blocks the operation immediately.

This approach gives your engineering team access to real schemas and data for local testing while completely eliminating the risk of accidental writes to production.

---

## Key Takeaways

* **Unified Namespace:** Unity Catalog uses `catalog.schema.table` under a single account-level, regional metastore.
* **Opt-in Isolation:** Catalogs default to being accessible across all workspaces in the metastore. You must explicitly configure workspace binding to isolate environments.
* **Granular Access Modes:** Workspaces can be bound with either **Read & Write** or **Read-Only** access.
* **Safe Production Testing:** Binding a production catalog to a development workspace in Read-Only mode allows safe data inspection and testing without risk of accidental data modification or drops.

---

*Source: Walkthrough and screenshots based on [Unity Catalog: Setting up Catalogs and Workspace Binding](https://www.youtube.com/watch?v=aZ831_CiqZ0) by Databricks.*
