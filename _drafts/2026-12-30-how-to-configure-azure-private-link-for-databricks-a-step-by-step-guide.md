---
title: "How to Configure Azure Private Link for Databricks: A Step-by-Step Guide"
date: 2026-12-30
author: "Rabindra Jaiswal"
description: "Learn how to eliminate public internet exposure in Azure Databricks using Azure Private Link, covering backend compute endpoints, inbound front-end routing, and dedicated browser authentication."
categories:
  - "Azure"
  - "Databricks"
  - "Privatelink"
  - "Cloudsecurity"
  - "Networking"
tags:
  - "azure"
  - "databricks"
  - "privatelink"
  - "cloudsecurity"
  - "networking"
source_url: "https://www.youtube.com/watch?v=YZsLujgIhS8"
video_id: "YZsLujgIhS8"
channel: "Databricks"
---

# How to Configure Azure Private Link for Databricks: A Step-by-Step Guide

When you spin up an Azure Databricks workspace right out of the box, all traffic flows across public endpoints. Your data scientists access the web interface over the public internet, and your Apache Spark clusters communicate with the Databricks control plane through public IP addresses.

While traffic is encrypted in transit via TLS, routing sensitive data infrastructure across public endpoints often triggers alarms during security audits. If you need to adhere to strict corporate compliance frameworks or want to mitigate the risk of data exfiltration, Azure Private Link allows you to pull all Databricks traffic onto Azure's private network backbone.

In this guide, based on a technical walkthrough by Databricks Solutions Engineer Filipe, we will walk through configuring end-to-end Private Link for Azure Databricks. We will set up both backend (classic compute) and inbound (user-facing) private endpoints, configure browser authentication for single sign-on (SSO), and completely disable public internet ingress.

---

## Understanding Azure Databricks Private Link Architecture

Azure Databricks divides network connections into three distinct categories:

1. **Inbound (Front-End) Private Link:** Secures traffic from users and client applications (such as the Databricks CLI or BI tools) into the Databricks workspace.
2. **Classic (Back-End) Private Link:** Secures control-plane communication from classic compute clusters running inside your customer-managed virtual network (VNet).
3. **Outbound Private Link:** Secures outbound communication from serverless compute instances to external Azure data resources (like Azure Data Lake Storage or Azure SQL).

![High-level architecture showing default public vs private endpoints in Azure Databricks](/assets/images/2026-12-30-how-to-configure-azure-private-link-for-databricks-a-step-by-step-guide/shot_01_00-00-36.jpg)

### Endpoint Sub-Resources: UI/API vs. Browser Authentication

To establish full private connectivity, Databricks relies on specific target sub-resources:

* **`databricks_ui_api`:** Used for both classic backend compute routing and front-end REST API/workspace UI interactions.
* **`browser_authentication`:** Dedicated to handling browser-based single sign-on (SSO) redirects through Microsoft Entra ID. Because web logins involve identity provider round-trips, a separate endpoint ensures authentication packets remain private without exposing credentials to the open web.

---

## Prerequisites and Architecture Blueprint

Before beginning the implementation, ensure your environment meets the following baseline requirements:

* **Azure Permissions:** Sufficient privileges to manage VNets, create private endpoints, configure Network Security Groups (NSGs), and manage Azure Private DNS Zones.
* **Databricks Tier:** An Azure Databricks workspace deployed on the **Premium** pricing tier with **VNet Injection** enabled (the workspace must run within your own VNet rather than Databricks’ default managed VNet).
* **Network Topology:** A transit VNet (simulating a corporate hub, VPN gateway, or ExpressRoute circuit) equipped with a jump box or test virtual machine.

![Proposed architecture diagram highlighting transit VNet and workspace VNet endpoints](/assets/images/2026-12-30-how-to-configure-azure-private-link-for-databricks-a-step-by-step-guide/shot_02_00-04-58.jpg)

As shown in the architecture above, the deployment separates responsibilities across two networks:
* **Workspace VNet:** Houses the classic compute subnets and the backend `databricks_ui_api` endpoint.
* **Transit VNet:** Houses user ingress tools (the jump box), an inbound `databricks_ui_api` endpoint, and a dedicated, isolated serverless workspace hosting the regional `browser_authentication` endpoint.

---

## Step 1: Configuring Classic (Backend) Private Link

