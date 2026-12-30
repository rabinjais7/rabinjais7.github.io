---
title: "Connecting Databricks Serverless Compute to Firewalled Data Sources with NCC"
date: 2026-12-30
author: "Rabindra Jaiswal"
description: "Learn how Databricks Network Connectivity Configuration (NCC) provides stable outbound IP ranges for serverless compute, enabling secure connections to firewalled data sources."
categories:
  - "Databricks"
  - "Serverless"
  - "Networking"
  - "AWS"
  - "Security"
  - "Cloud"
tags:
  - "databricks"
  - "serverless"
  - "networking"
  - "aws"
  - "security"
  - "cloud"
source_url: "https://www.youtube.com/watch?v=ssPWIDcKhJ4"
video_id: "ssPWIDcKhJ4"
channel: "Databricks"
---

# Connecting Databricks Serverless Compute to Firewalled Data Sources with NCC

Moving workloads to serverless compute on Databricks removes the burden of managing virtual machines, warm-up times, and cluster sizing. But it also introduces a common networking hurdle: if the compute no longer runs inside your own cloud account, what IP addresses do you give your network security team to allowlist on external databases and APIs?

Without a predictable public IP, connecting a serverless notebook or SQL warehouse to a firewalled external database can feel like a dead end.

Databricks addresses this with **Network Connectivity Configuration (NCC)**. In this guide, we will break down how Databricks networking works under the hood and walk through setting up an NCC in AWS to expose stable, predictable IP ranges for your firewalled data sources.

---

## Databricks Architecture: Classic vs. Serverless Networking

To understand why NCC exists, it helps to look at how Databricks splits responsibilities across two architectural layers: the **control plane** and the **compute plane**.

![Databricks Control Plane and Compute Plane architectural breakdown](/assets/images/2026-12-30-connecting-databricks-serverless-compute-to-firewalled-data-sources-with-ncc/shot_01_00-01-20.jpg)

- **The Control Plane**: Managed entirely by Databricks, this layer hosts backend services, notebook management, user interfaces, and the job scheduler. When you log in to Databricks and click "Run", you interact with the control plane.
- **The Compute Plane**: This is where clusters spin up and code actually executes. 

The compute plane comes in two primary setups:

### 1. Classic Compute
In classic compute, the cluster instances spin up inside a Virtual Private Cloud (VPC) located in your own AWS account. 

![Classic compute VPC NAT Gateway traffic flow diagram](/assets/images/2026-12-30-connecting-databricks-serverless-compute-to-firewalled-data-sources-with-ncc/shot_02_00-02-20.jpg)

When a classic cluster needs to query an external data warehouse protected by an ingress firewall, the network path is straightforward. Outbound traffic routes from your private subnets through your VPC's NAT Gateway. Because you own that NAT Gateway, it has a fixed public Elastic IP address. You can easily copy that single IP and hand it to your security team to add to the firewall's inbound allowlist.

### 2. Serverless Compute
With serverless compute, the execution environment runs inside cloud accounts managed directly by Databricks. Infrastructure scaling, OS patches, and networking setup are abstracted away. 

However, because those compute instances do not reside in your VPC, they do not route through your NAT Gateways. Outbound requests originate from a dynamic, Databricks-managed fleet. If an external PostgreSQL instance or enterprise REST API restricts ingress by IP, your serverless jobs will be blocked by default.

---

## What is Network Connectivity Configuration (NCC)?

A **Network Connectivity Configuration (NCC)** is an account-level, regional construct inside Databricks that manages outbound network routing for serverless compute resources.

![Overview slide of the 3 primary use cases for NCC](/assets/images/2026-12-30-connecting-databricks-serverless-compute-to-firewalled-data-sources-with-ncc/shot_03_00-03-50.jpg)

NCC provides three core network capabilities:
1. **Stable Outbound IP CIDR Blocks**: It allocates a designated pool of public IP ranges for serverless compute in a given region, giving you static blocks to add to firewall allowlists.
2. **AWS PrivateLink Endpoints**: It enables private, internal network connectivity to services running in AWS without routing over the public internet.
3. **Shared Gateway Endpoints**: It provides secure paths to supported cloud services.

