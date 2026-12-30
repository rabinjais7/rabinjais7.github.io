---
title: "Hands-On with Spark Declarative Pipelines: Streaming Real-Time Flight Data on Databricks Free Edition"
date: 2026-12-30
author: "Rabindra Jaiswal"
description: "Learn how to build a real-time IoT streaming pipeline with Spark Declarative Pipelines on Databricks Free Edition, blending Python, SQL materialized views, and Genie AI analytics."
categories:
  - "Databricks"
  - "Lakeflow"
  - "Apache-spark"
  - "Streaming"
  - "Data-engineering"
  - "Genie"
tags:
  - "databricks"
  - "lakeflow"
  - "apache-spark"
  - "streaming"
  - "data-engineering"
  - "genie"
source_url: "https://www.youtube.com/watch?v=krzr52wd4nM"
video_id: "krzr52wd4nM"
channel: "Databricks"
---

# Hands-On with Spark Declarative Pipelines: Streaming Real-Time Flight Data on Databricks Free Edition

Setting up real-time streaming architectures used to mean wrangling cluster configurations, managing checkpoint offsets, and orchestrating complex distributed jobs. 

With Spark Declarative Pipelines (part of Databricks Lakeflow), data engineering shifts toward declaring what your data models should look like rather than micromanaging how the engine executes them. Instead of writing low-level execution logic, you define your ingestion tables and transformed views, and the platform manages dependency graphs, compute spin-up, and continuous updates automatically.

In a recent demonstration, Frank from the Databricks technical marketing team showed how to build an end-to-end streaming pipeline from scratch using live avionics telemetry from the OpenSky Network. Best of all, the entire workflow can be built in minutes on Databricks Free Edition without incurring cloud compute bills.

Here is a step-by-step breakdown of how the pipeline works.

---

## The Minimal Architecture: Two Datasets and One Config Line

Building a streaming pipeline does not require dozens of scripts. At its core, this example relies on two simple objects:
1. **A PySpark Streaming Table:** Ingests raw telemetry points (coordinates, altitude, speed, callsigns) directly from OpenSky.
2. **A SQL Materialized View:** Aggregates live avionics metrics (such as minimum and maximum vertical climb rates) across active flights.

![Code repository showing streaming table and materialized view definitions](/assets/images/2026-12-30-hands-on-with-spark-declarative-pipelines-streaming-real-time-flight-data-on-databricks-free-edition/shot_01_00-00-24.jpg)

Because Databricks pipelines support polyglot development out of the box, you can mix Python for ingestion logic and SQL for analytical aggregations in the exact same directed acyclic graph (DAG).

---

## Step 1: Ingesting Live Telemetry into a Streaming Table

To start, create a new pipeline inside your Databricks workspace and assign it a catalog and schema. From there, you can either grab the starter PySpark snippet from the GitHub repository or use the built-in Databricks AI Assistant to generate the table definition for you.

```python
import dlt
from pyspark.sql.functions import *

@dlt.table(
    name="raw_flight_telemetry",
    comment="Live avionics stream from OpenSky Network"
)
def raw_flight_telemetry():
    return spark.readStream.format("opensky").load()
```

![Databricks AI assistant generating the streaming table Python code](/assets/images/2026-12-30-hands-on-with-spark-declarative-pipelines-streaming-real-time-flight-data-on-databricks-free-edition/shot_02_00-01-25.jpg)

To connect to external streaming endpoints, add a single dependency line in the pipeline configuration settings—conceptually just like running a `pip install` in a notebook.

Once you click **Run Pipeline**, compute spins up in seconds, and the streaming table begins populating with live aircraft telemetry: callsigns, origin country, timestamps, longitude, latitude, and barometric altitude.

![Live streaming table output showing incoming aircraft telemetry records](/assets/images/2026-12-30-hands-on-with-spark-declarative-pipelines-streaming-real-time-flight-data-on-databricks-free-edition/shot_03_00-02-08.jpg)

---

## Step 2: Aggregating Metrics with SQL Materialized Views

Once the raw data is streaming in, the next step is building analytics on top of it. In this pipeline, SQL is used to create a materialized view that continuously computes climb and descent rates across all active flights.

```sql
CREATE OR REPLACE MATERIALIZED VIEW flight_vertical_metrics AS
SELECT
  COUNT(*) AS active_aircraft_count,
  MIN(vertical_rate) AS min_vertical_rate_mps,
  MAX(vertical_rate) AS max_vertical_rate_mps,
  AVG(velocity) AS avg_velocity_mps
FROM LIVE.raw_flight_telemetry;
```

Running the pipeline again compiles the dependencies into a clear visual DAG. The streaming table handles continuous row-by-row ingestion (processing thousands of records in real time), while the downstream materialized view rolls them up into actionable summary statistics.

![Maximised pipeline DAG visualization with streaming table and materialized view](/assets/images/2026-12-30-hands-on-with-spark-declarative-pipelines-streaming-real-time-flight-data-on-databricks-free-edition/shot_04_00-03-00.jpg)

---

## Step 3: Natural Language Analytics with Databricks Genie

Once your tables are defined, you do not have to write custom dashboards or query scripts just to inspect the incoming data. With Databricks Genie, you can query Delta tables using plain English questions.

Genie converts conversational prompts into live queries and charts instantly. For example, asking:

> *"Show me the altitude versus velocity."*

immediately produces an interactive scatter plot showing the expected aerodynamic relationship: planes operating at higher cruising altitudes fly significantly faster.

![Databricks Genie natural language query showing altitude versus velocity scatter plot](/assets/images/2026-12-30-hands-on-with-spark-declarative-pipelines-streaming-real-time-flight-data-on-databricks-free-edition/shot_05_00-03-50.jpg)

You can ask spatial questions just as easily:

> *"Plot me the coordinates with altitude encoded as color."*

![Spatial coordinate plot colored by aircraft altitude highlighting data distribution](/assets/images/2026-12-30-hands-on-with-spark-declarative-pipelines-streaming-real-time-flight-data-on-databricks-free-edition/shot_06_00-04-08.jpg)

This generates a flight path visualization that makes it easy to spot outliers or potential data quality issues in your sensor feeds before downstream consumers are impacted.

---

## Key Takeaways

- **Declarative Simplifies Streaming:** Instead of writing complex cluster management code, Spark Declarative Pipelines let you define tables and views, leaving execution optimization to the engine.
- **Polyglot Pipelines:** You can combine PySpark streaming tables for connector ingestion and SQL materialized views for aggregations within the same pipeline.
- **Zero Cost to Learn:** The entire OpenSky IoT streaming demo can be deployed directly on Databricks Free Edition.
- **Conversational Exploration:** Databricks Genie allows engineers and analysts to inspect live streams, generate histograms, and catch anomalies using everyday language.

---

*For detailed setup steps and code templates, check out the official [Databricks tutorial video](https://www.youtube.com/watch?v=krzr52wd4nM) and the [Lakeflow OpenSky repository on GitHub](https://github.com/databricks/tmm/tree/main/Lakeflow-OpenSkyNetwork).*
