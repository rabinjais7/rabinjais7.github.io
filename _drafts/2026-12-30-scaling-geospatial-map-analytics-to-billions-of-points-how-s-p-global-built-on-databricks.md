---
title: "Scaling Geospatial Map Analytics to Billions of Points: How S&P Global Built on Databricks"
date: 2026-12-30
author: "Rabindra Jaiswal"
description: "Discover how S&P Global Commodity Insights replaced separate GIS databases with native Delta Lake tables, using Databricks Spatial SQL and Uber's H3 grid to run interactive map queries across 4.7 billion points."
categories:
  - "Databricks"
  - "Geospatial"
  - "Delta Lake"
  - "H3"
  - "SQL"
tags:
  - "databricks"
  - "geospatial"
  - "delta lake"
  - "h3"
  - "sql"
source_url: "https://www.youtube.com/watch?v=uB9RL7frdwI"
video_id: "uB9RL7frdwI"
channel: "Databricks"
---

# Scaling Geospatial Map Analytics to Billions of Points: How S&P Global Built on Databricks

Anyone who has built an interactive web map on top of enterprise data knows the familiar architectural wall: the source data lives in a data lake or lakehouse, but the map application can't query it directly.

To give users snappy bounding-box searches, engineering teams typically build complex ETL pipelines that export geographic coordinates into dedicated spatial databases like PostGIS or specialized document stores.

At small scale, this setup works. But as datasets expand into hundreds of millions or billions of records, the cracks multiply quickly. Storage costs double, sync pipelines lag behind real-time changes, and end users find themselves trapped in an awkward UI loop whenever they want to filter by attributes that didn't make the cut during the export.

In a joint presentation, Michael Johns (Geospatial Product Specialist at Databricks) and Hubert Buezki (Geospatial Engineer at S&P Global Commodity Insights) walked through how S&P Global dismantled this dual-database pattern. By pairing Databricks Spatial SQL with Uber's H3 hierarchical indexing, they brought sub-second map querying directly to Delta Lake, scaling smoothly from tens of millions to **4.7 billion data points**.

Here is how their architecture works, why it replaces legacy spatial databases, and how you can implement the same query pattern.

---

## The Bottleneck: Why Dedicated Spatial Databases Break Down

S&P Global Commodity Insights operates at enormous scale. Their Advanced Data Workbench (ADW) handles over 75,000 daily jobs across 37,000 tables, powering analytics for more than 1,000 internal users and customer-facing tools like Platts Connect.

Historically, supporting interactive map views required pushing enriched coordinates out of ADW and into external spatial database clusters.

![Before vs. After architecture comparison diagram showing elimination of external spatial databases](/assets/images/2026-12-30-scaling-geospatial-map-analytics-to-billions-of-points-how-s-p-global-built-on-databricks/shot_04_00-25-05.jpg)

This split architecture introduced three major headaches:

1. **Compounding storage and compute bills:** Every write into external databases incurred extra data transfer, transformation compute, and redundant cloud storage.
2. **Data freshness lag:** Downstream clients rarely saw true real-time data because sync jobs had to run, validate, and index updates.
3. **The wide-table dilemma:** Source tables in commodity intelligence often span hundreds of business columns. External spatial databases rarely store all of them. If an analyst viewing a map wanted to filter vessel movements by a niche operational attribute, they had to leave the map, spin up an ad-hoc query on the lakehouse, wait for a temporary table, and reload the interface.

The engineering challenge was straightforward: query wide Delta Lake tables in place through a Serverless SQL Warehouse without sacrificing map responsiveness.

---

## Native Spatial SQL on the Lakehouse

Databricks eliminated the need for external spatial databases by introducing native `GEOMETRY` and `GEOGRAPHY` data types alongside 80+ standard spatial SQL functions (`ST_*`).

![Databricks Spatial SQL overview showing 80+ ST functions and language bindings](/assets/images/2026-12-30-scaling-geospatial-map-analytics-to-billions-of-points-how-s-p-global-built-on-databricks/shot_03_00-14-45.jpg)

Rather than bolting on external third-party JARs, these functions execute natively within Databricks' vectorized **Photon engine**. Because they adhere to open data specifications established alongside Apache Parquet and Apache Iceberg communities, the geometry definitions remain fully standard across SQL, Python, and Scala workflows.

```sql
-- Example: Creating geometry points directly on ingest
SELECT 
  pickup_time,
  passenger_count,
  trip_distance,
  ST_Point(pickup_longitude, pickup_latitude) AS pickup_geom
FROM raw_taxi_trips;
```

Governance carries over automatically. Unity Catalog secures geometry columns, tables, and views with the same fine-grained access control rules applied to normal enterprise data.

---

## Scaling to 4.7 Billion Points: The H3 Viewport Strategy

Standard spatial filters like `ST_Intersects(geom, ST_MakeEnvelope(...))` work well when a user zooms in to a single street corner. But what happens when an analyst zooms out to view the entire Northeast corridor?