> **Note on AWS S3 and DynamoDB**: NCC firewall allowlisting does not apply to Amazon S3 or DynamoDB traffic. For in-region access to these two services, Databricks serverless compute uses internal AWS gateway endpoints directly.

---

## Prerequisites and Regional Limits

Before creating an NCC, keep the following requirements in mind:

- **Databricks Plan**: Your workspace must be on the **Premium plan** or above.
- **Admin Access**: You must hold **Databricks Account Admin** permissions to create and manage NCC objects in the Account Console.
- **Regional Quotas**: You can create up to **10 NCCs per supported region** in your Databricks account.
- **Workspace Attachments**: Each regional NCC can be linked to up to **50 workspaces** in that same region.
- **Shared Pools**: Stable IP CIDRs are shared across workspaces attached to the same regional NCC—they are not dedicated to a single workspace.
- **Target Reachability**: The destination data source must still be reachable via public internet or AWS backbone routing, gated by your IP firewall.

---

## Step-by-Step: Creating an NCC and Whitelisting IPs

Here is how to create an NCC and attach it to your workspace through the Databricks Account Console.

### Step 1: Open Network Connectivity Configuration
Log in to the **Databricks Account Console** (accounts.cloud.databricks.com). In the left sidebar, navigate to **Security** and select **Network connectivity configuration**. 

Click the blue **Add network connectivity configuration** button in the upper right.

![Adding a Network Connectivity Configuration in the Databricks Account Console](/assets/images/2026-12-30-connecting-databricks-serverless-compute-to-firewalled-data-sources-with-ncc/shot_04_00-05-40.jpg)

### Step 2: Name and Assign a Region
Because an NCC is a reusable, regional resource, it is best practice to include the AWS region in the name (for example, `ncc-us-east-1`).

1. Enter a descriptive **Configuration name**.
2. Select your workspace's **Region** from the dropdown menu (e.g., `us-east-1`).
3. Click **Add**.

### Step 3: View the Stable Outbound IP Ranges
Once created, click on your new NCC and select the **Default rules** tab. 

![Default rules showing exposed stable outbound IP ranges](/assets/images/2026-12-30-connecting-databricks-serverless-compute-to-firewalled-data-sources-with-ncc/shot_05_00-06-26.jpg)

Here, Databricks displays the stable public CIDR blocks assigned to your serverless compute workloads in that region. Copy these IP ranges and paste them into your target database or API firewall allowlists.

### Step 4: Attach the NCC to Your Workspace
Having an NCC created does not automatically apply it to existing workloads. You must explicitly link it to your target workspace:

1. Navigate to **Workspaces** in the left navigation menu.
2. Click on the workspace you want to configure.
3. Click the **Update workspace** button.
4. Locate the **Network connectivity configuration** dropdown, select the NCC you just created, and click **Update**.

![Attaching the created NCC to a specific workspace in the update dialog](/assets/images/2026-12-30-connecting-databricks-serverless-compute-to-firewalled-data-sources-with-ncc/shot_06_00-06-58.jpg)

### Step 5: Wait for Propagation and Restart Clusters
Outbound IP changes can take up to **10 minutes** to propagate through Databricks routing infrastructure. 

If you have active serverless SQL warehouses or running serverless notebooks, stop or terminate them. Wait roughly 10 minutes, then restart them. When they spin back up, their outbound connections will originate from the newly assigned stable CIDR blocks.

---

## Key Takeaways

- **Bridges Serverless Networking**: NCC provides predictable outbound IP addresses for workloads that run outside your personal cloud VPC.
- **Regional and Reusable**: One NCC can support up to 50 workspaces in the same AWS region, providing a shared pool of outbound CIDRs.
- **Excludes S3 & DynamoDB**: In-region Amazon S3 and DynamoDB traffic route automatically through AWS gateway endpoints rather than NCC firewall rules.
- **Requires Cluster Restarts**: Always account for the 10-minute propagation window and restart existing serverless compute resources to pick up the new IPs.

---

*For a complete visual walkthrough, watch the full tutorial on [YouTube](https://www.youtube.com/watch?v=ssPWIDcKhJ4).*
