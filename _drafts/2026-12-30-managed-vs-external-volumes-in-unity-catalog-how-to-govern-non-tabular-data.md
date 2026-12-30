---
title: "Managed vs. External Volumes in Unity Catalog: How to Govern Non-Tabular Data"
date: 2026-12-30
author: "Rabindra Jaiswal"
description: "Learn how to use Unity Catalog Volumes in Databricks to govern and access non-tabular files like PDFs, images, and Python packages across managed and external cloud storage."
categories:
  - "Databricks"
  - "Unity Catalog"
  - "Data Engineering"
  - "Data Governance"
  - "Cloud Storage"
tags:
  - "databricks"
  - "unity catalog"
  - "data engineering"
  - "data governance"
  - "cloud storage"
source_url: "https://www.youtube.com/watch?v=j_yfuLDbyN4"
video_id: "j_yfuLDbyN4"
channel: "Databricks"
---

# Managed vs. External Volumes in Unity Catalog: How to Govern Non-Tabular Data

Databricks has always made managing tabular data straightforward. But modern analytics and machine learning workloads rarely stop at structured tables. Teams regularly work with raw image collections, scanned PDF contracts, audio recordings, and custom compiled code libraries.

Traditionally, governing non-tabular files meant juggling direct cloud bucket credentials, hard-to-track IAM policies, and disconnected storage paths. Unity Catalog Volumes solves this by treating files as first-class citizens inside your lakehouse catalog hierarchy (`catalog.schema.volume`), right alongside your standard tables and views.

Here is a practical breakdown of how Volumes work, the core differences between managed and external volumes, and how to set them up inside Databricks.

---

## What Are Unity Catalog Volumes?

A **Volume** is a logical storage object inside Unity Catalog that provides governance, access control, and file management for any file format—structured, semi-structured, or unstructured.

Instead of writing custom scripts that connect to raw S3 or ADLS bucket URIs, engineers and data scientists can browse, read, and write files using familiar catalog paths. Unity Catalog governs every read and write using centralized permissions.

---

## Managed vs. External Volumes: What’s the Difference?

Unity Catalog offers two types of volumes depending on where your underlying files live.

![Managed vs External Volumes comparison slide](/assets/images/2026-12-30-managed-vs-external-volumes-in-unity-catalog-how-to-govern-non-tabular-data/shot_01_00-00-25.jpg)

### 1. Managed Volumes
With a **managed volume**, Databricks handles the underlying cloud storage path for you. 

* **Storage location:** Stored in the default storage location configured for the parent schema.
* **Credentials:** Requires zero extra cloud storage configuration or IAM roles.
* **Best for:** Fast ad-hoc file uploads, sharing common wheel packages across clusters, and rapid experimentation.

### 2. External Volumes
With an **external volume**, you register a directory that already exists inside your own cloud object storage (such as Amazon S3 or Azure Data Lake Storage).

* **Storage location:** Directly points to a specific cloud folder path via a registered Unity Catalog *External Location*.
* **Credentials:** Governed through Unity Catalog storage credentials without needing direct IAM access for every user.
* **Best for:** Existing data lakes, large archives of raw assets, and datasets managed by third-party upstream applications.

---

## How to Set Up an External Volume

To set up an external volume, navigate to the **Catalog** tab in your Databricks workspace.

1. Select your target catalog and schema (for example, `dev.default`).
2. Click **Create** in the upper-right corner and choose **Create Volume**.
3. Provide a volume name (such as `unstructured_data`).
4. Select **External Volume** as the volume type.
5. Choose a pre-configured **External Location** and enter the specific subfolder path within your cloud bucket where your files reside.

![External volume creation dialog in Databricks UI](/assets/images/2026-12-30-managed-vs-external-volumes-in-unity-catalog-how-to-govern-non-tabular-data/shot_02_00-01-18.jpg)

Once created, Databricks immediately displays the contents of that folder directly in the UI. 

For instance, if your S3 path contains a collection of training images and reference PDFs, they show up organized in the volume explorer:

![External volume overview displaying ingested files](/assets/images/2026-12-30-managed-vs-external-volumes-in-unity-catalog-how-to-govern-non-tabular-data/shot_03_00-01-49.jpg)

Switching over to the **Details** tab confirms that this volume is external and shows the exact S3 URI it maps to under the hood:

![Details tab showing external storage path metadata](/assets/images/2026-12-30-managed-vs-external-volumes-in-unity-catalog-how-to-govern-non-tabular-data/shot_04_00-02-00.jpg)

Users can now query or read these files from Python notebooks using standard paths like `/Volumes/dev/default/unstructured_data/sample_image.png`, without having to mount storage keys or expose bucket secrets.

---

## Using Managed Volumes for Libraries and CI/CD

Managed volumes are particularly handy when you need a simple, self-contained space to store files directly within a schema—no bucket setup required.

A common scenario is managing custom Python `.whl` (wheel) packages. Instead of uploading packages to multiple isolated cluster nodes or relying on external package feeds, you can create a managed volume named `libraries`:

![Managed volume explorer containing a Python wheel file](/assets/images/2026-12-30-managed-vs-external-volumes-in-unity-catalog-how-to-govern-non-tabular-data/shot_05_00-02-20.jpg)

Because the files reside in a managed volume, your clusters, automated jobs, and CI/CD pipelines can install the package directly from Unity Catalog during runtime.

---

## Centralized Access Control

Regardless of whether a volume is managed or external, access control works identically. 

By clicking the **Permissions** tab on any volume, administrators can grant fine-grained permissions to specific users, service principals, or account groups:

![Volume permissions interface for user and group access control](/assets/images/2026-12-30-managed-vs-external-volumes-in-unity-catalog-how-to-govern-non-tabular-data/shot_06_00-02-42.jpg)

You can assign standard Unity Catalog privileges like:
* **READ VOLUME:** Allows users to view and read files.
* **WRITE VOLUME:** Grants write, upload, and delete permissions within the folder.

This eliminates the need to configure separate cloud provider IAM policies whenever a data scientist needs access to a specific folder of PDFs or raw imagery.

---

## Key Takeaways

* **Unify file and table governance:** Volumes extend the same three-level namespace (`catalog.schema.volume`) and permission model used for tables to unstructured and semi-structured files.
* **Choose Managed for zero overhead:** Managed volumes use your schema’s default storage, making them ideal for code distribution, wheels, and ad-hoc analysis.
* **Choose External for existing buckets:** External volumes let you mount existing S3 or ADLS buckets without moving data or restructuring cloud paths.
* **Simpler cluster security:** Centralizing access in Unity Catalog avoids distributing cloud credentials across workspaces and compute environments.

---

*Source: [Unity Catalog: Setting Up Volumes](https://www.youtube.com/watch?v=j_yfuLDbyN4) by Databricks.*
