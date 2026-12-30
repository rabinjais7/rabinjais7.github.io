---
title: "Databricks Lakebase Autoscaling: How Serverless Postgres Scales from Peak Rush to Zero"
date: 2026-12-30
author: "Rabindra Jaiswal"
description: "Databricks Lakebase decouples Postgres compute from storage, allowing databases to automatically scale from 1 to 64 compute units during heavy traffic, scale down when idle, and suspend to zero overnight without dropping connections."
categories:
  - "Databricks"
  - "Lakebase"
  - "Postgres"
  - "Serverless"
  - "Autoscaling"
  - "Database"
tags:
  - "databricks"
  - "lakebase"
  - "postgres"
  - "serverless"
  - "autoscaling"
  - "database"
source_url: "https://www.youtube.com/watch?v=kmfZayZ3tFA"
video_id: "kmfZayZ3tFA"
channel: "Databricks"
---

# Databricks Lakebase Autoscaling: How Serverless Postgres Scales from Peak Rush to Zero

Most real-world databases have an uneven day.

Think of a local coffee shop's ordering system. Almost nothing happens overnight. Then 8:00 AM hits, orders flood in, and the database has to execute heavy queries across hundreds of thousands of sales records. By late afternoon, traffic drops to a trickle.

With traditional, fixed-size database instances, you have to provision for that 8:00 AM peak. That means you are paying for maximum compute capacity 24 hours a day, even while it sits completely idle at 2:00 AM. 

Databricks Lakebase tackles this problem by separating compute from storage. Because query engines and underlying data live in decoupled layers, Lakebase can resize or suspend Postgres compute on the fly without copying your data or forcing a database reboot.

Here is a hands-on look at how Lakebase autoscaling works, how it behaves under load, and what happens when traffic drops off completely.

---

## Defining Compute Bounds in Lakebase

Lakebase measures compute capacity in **Compute Units (CUs)**. Each Compute Unit provides roughly 2 GB of memory with a proportional allocation of CPU.

Instead of locking yourself into a single instance size, you define an operational boundary under **Edit compute**: a minimum and a maximum unit range.

![Lakebase Edit Compute configuration screen showing autoscaling min and max sliders](/assets/images/2026-12-30-databricks-lakebase-autoscaling-how-serverless-postgres-scales-from-peak-rush-to-zero/shot_01_00-00-58.jpg)

A few key rules govern this range:
- **Maximum spread:** Your range can span up to 16 compute units wide. If you pull your upper ceiling to 24 units, Lakebase automatically bumps the floor to 8 units to maintain that 16-unit window.
- **Upper limit:** You can scale all the way up to 64 compute units if you need serious horsepower.
- **Dynamic sizing:** Lakebase observes real-time CPU, memory pressure, and active data usage to determine the exact number of units to run within your bounds.

For this test, the database was configured with a minimum of 1 unit (~2 GB RAM) and a maximum of 8 units (~17 GB RAM), with scale-to-zero enabled.

---

## The Morning Rush: Latency Drops as Compute Steps Up

To simulate the morning rush, a load test ran realistic transactional queries against a table with 200,000 rows. Each request fetched a customer's last five orders and performed an aggregation rollup across the entire dataset.

When the rush started with 4 concurrent clients running on the 1-unit baseline, the initial queries took roughly 1.5 seconds. 

![Terminal showing pgbench latency dropping from 1.5s to 400ms during the morning rush](/assets/images/2026-12-30-databricks-lakebase-autoscaling-how-serverless-postgres-scales-from-peak-rush-to-zero/shot_02_00-02-05.jpg)

As Lakebase detected the bottleneck, it began provisioning more compute units automatically. You can see the progression directly in the terminal output:
1. Latency dropped from ~1.5s down to 900ms.
2. It quickly tightened to under 600ms.
3. It finally stabilized at around 400ms.

Throughput more than quadrupled—all without modifying client code, altering connection pools, or adjusting database parameters.

Checking the **Monitoring** dashboard during this period confirms the resource shift. As client pressure increased, allocated memory climbed in distinct steps, reaching the 8-unit ceiling (around 17 GB of RAM).

![Lakebase Monitoring tab showing memory allocation climbing toward 17 GB](/assets/images/2026-12-30-databricks-lakebase-autoscaling-how-serverless-postgres-scales-from-peak-rush-to-zero/shot_03_00-02-24.jpg)

