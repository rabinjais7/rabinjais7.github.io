---
title: "Getting Started with Databricks Asset Bundles: A Practical CI/CD Guide"
date: 2026-12-30
author: "Rabindra Jaiswal"
description: "Learn how Databricks Asset Bundles (DABs) bring code, resources, and target environments together into version-controlled YAML files for painless deployments across dev, staging, and production."
categories:
  - "Databricks"
  - "Dabs"
  - "Cicd"
  - "Data-engineering"
  - "Devops"
tags:
  - "databricks"
  - "dabs"
  - "cicd"
  - "data-engineering"
  - "devops"
source_url: "https://www.youtube.com/watch?v=kpUNTU7iy5M"
video_id: "kpUNTU7iy5M"
channel: "Databricks"
---

# Getting Started with Databricks Asset Bundles: A Practical CI/CD Guide

If you have ever managed Databricks workflows by clicking through the UI to rebuild jobs, update cluster sizes, and wire up permissions across multiple workspaces, you know how easy it is for things to fall out of sync. A missed environment variable or a forgotten schedule change can easily break production.

Databricks Asset Bundles (often called DABs) solve this problem by treating your entire Databricks project as Infrastructure-as-Code. 

In a quick walkthrough, Databricks solutions engineer Shruti Shah demonstrated how Asset Bundles package code, workflows, and execution environments into version-controlled YAML configurations. Here is a breakdown of how DABs work and how you can start using them.

---

## What Are Databricks Asset Bundles?

At its core, a Databricks Asset Bundle is a collection of source files and YAML configurations that define what a project runs and where it runs.

Every Databricks project generally comes down to three building blocks:

1. **Code:** The application logic, whether that is notebooks, Python wheel packages, JAR files, or dbt projects.
2. **Resources:** The platform infrastructure that executes the code, including Databricks Workflows, Delta Live Tables (DLT) pipelines, and MLflow experiments.
3. **Execution Environment:** The destination workspace, compute cluster sizing, access controls, and runtime permissions.

![Three components of a Databricks Asset Bundle: Code, Resources, and Execution Environment](/assets/images/2026-12-30-getting-started-with-databricks-asset-bundles-a-practical-ci-cd-guide/shot_01_00-00-44.jpg)

Instead of managing these three parts independently, a single `bundle.yaml` (or `databricks.yml`) file ties them together. The file acts as an orchestrator, telling Databricks exactly how to deploy your code and resources into specific target workspaces.

---

## Structuring Environments: Dev, Staging, and Production

A standard software engineering workflow relies on branch-based environments. DABs map directly to this model, allowing you to configure unique behavior for each step of your pipeline.

![Branching strategy and environment configuration across dev, staging, and production](/assets/images/2026-12-30-getting-started-with-databricks-asset-bundles-a-practical-ci-cd-guide/shot_02_00-01-36.jpg)

A standard three-tier promotion path looks like this:

* **Development (`dev` branch):** Deployed to your development workspace. To keep cloud costs low, your configuration can automatically spin up single-node clusters. Automated schedules are paused so runs only occur on demand, and individual developers have open permissions to iterate quickly.
* **Staging (`main` branch):** Deployed when a pull request merges to `main`. Staging closely mirrors production. Clusters scale up to production-like compute, runs can trigger on a weekly schedule for integration testing, and jobs execute under a dedicated service principal instead of an individual user's credentials.
* **Production (`release` branch):** Deployed to the production workspace. Here, configurations use maximum compute capacity, daily schedules run automatically, and all tasks are locked down under a production service principal.

Because your bundle file supports target-level overrides, you do not need to duplicate your entire project definition for each stage. You write the baseline resource definition once and override only the compute sizes, schedules, or workspace URLs for specific targets.

![Structure of a bundle definition file with targets and overrides](/assets/images/2026-12-30-getting-started-with-databricks-asset-bundles-a-practical-ci-cd-guide/shot_03_00-01-50.jpg)