If a map query attempts to pull back 30 million raw GPS coordinates across the network to render in a browser, the application will freeze.

To solve this, S&P Global adopted **Uber's H3 Discrete Global Grid System**. H3 partitions the globe into hexagonal cells across 16 hierarchical resolution levels. Instead of shipping raw geometry points to the front-end, the backend dynamically rolls data up into hexagons matching the user's viewport zoom level.

![Data engineering pipeline diagram comparing 33M and 4.7B record preparation paths](/assets/images/2026-12-30-scaling-geospatial-map-analytics-to-billions-of-points-how-s-p-global-built-on-databricks/shot_01_00-07-10.jpg)

### 1. Multi-Resolution Pre-Indexing
During data ingestion, Databricks transforms raw latitude and longitude coordinates into 64-bit integer H3 cell IDs at multiple resolutions (e.g., resolutions 8, 10, and 12). Resolution 8 cells cover neighborhood scales (~0.7 km²), while resolution 12 covers small parcels (~300 m²).

```sql
-- Pre-calculating H3 cell IDs at different resolutions
SELECT 
  trip_id,
  pickup_datetime,
  h3_longlatash3(pickup_longitude, pickup_latitude, 8)  AS h3_res8,
  h3_longlatash3(pickup_longitude, pickup_latitude, 10) AS h3_res10,
  h3_longlatash3(pickup_longitude, pickup_latitude, 12) AS h3_res12
FROM trip_data;
```

### 2. Viewport-Driven Aggregations
When the user pans or zooms, the front-end sends the bounding box coordinates of the visible screen. The query then executes a two-phase calculation:

![Code and architectural diagram of H3 viewport covering and aggregation query pattern](/assets/images/2026-12-30-scaling-geospatial-map-analytics-to-billions-of-points-how-s-p-global-built-on-databricks/shot_05_00-29-30.jpg)

1. **Covering subquery:** A built-in H3 function computes the set of hexagon IDs covering the map viewport at the target zoom level.
2. **GROUP BY aggregation:** A fast standard SQL aggregation groups records by those cell IDs, returning pre-aggregated metrics (like point counts, average fare, or transit delay) rather than millions of individual rows.

```sql
-- Conceptual viewport aggregation query
WITH viewport_cells AS (
  SELECT explode(h3_coverings(ST_MakeEnvelope(:min_lon, :min_lat, :max_lon, :max_lat), :target_res)) AS cell_id
)
SELECT 
  t.h3_res8 AS cell_id,
  COUNT(1) AS event_count,
  AVG(t.trip_duration) AS avg_duration
FROM trip_data t
JOIN viewport_cells v ON t.h3_res8 = v.cell_id
GROUP BY t.h3_res8;
```

Because the output is simply a few dozen to a few hundred aggregated hexagon values, the front end updates effortlessly—whether querying 33 million rows or 4.7 billion.

![Databricks reference app displaying interactive H3 hexagonal aggregation over Manhattan](/assets/images/2026-12-30-scaling-geospatial-map-analytics-to-billions-of-points-how-s-p-global-built-on-databricks/shot_02_00-12-20.jpg)

---

## What’s Next for Lakehouse Geospatial

As Databricks moves native Spatial SQL from public preview toward General Availability, the geospatial roadmap is expanding across several fronts:

![Databricks Geospatial roadmap slide highlighting Spark 4.1 SPIP and join performance](/assets/images/2026-12-30-scaling-geospatial-map-analytics-to-billions-of-points-how-s-p-global-built-on-databricks/shot_06_00-34-40.jpg)

- **Vectorized Spatial Joins:** Deeper engine optimizations focused specifically on massive point-in-polygon and polygon-on-polygon execution speeds.
- **Spark 4.1 Native Spatial SPIP:** Open-source Spark improvements bringing standardized spatial types and expressions directly to the core engine.
- **Apache Iceberg v3 & Delta Uniform:** Full interoperability for geospatial types across modern open table specifications, allowing Delta Lake and Iceberg tables to share spatial structures natively.
- **Broader Geography Functions:** Expanded mathematical support for spherical (geodetic) coordinate operations alongside planar geometries.

---

## Key Takeaways

- **Ditch external spatial data copies:** Storing geometry alongside operational data in Delta Lake eliminates double storage costs and data synchronization lag.
- **Wide tables stay interactive:** Analysts can filter on any business metric without asking data engineering to spin up auxiliary export pipelines.
- **H3 solves the zoom-out performance wall:** Converting coordinates into hierarchical integers allows Serverless SQL Warehouses to run rapid `GROUP BY` aggregations across billions of points in seconds.
- **Open standards reduce lock-in:** The convergence of spatial types across Apache Parquet, Iceberg, and Delta Lake ensures your spatial tables remain portable.

---

*To learn more and see the implementation details, watch the full webinar on [Databricks' YouTube Channel](https://www.youtube.com/watch?v=uB9RL7frdwI).*