---

## Hitting the Ceiling: Protecting Your Budget

What happens when traffic surges past your planned capacity? 

When the test ramped up to 16 clients, throughput jumped to roughly 26 requests per second. But when traffic pushed further to 48 clients, throughput hit a wall at about 25 requests per second, and response latencies began to rise.

This wasn't a failure—it was the autoscaling ceiling doing exactly what it was configured to do. The database reached the 8-unit limit, maxing out its available CPU. If you want higher throughput under that kind of load, you can lift the ceiling toward 64 units. If not, the upper bound ensures a sudden traffic burst never results in runaway cloud spend.

---

## Reliability Verification: Zero Dropped Connections

The biggest fear when scaling any stateful relational database on the fly is connection churn. If scaling a database means restarting Postgres or severing active client connections, it isn't practical for production.

To test this, an independent connection probe queried the database once every second throughout the entire scaling cycle.

![Connection probe terminal output showing 165/165 successful queries](/assets/images/2026-12-30-databricks-lakebase-autoscaling-how-serverless-postgres-scales-from-peak-rush-to-zero/shot_04_00-03-07.jpg)

The result: **165 out of 165 queries succeeded**. There were zero query errors, zero connection drops, and zero database restarts while compute expanded from 2 GB to 17 GB of memory.

---

## Winding Down and Scaling to Zero

Once the morning rush subsided and traffic stopped, Lakebase began reclaiming unused resources.

![Monitoring tab showing compute memory scaling back down to the 2 GB baseline](/assets/images/2026-12-30-databricks-lakebase-autoscaling-how-serverless-postgres-scales-from-peak-rush-to-zero/shot_05_00-03-35.jpg)

A few minutes after the traffic stopped, allocated memory dropped back down from 17 GB to the 2 GB minimum baseline. You stop paying for the peak compute the moment the rush ends.

### Overnight Scale-to-Zero and Wakeup Latency

For overnight hours or internal environments that see long stretches of silence, Lakebase supports scale-to-zero. 

With a 60-second idle timeout configured, the compute instance suspends completely after one minute without queries. While suspended, compute costs drop to zero.

When the next query arrives, Lakebase wakes the instance up automatically. Across five consecutive wake-up tests, cold starts were remarkably fast:

![Terminal showing scale-to-zero wake-up query latencies averaging ~2.46 seconds](/assets/images/2026-12-30-databricks-lakebase-autoscaling-how-serverless-postgres-scales-from-peak-rush-to-zero/shot_06_00-04-20.jpg)

The initial query after an idle suspension returned in **2.35 to 2.80 seconds**, with a **median response time of 2.46 seconds**. Every subsequent query after that initial wake-up ran at normal, warm-query speed.

---

## How to Configure Lakebase for Your Workloads

Depending on your environment, you will want to approach autoscaling configuration differently:

- **Development, Staging, and Internal Tools:** Enable scale-to-zero with a low minimum (e.g., 1 CU). These environments frequently sit idle overnight and on weekends. Suspending compute when developers are offline eliminates idle spend.
- **Production Workloads with Steady Baselines:** If your app has continuous 24/7 traffic, set a non-zero minimum CU to cover your baseline load and turn scale-to-zero off. Lakebase offers a 25% discount for that baseline capacity because it runs as always-on compute, while autoscaling remains active to absorb unexpected surges.
- **Set Realistic Ceilings:** Pick your maximum CUs based on the largest traffic spike your application expects and the maximum budget you are willing to spend.

---

## Key Takeaways

- **Decoupled Architecture:** Lakebase splits Postgres compute from persistent storage, letting instances resize or pause without moving data.
- **Seamless Scaling:** Under load, response times dropped from 1.5 seconds to 400ms while throughput quadrupled, recording zero dropped connections across 165 continuous probe queries.
- **Cost Caps:** You retain hard control over spending by bounding your compute units (up to a 16-unit spread, maxing out at 64 CUs).
- **Fast Cold Starts:** Scaling to zero cuts compute costs to $0 when idle, and the instance wakes up on the next query with a median cold start of ~2.46 seconds.
- **Baseline Savings:** Production setups can reserve a discounted baseline for everyday traffic while relying on autoscaling to manage high-volume peaks.

---

*Source: [Databricks YouTube Channel](https://www.youtube.com/watch?v=kmfZayZ3tFA)*