---

## Creating an Asset Bundle in the Workspace UI

While you can generate and deploy bundles from the command line using the Databricks CLI, you can also scaffold them directly within the Databricks UI using Git Repos.

To get started:

1. Open your Databricks workspace and navigate to your user folder under **Repos** (connected to your Git provider).
2. Click the **Create** menu in the top right and select **Asset Bundle**.
3. Choose a template (for example, the **Default Python** template) or choose an empty project if you prefer to bring existing files.
4. Name your bundle and select which scaffolding files to generate. If you do not need a sample Python wheel, you can uncheck it and keep only the core job and pipeline templates.

![Creating a new asset bundle from a template in Databricks](/assets/images/2026-12-30-getting-started-with-databricks-asset-bundles-a-practical-ci-cd-guide/shot_04_00-02-52.jpg)

---

## Understanding the Bundle Configuration

Once generated, your project directory contains three key sections:

* `src/`: Houses your raw source code, notebooks, and scripts.
* `resources/`: Contains modular YAML definitions for your jobs and ETL pipelines.
* `databricks.yml`: The main entry point defining project metadata and environment targets.

![Inspecting databricks.yml target definitions and deployment modes](/assets/images/2026-12-30-getting-started-with-databricks-asset-bundles-a-practical-ci-cd-guide/shot_05_00-03-22.jpg)

Inside `databricks.yml`, the `targets` block determines how each environment behaves:

```yaml
targets:
  dev:
    mode: development
    default: true
    workspace:
      host: https://<workspace-url>.cloud.databricks.com

  prod:
    mode: production
    workspace:
      host: https://<workspace-url>.cloud.databricks.com
```

### Why Deployment Modes Matter

The `mode` parameter is one of the most useful safeguards in DABs:

* **`mode: development`**: Designed for shared workspaces. Databricks automatically prefixes deployed resource names with `[dev <username>]` so team members do not overwrite each other's jobs. It also automatically pauses all scheduled triggers, preventing accidental runs and unnecessary cloud compute spend while you are developing.
* **`mode: production`**: Keeps clean, production-ready resource names, respects active schedules, and expects runs to be initiated by automated CI/CD pipelines or service accounts.

---

## Deploying and Verifying Resources

When you are ready to test your pipeline in development, you can deploy it directly from the UI without touching the CLI.

1. Navigate to the **Deployments** tab within your bundle folder.
2. Select your target environment (e.g., `dev`) and click **Deploy**.
3. A review modal displays the execution plan, showing exactly which resources will be created, updated, or removed in the workspace.
4. Confirm by clicking **Deploy**.

![Reviewing planned changes before deploying to the development target](/assets/images/2026-12-30-getting-started-with-databricks-asset-bundles-a-practical-ci-cd-guide/shot_06_00-04-17.jpg)

Once the deployment finishes, open the **Workflows** and **Delta Live Tables** tabs in your workspace. You will see your newly generated job (such as `[dev username] demo_job`) and ETL pipeline ready for manual testing—isolated from production and safe from accidental scheduling.

---

## Key Takeaways

* **Unified Configuration:** Databricks Asset Bundles package code, compute, and workflow definitions into a single YAML-orchestrated project structure.
* **Built-in Safety Guardrails:** Setting `mode: development` prevents accidental costs by automatically pausing schedules and namespaces resources per user to prevent naming collisions.
* **Environment Overrides:** You only need to define your jobs and pipelines once; target-specific overrides handle differing cluster sizes, schedules, and service principals across Dev, Staging, and Prod.
* **Flexible Tooling:** You can scaffold and deploy bundles entirely inside the Databricks workspace UI via Git Repos, or integrate them into automated CI/CD pipelines using the Databricks CLI.

---

*Source: [Databricks Asset Bundles](https://www.youtube.com/watch?v=kpUNTU7iy5M) by Databricks, presented by Shruti Shah.*
