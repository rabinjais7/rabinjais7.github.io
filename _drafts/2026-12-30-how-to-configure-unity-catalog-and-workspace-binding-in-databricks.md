---
title: "How to Configure Unity Catalog and Workspace Binding in Databricks"
date: 2026-12-30
author: "Rabindra Jaiswal"
description: "Learn how to isolate development and production environments in Databricks Unity Catalog using dedicated cloud storage and workspace binding."
categories:
  - "Databricks"
  - "Unity Catalog"
  - "Data Governance"
  - "Workspace Binding"
  - "Cloud Security"
tags:
  - "databricks"
  - "unity catalog"
  - "data governance"
  - "workspace binding"
  - "cloud security"
source_url: "https://www.youtube.com/watch?v=Ea7Ds1jCgtA"
video_id: "Ea7Ds1jCgtA"
channel: "Databricks"
---

# How to Configure Unity Catalog and Workspace Binding in Databricks

When managing enterprise data, keeping development and production environments clean and secure is one of the hardest parts of the job. By default in Databricks, when you create a new catalog under a Unity Catalog metastore, every connected workspace can see it. If left unchecked, someone testing an experiment in a development workspace could accidentally alter or overwrite a live production table.

Workspace binding solves this problem. It allows administrators to isolate catalogs by workspace and apply fine-grained controls, like letting developers read production data for analysis without the ability to modify it.

Here is a step-by-step walkthrough of how to set up catalogs with dedicated storage and apply workspace binding across development and production environments.

---

## Catalog Setup and Permission Inheritance

Before setting up production rules, it helps to look at how a catalog is constructed. 

In Unity Catalog, permissions work like a tree. Any broad permissions granted at the catalog level automatically trickle down through schemas to every table and view within that catalog. For example, if you grant a user group `SELECT` permission on a catalog, they immediately have read access to all data stored within it.

Separating data physically is equally important. Rather than relying on the metastore's default storage, you can link each catalog directly to a specific cloud storage container, like an AWS S3 bucket.

![Dev catalog storage location details showing an S3 bucket](/assets/images/2026-12-30-how-to-configure-unity-catalog-and-workspace-binding-in-databricks/shot_01_00-00-22.jpg)

When you look at the **Workspaces** tab of a properly isolated development catalog, you will notice that the default option—*All workspaces have access*—is disabled. Instead, it is bound directly to the dev workspace with read-and-write permissions.

![Workspaces tab showing dev catalog bound strictly to dev workspace](/assets/images/2026-12-30-how-to-configure-unity-catalog-and-workspace-binding-in-databricks/shot_02_00-00-47.jpg)

This ensures that development experiments stay strictly within the development perimeter.

---

## Creating a Production Catalog with Dedicated Storage

Now, let's step into the production workspace to create a production-grade catalog.

First, make sure you have an external location configured that points to your production cloud storage bucket (such as `s3://my-company-prod-catalog`). This guarantees that production data files are physically separated from your development buckets.

To create the catalog:

1. In the Catalog Explorer, click the **+** button and select **Create a catalog**.
2. Enter a descriptive catalog name.
3. Select **Standard** as the catalog type.
4. Uncheck **Use default storage** and select your dedicated production external location from the dropdown.

![Catalog creation dialog with external location selection](/assets/images/2026-12-30-how-to-configure-unity-catalog-and-workspace-binding-in-databricks/shot_03_00-01-23.jpg)

Once created, you can navigate to the catalog's **Details** tab to verify that the storage root is pointing directly to your production S3 bucket.

---

## Restricting Access Using Workspace Binding

By default, Unity Catalog exposes new catalogs to every workspace linked to the metastore. To keep production data safe, you must turn off this setting.

1. Navigate to the **Workspaces** tab of your new catalog.
2. Uncheck the default option: **All workspaces have access**.
3. Click **Assign to workspaces**.

![Assigning workspaces and unchecking default access](/assets/images/2026-12-30-how-to-configure-unity-catalog-and-workspace-binding-in-databricks/shot_04_00-01-53.jpg)

In this scenario, select both the production and development workspaces. You want your production workspace to retain full access, but you can restrict the dev workspace to protect against human error.

To adjust the dev workspace permissions:
1. Select the development workspace from the list.
2. Click **Manage access level**.
3. Change the access level from **Read & Write** to **Read-only**.
4. Click **Apply**.

![Setting dev workspace access level to read-only](/assets/images/2026-12-30-how-to-configure-unity-catalog-and-workspace-binding-in-databricks/shot_05_00-02-13.jpg)

With this configuration, the dev environment can safely consume production data without any risk of accidental writes, schema migrations, or deletions.

---

## Verifying Isolation and Read-Only Boundaries

To verify the setup, switch back to the development workspace and refresh the Catalog Explorer.

The production catalog will appear in the catalog list, but it will carry a visible **Read-only** badge next to its name.

![Dev workspace showing production catalog with read-only badge](/assets/images/2026-12-30-how-to-configure-unity-catalog-and-workspace-binding-in-databricks/shot_06_00-02-32.jpg)

If an analyst or engineer tries to execute a write operation—such as running `CREATE TABLE` or inserting records into a schema inside that catalog—Databricks will block the command immediately. 

This approach provides a clean balance between developer agility and governance: teams can test pipelines and inspect production-like datasets directly from their dev workspace without needing copy jobs or risking production uptime.

---

## Key Takeaways

- **Default visibility is open:** New catalogs are accessible to all workspaces attached to the metastore unless you configure workspace binding.
- **Hierarchical permissions:** Permissions set at the catalog level cascade down into schemas, tables, and views. Keep top-level grants as narrow as possible.
- **Isolate storage layers:** Map catalogs to dedicated external cloud storage buckets to maintain clear physical boundaries between environments.
- **Granular workspace bindings:** Use workspace binding to allow read-only access for development teams, giving them access to live data without write privileges.

---

*For a full video walkthrough, check out the original guide on YouTube: [Unity Catalog: Setting up Catalogs and Workspace Binding](https://www.youtube.com/watch?v=Ea7Ds1jCgtA).*
