---
title: "Databricks Serverless Now Supports Scala and Java JARs: How to Get Started"
date: 2026-12-30
author: "Rabindra Jaiswal"
description: "Databricks Serverless Jobs now run compiled Scala and Java JARs natively. Here is how to configure your build tools, deploy artifacts via Unity Catalog volumes, and modernize existing JVM pipelines without cluster overhead."
categories:
  - "Databricks"
  - "Scala"
  - "Java"
  - "Serverless"
  - "Data Engineering"
tags:
  - "databricks"
  - "scala"
  - "java"
  - "serverless"
  - "data engineering"
source_url: "https://www.youtube.com/watch?v=phLTr-o-dqk"
video_id: "phLTr-o-dqk"
channel: "Databricks"
---

# Databricks Serverless Now Supports Scala and Java JARs: How to Get Started

Databricks Serverless compute has made it easy to run SQL queries and Python workflows without waiting for dedicated clusters to spin up. But if you maintain legacy JVM data pipelines or write all your processing logic in Scala or Java, you previously had to rely on standard all-purpose or job clusters. 

That changes with native support for Java and Scala JAR files on Serverless Jobs.

![Databricks Serverless Jobs now supports Java and Scala](/assets/images/2026-12-30-databricks-serverless-now-supports-scala-and-java-jars-how-to-get-started/shot_01_00-00-10.jpg)

You can now package your compiled JVM applications into a JAR and run them directly on serverless compute. Here is a walkthrough of how it works, how to configure your build, and where this pattern fits best.

---

## Step 1: Verify Your Build Tooling

Before creating your JAR, ensure your project uses a compatible build tool version. Databricks serverless runtime environments require the following minimum versions:

- **Scala**: SBT `1.11.7` or higher
- **Java**: Maven `3.9` or higher

![Build tool requirements: SBT 1.11.7+ or Maven 3.9+](/assets/images/2026-12-30-databricks-serverless-now-supports-scala-and-java-jars-how-to-get-started/shot_02_00-00-18.jpg)

For example, in a standard Scala project, open your `project/build.properties` file and make sure the SBT version matches the requirement:

```properties
sbt.version=1.11.7
```

One major relief when compiling: **you do not need to shade or bundle Spark dependencies into your fat JAR.** The serverless environment provides Apache Spark out of the box, keeping your compiled artifacts small and build times fast.

---

## Step 2: Configure and Trigger Your Serverless Task

Once your JAR is built, configuring it in Databricks takes only a minute:

1. Create a new task in Databricks Workflows.
2. Select **JAR** as the task type.
3. Specify your entry point by setting the **Main Class** (for instance, `com.example.etl.DailyAggregator`).
4. Select the serverless environment version and pass any required run arguments.

![Configuring a JAR task on Databricks Serverless Jobs](/assets/images/2026-12-30-databricks-serverless-now-supports-scala-and-java-jars-how-to-get-started/shot_03_00-00-26.jpg)

Because there is no cluster to provision or configure, your job starts almost immediately when triggered.

---

## Deployment Best Practices: Unity Catalog Volumes & Asset Bundles

If you manage production workloads, manually uploading JARs through the web UI can get messy. The recommended approach uses two Databricks features:

1. **Unity Catalog Volumes**: Store your compiled `.jar` files inside a governed Unity Catalog volume. This provides centralized permissions, auditing, and clean path management across workspaces.
2. **Databricks Asset Bundles (DABs)**: Define your jobs and dependencies as code. A single command (`databricks bundle deploy`) can upload your new JAR build to a volume and update the workflow definition automatically.

![Deploying JARs via Unity Catalog volumes and Databricks Asset Bundles](/assets/images/2026-12-30-databricks-serverless-now-supports-scala-and-java-jars-how-to-get-started/shot_04_00-00-42.jpg)

Databricks provides bundle templates specifically tailored for Scala and Java builds to help set up CI/CD pipelines quickly.

---

## When to Use Serverless JARs (and What to Avoid)

This feature is ideal for **unoptimized or legacy Scala and Java jobs** that run on fixed schedules. If you have older batch pipelines where spinning up dedicated VMs wastes money and cluster startup time slows you down, moving those JARs to serverless compute provides an immediate operational win.

![Current limitations for serverless JAR execution](/assets/images/2026-12-30-databricks-serverless-now-supports-scala-and-java-jars-how-to-get-started/shot_05_00-00-58.jpg)

However, it is not suitable for every pipeline just yet. Stick with dedicated compute clusters if your job relies on:

- Custom Spark configuration overrides (`spark.conf.set(...)` with low-level tuning).
- Custom logging handlers or proprietary appenders.
- Specialized storage formats or third-party data connectors not natively supported by Databricks Serverless.

If your code stays within standard Spark APIs and common connectors, serverless JARs will work smoothly.

---

## Key Takeaways

- **No more cluster warm-ups**: Java and Scala code can run directly on Databricks Serverless Jobs.
- **Check build versions**: Use SBT `1.11.7+` for Scala or Maven `3.9+` for Java.
- **Lighter artifacts**: Spark dependencies are supplied by the serverless runtime, so you don't have to package them.
- **Use modern deployment tools**: Pair Unity Catalog volumes with Databricks Asset Bundles for repeatable releases.
- **Keep complex jobs on classic compute**: Workloads needing deep Spark config changes or custom logging handlers should remain on standard job clusters for now.

---

*Source: Summarized from [Databricks' quick overview on Scala and Java Serverless optimization](https://www.youtube.com/watch?v=phLTr-o-dqk).*