Backend Private Link ensures that when worker nodes in a Spark cluster send heartbeat signals, cluster state, or job metadata to the Databricks control plane, they route through an internal private IP address rather than a public Databricks management endpoint.

### 1. Create the Backend Private Endpoint

1. In the Azure Portal, navigate to your VNet-injected Azure Databricks workspace.
2. Under **Settings** on the left menu, select **Networking**, then click **Private endpoint connections**.
3. Click **+ Add Private Endpoint**.
4. In the **Basics** tab, select your workspace resource group and assign a name (for example, `pe-backend-databricks`).
5. Under **Resource**, set the **Target sub-resource** to `databricks_ui_api`.

![Azure portal interface for creating a private endpoint with databricks_ui_api sub-resource](/assets/images/2026-12-30-how-to-configure-azure-private-link-for-databricks-a-step-by-step-guide/shot_03_00-06-21.jpg)

6. Under **Virtual Network**, select your **Workspace VNet** and choose a dedicated private endpoint subnet (separate from the public and private subnets delegated to Databricks compute).
7. Under **DNS**, ensure **Integrate with private DNS zone** is set to **Yes**, pointing to your workspace resource group.
8. Click **Review + create**, then create the endpoint.

### 2. Verify Backend Private Resolution

To confirm that classic compute uses the private link:

1. Launch your Databricks workspace and navigate to **Compute**.
2. Create and start a lightweight single-node cluster.
3. Open a notebook attached to the cluster and run an `nslookup` command against your workspace hostname using the `%sh` magic command:

```bash
%sh
nslookup <your-workspace-name>.azuredatabricks.net
```

![Databricks notebook running nslookup confirming private IP resolution](/assets/images/2026-12-30-how-to-configure-azure-private-link-for-databricks-a-step-by-step-guide/shot_04_00-09-06.jpg)

The response should return an internal private IP (e.g., `10.x.x.x`) matching the private endpoint created in your workspace subnet, verifying that the backend link is active.

---

## Step 2: Configuring Inbound Private Link and Browser Auth

To allow users within your private corporate network (or transit hub) to open notebooks and invoke REST APIs without public routing, you must configure inbound endpoints.

### 1. Deploy the Front-End Workspace Endpoint

1. Return to your VNet-injected Databricks workspace under **Networking** > **Private endpoint connections**.
2. Click **+ Add Private Endpoint**.
3. Select your **Transit Resource Group** and name the endpoint (e.g., `pe-frontend-databricks`).
4. Select the target sub-resource `databricks_ui_api`.
5. Under **Virtual Network**, select your **Transit VNet** and its private endpoint subnet.
6. Enable **Private DNS Zone integration**, pointing it to the transit resource group, and deploy the resource.

### 2. Deploy a Dedicated Workspace for Browser Authentication

A best practice for browser authentication is hosting the `browser_authentication` endpoint inside an isolated, serverless workspace. This prevents production workspace teardowns or migrations from disrupting regional SSO routing.

1. In your transit resource group, click **Create** > **Azure Databricks**.
2. Provide a name (e.g., `db-auth-workspace`) in the same region as your main workspace.
3. Select the **Serverless** workspace tier.
4. Under **Networking**, explicitly set **Allow Public Network Access** to **Disabled**. You do not need to configure private endpoints directly on this workspace's UI; it serves solely as an administrative anchor for identity traffic.
5. Create the workspace.

### 3. Attach the Browser Authentication Endpoint

1. Open your newly created serverless auth workspace and go to **Networking** > **Private endpoint connections**.
2. Click **+ Add Private Endpoint**.
3. Name the resource (e.g., `pe-browser-auth`).
4. Under **Resource**, select the target sub-resource `browser_authentication`.
5. Under **Virtual Network**, choose your **Transit VNet**.
6. Under **DNS**, attach it to the same Azure Private DNS zone used by your front-end endpoint in the transit resource group, then complete deployment.

### 4. Review DNS Records

Navigate to the Azure Private DNS Zone in your transit resource group (`privatelink.azuredatabricks.net`). Under **Record sets**, you will see:
* An **A record** mapping your workspace URL to the front-end private IP.
* Two regional **A records** generated automatically for the browser authentication endpoint to manage Entra ID login callbacks.

---

## Step 3: Locking Down Public Ingress and Validating Isolation

With both endpoints online, the workspace still accepts public connections by default. We can now compare access across networks and shut down public access entirely.

