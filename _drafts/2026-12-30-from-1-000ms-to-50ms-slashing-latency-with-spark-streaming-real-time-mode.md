---
title: "From 1,000ms to 50ms: Slashing Latency with Spark Streaming Real-Time Mode"
date: 2026-12-30
author: "Rabindra Jaiswal"
description: "A hands-on benchmark comparing Spark Structured Streaming's Micro-Batch Mode against Real-Time Mode (RTM), demonstrating how a single trigger adjustment drops P95 latency from over 1,000ms down to 50ms."
categories:
  - "Spark Streaming"
  - "Databricks"
  - "Real-time Mode"
  - "Low Latency"
  - "Data Engineering"
tags:
  - "spark streaming"
  - "databricks"
  - "real-time mode"
  - "low latency"
  - "data engineering"
source_url: "https://www.youtube.com/watch?v=eX1IqeNS1TM"
video_id: "eX1IqeNS1TM"
channel: "Databricks"
---

# From 1,000ms to 50ms: Slashing Latency with Spark Streaming Real-Time Mode

For years, Apache Spark Structured Streaming has relied on Micro-Batch Mode (MBM). Under the hood, Spark gathers incoming streaming events into tiny intervals, schedules a miniature job, and processes them as a batch. 

While micro-batching delivers tremendous throughput for typical data lake pipelines, it introduces an inherent latency floor. Even if your pipeline has almost nothing to do, the overhead of coordinating each micro-batch usually keeps processing times above several hundred milliseconds. 

If you are building pipelines for use cases like credit card fraud detection, algorithmic trading, or real-time IoT alerts, waiting a full second for a batch to clear is simply too long. 

In a technical walkthrough, Frank from Databricks showed how Spark Structured Streaming's **Real-Time Mode (RTM)** tackles this problem. By changing how events and checkpoints are handled, RTM cuts tail latency by roughly 95% with almost no changes to your code.

---

## Setting Up with Databricks Asset Bundles

Running specialized runtime configurations can sometimes require tedious manual setup. To make testing painless, the demo uses a **Declarative Automation Bundle (DAB)**. 

A DAB packages your notebooks, cluster configurations, storage volumes, and job definitions into structured YAML files. Instead of manually tweaking cluster flags to support Real-Time Mode, you deploy the entire environment with a single click.

![Deploying the Databricks Automation Bundle](/assets/images/2026-12-30-from-1-000ms-to-50ms-slashing-latency-with-spark-streaming-real-time-mode/shot_01_00-00-40.jpg)

Clicking the deploy action provisions everything required in the Databricks workspace:

1. Creates dedicated storage volumes for state management and checkpoints.
2. Defines automated job runs.
3. Provisions a compute cluster pre-configured with the appropriate runtime settings for Real-Time Mode.

![Cluster provisioning and job run status](/assets/images/2026-12-30-from-1-000ms-to-50ms-slashing-latency-with-spark-streaming-real-time-mode/shot_02_00-00-58.jpg)

Once the cluster finishes spinning up, the notebook runs a clean latency benchmark.

---

## The Baseline: Micro-Batch Mode (MBM)

To understand the gain, we first need a baseline. The demo begins by running a standard micro-batch trigger on streaming sensor data.

When measuring streaming performance, two metrics tell the real story:
* **P50 Latency (Median):** 50% of your records finish processing faster than this threshold.
* **P95 Latency (Tail):** 95% of your records finish faster than this threshold. This highlights worst-case behavior during brief spikes or scheduling delays.

![Micro-Batch Mode trigger and latency metrics](/assets/images/2026-12-30-from-1-000ms-to-50ms-slashing-latency-with-spark-streaming-real-time-mode/shot_03_00-02-18.jpg)

Under standard Micro-Batch Mode, the results clearly show the batching overhead:
* **P50 Latency:** ~600 ms (over half a second)
* **P95 Latency:** >1,000 ms (over a full second)

Even with small, lightweight events, the scheduler must continually open, execute, and close micro-batches. That cycle keeps P95 latency parked stubbornly above the one-second mark.

---

## The Switch: 20x Faster with Real-Time Mode

Instead of rewriting the pipeline logic or redesigning downstream tables, moving to Real-Time Mode only requires modifying the stream's trigger definition.

In the notebook, the trigger is changed to `real_time` with an asynchronous checkpoint interval set to 60 seconds:

```python
# Switching trigger definition to Real-Time Mode
.trigger(real_time="60 seconds")
```

Rather than collecting events into discrete batches, RTM keeps processing execution alive continuously, handling records as they arrive while persisting state checkpoints asynchronously in the background.

![Real-Time Mode trigger and updated latency results](/assets/images/2026-12-30-from-1-000ms-to-50ms-slashing-latency-with-spark-streaming-real-time-mode/shot_04_00-03-30.jpg)

The performance difference is night and day:

| Metric | Micro-Batch Mode (MBM) | Real-Time Mode (RTM) | Improvement |
| :--- | :--- | :--- | :--- |
| **P50 (Median)** | ~600 ms | **26 ms** | **~23x faster** |
| **P95 (Tail)** | >1,000 ms | **50 ms** | **~20x faster** |

By moving checkpointing to an asynchronous 60-second window and letting records flow straight through the compute engine, P95 latency drops to just 50 milliseconds.

---

## Under the Hood: Fast Prototyping Without External Brokers

One neat detail about this demo is how simple it is to test. Setting up a dedicated Apache Kafka cluster or Amazon Kinesis stream just to test latency can be time-consuming.

To bypass that friction, the demo uses Spark's internal `rate` data source paired with an in-memory sink helper function.

![Spark rate source and memory sink implementation](/assets/images/2026-12-30-from-1-000ms-to-50ms-slashing-latency-with-spark-streaming-real-time-mode/shot_05_00-04-04.jpg)

* **Spark `rate` source:** Generates mock sensor events internally at a steady frequency.
* **Memory sink helper:** Accepts stream output directly in memory, making it easy to query metrics without external network or disk bottlenecks.

While production environments will stream to and from Kafka, Kinesis, or Delta tables, this mock pattern lets you benchmark RTM mechanics immediately. 

When testing is complete, the Databricks Asset Bundle allows you to delete all deployed resources with one click, cleanly removing the cluster, jobs, and storage volumes without leaving orphan assets behind.

---

## Key Takeaways

* **Sub-Second Performance:** Switching to Real-Time Mode reduced P95 tail latency from over 1,000ms down to 50ms, while median P50 latency dropped from ~600ms to 26ms.
* **Minimal Code Changes:** Adopting RTM does not require rewriting transformation logic—it is primarily a matter of setting the trigger configuration and adjusting your checkpointing interval.
* **Frictionless Testing:** Using built-in `rate` streams and memory sinks lets teams validate real-time execution before connecting production message brokers like Kafka or Kinesis.
* **Infrastructure as Code:** Databricks Asset Bundles make it straightforward to spin up pre-configured streaming environments and tear them down cleanly after benchmarking.

---

*For a full visual walkthrough of the benchmark run, check out the original demo on [YouTube](https://www.youtube.com/watch?v=eX1IqeNS1TM) by Databricks.*