### Comparing Pre-Lockdown Access

Running `nslookup` on a public local workstation versus a jump box VM inside the transit VNet illustrates the dual-routing behavior:

![Side-by-side terminal comparison between public laptop resolution and transit jump box resolution](/assets/images/2026-12-30-how-to-configure-azure-private-link-for-databricks-a-step-by-step-guide/shot_05_00-15-32.jpg)

* The local machine resolves the workspace URL to a **public IP address**.
* The jump box VM resolves the exact same URL to a **private IP address** via the Private DNS Zone.

Both clients can initially run Databricks CLI commands successfully because public ingress is still permitted.

### Disabling Public Network Access

To fully isolate the workspace:

> **Important Gotcha:** Before disabling public access on a workspace with classic compute, you **must terminate all active clusters**. Attempting to modify network isolation rules while compute clusters are running will trigger an Azure validation failure.

1. Shut down any running clusters in the Databricks workspace.
2. In the Azure Portal, open your VNet-injected Databricks workspace.
3. Navigate to **Settings** > **Networking**.
4. Set **Allow Public Network Access** to **Disabled**.
5. Set **Azure Databricks NSG rules** to **No Azure Databricks Rules**.
6. Click **Save**.

### Post-Lockdown Verification

Once Azure applies the changes:
* **From a public machine:** Attempting to browse to the workspace or execute a Databricks CLI command yields a `403 Unauthorized` or access-denied error indicating that network access is blocked.
* **From the transit jump box:** Opening the workspace URL redirects cleanly through Entra ID SSO via the private browser authentication endpoint, and Databricks CLI queries return workspace data over the private link without error.

---

## Production Considerations

When designing enterprise-scale Databricks networking, keep these four architectural requirements in mind:

### 1. Browser Authentication Endpoints are Regional
You do not need an authentication endpoint for every workspace. You only need **one browser authentication private endpoint per Azure region** for your tenant. All workspaces within that region share that browser authentication path for SSO.

### 2. Hub-and-Spoke Topologies
In larger enterprise architectures, you do not need to create isolated private endpoints inside every workspace VNet. By peering your Databricks workspace spoke VNets to a centralized hub/transit VNet, both classic compute and users can route through shared private endpoints and a centralized Private DNS Zone.

![Hub-and-spoke centralized private endpoint and DNS topology diagram](/assets/images/2026-12-30-how-to-configure-azure-private-link-for-databricks-a-step-by-step-guide/shot_06_00-19-32.jpg)

### 3. Custom DNS Forwarding
If your organization relies on on-premises or custom DNS servers instead of native Azure DNS, you must configure conditional forwarders. Queries for `*.privatelink.azuredatabricks.net` and Databricks regional domains must forward directly to the Azure recursive resolver (`168.63.129.16`) to ensure hostnames resolve to their private IP endpoints.

### 4. Storage Accounts and Managed Event Hubs
Classic compute nodes still need connectivity to root workspace storage (ADLS Gen2 or Blob storage) and a Databricks-managed Event Hub used for internal logging and messaging. These services cannot be placed behind your workspace private endpoint. Instead, secure this egress using **Azure Service Endpoints** (with optional Service Endpoint Policies) or an Azure Firewall to inspect and filter outbound traffic.

---

## Key Takeaways

* **Dual-Endpoint Model:** Securing Azure Databricks end-to-end requires isolating both compute-to-control-plane traffic (classic backend) and user-to-workspace traffic (inbound front-end).
* **Two Sub-Resource Types:** Use `databricks_ui_api` for cluster and REST API traffic, and `browser_authentication` for browser-based SSO redirects.
* **Isolate Auth Endpoints:** Host the regional browser authentication endpoint in a dedicated, headless serverless workspace with public access turned off to avoid creating operational dependencies across production workspaces.
* **Terminate Clusters Before Lockdown:** When updating network settings to disable public access on an existing workspace, terminate all classic compute clusters first or the deployment update will fail.
* **Centralize via Hub-and-Spoke:** Consolidate your private endpoints and Private DNS Zones inside a transit hub VNet and peer workspace spoke VNets to reduce networking overhead.

---

*For a full visual demonstration and further deep dives into outbound serverless configurations, watch the complete tutorial on the [Databricks YouTube Channel](https://www.youtube.com/watch?v=YZsLujgIhS8).*
