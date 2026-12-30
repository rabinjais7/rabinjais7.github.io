---
title: "How to Add Unstructured Data to Databricks Genie Agents (and Quiet Your Slack DMs)"
date: 2026-12-30
author: "Rabindra Jaiswal"
description: "Learn how to upload customer notes into Unity Catalog Volumes and build a no-code Databricks Genie Agent that answers field questions with precise citations."
categories:
  - "Databricks"
  - "Genie Agents"
  - "Unity Catalog"
  - "Generative AI"
  - "Knowledge Management"
tags:
  - "databricks"
  - "genie agents"
  - "unity catalog"
  - "generative ai"
  - "knowledge management"
source_url: "https://www.youtube.com/watch?v=h_ImZC5ZH1U"
video_id: "h_ImZC5ZH1U"
channel: "Databricks"
---

# How to Add Unstructured Data to Databricks Genie Agents (and Quiet Your Slack DMs)

If you manage a technical product, your direct messages probably look like a nonstop queue of urgent questions. 

Sales reps need to know if a specific edge case is documented. Account executives want to find out whether another customer discovered a workaround. Solutions architects need confirmation on whether a beta program exists. 

Because you want deals to close, you do your best to answer. But when you are the bottleneck, two things happen: account teams stall while waiting for replies, and you spend your day acting as an internal search engine instead of building product.

Kevin, a product manager at Databricks, ran into this exact problem. He charted his incoming Slack requests and watched them eat up hours of his week. By setting up a Databricks Genie Agent powered by unstructured customer notes, he dropped his daily message volume down to almost four pings a day.

![Genie chart showing the reduction in daily Slack messages](/assets/images/2026-12-30-how-to-add-unstructured-data-to-databricks-genie-agents-and-quiet-your-slack-dms/shot_01_00-00-33.jpg)

Here is a step-by-step walkthrough of how Kevin built this agent in under ten minutes without writing any code.

---

## Step 1: Store Unstructured Notes in a Unity Catalog Volume

Most teams have useful field knowledge scattered across Google Docs, call transcripts, and meeting summaries. The problem is not a lack of information; it is that nobody outside the core product team knows where to look.

To make these documents searchable, you first need to bring them into Databricks. Databricks handles unstructured files through **Unity Catalog Volumes**. Think of a Volume as a governed cloud folder inside your catalog and schema that can hold raw files—like PDFs, exported docs, or CSVs—right alongside your standard database tables.

To set one up:

1. Open your Databricks workspace and navigate to your catalog and schema.
2. Select **Create Volume**.
3. Name the volume (for example, `Kevin Demo`) and confirm the location.

![Creating a new volume in Unity Catalog](/assets/images/2026-12-30-how-to-add-unstructured-data-to-databricks-genie-agents-and-quiet-your-slack-dms/shot_02_00-01-32.jpg)

Next, download your raw notes (like customer call transcripts or product feedback docs) and upload them directly into the newly created volume.

![Uploading customer feedback files into the volume](/assets/images/2026-12-30-how-to-add-unstructured-data-to-databricks-genie-agents-and-quiet-your-slack-dms/shot_03_00-02-22.jpg)

Once uploaded, copy the volume path. You will point your agent to this location in the next step.

---

## Step 2: Configure the Genie Agent in Plain English

Traditionally, building an AI assistant over internal documents required spinning up a vector database, writing chunking logic, and configuring embeddings. With Genie Agents, you configure the assistant using conversational instructions.

Navigate to the **Genie Agents** tab and create a new agent. Instead of writing code, describe what you want the agent to do:

* **Define its job:** "I want this agent to accurately answer questions on my notes."
* **Enforce source citations:** "Please cite every claim back to the notes it came from."
* **Set guardrails:** "Please only use data from this source," followed by the path to your Unity Catalog Volume.

![Prompting the Genie Agent builder with instructions and source paths](/assets/images/2026-12-30-how-to-add-unstructured-data-to-databricks-genie-agents-and-quiet-your-slack-dms/shot_04_00-03-08.jpg)

Once you submit your prompt, Genie builds the agent configuration on the right side of the screen. Under the hood, Databricks runs an automated AI indexing function (`AI Index`). This parses the documents in your volume and prepares them for semantic search in the background.

Genie will also automatically generate title ideas, add operational descriptions, and translate your constraints into strict system instructions.

---

## Step 3: Test Grounded Responses

Once indexing finishes, you can test the agent against real questions from your team.

In Kevin's walkthrough, an account executive asked via Slack whether there was an active workaround or early access program for a customer frustrated with automated bot escalations. 

Kevin pasted the AE's exact question into the Genie Agent interface. 

![Genie Agent generating a cited answer to a complex field inquiry](/assets/images/2026-12-30-how-to-add-unstructured-data-to-databricks-genie-agents-and-quiet-your-slack-dms/shot_05_00-05-05.jpg)

Instead of offering a generic response or hallucinating an answer, Genie queried the attached notes and returned:
1. Confirmation that this issue was a known pain point reported by multiple customers.
2. Direct references to specific customer accounts that hit the same problem.
3. Details on an existing beta program and the exact documented workaround available today.

Every claim linked directly back to the source notes in the volume.

---

## Step 4: Share the Agent for True Self-Service

When an agent produces a great answer, the instinct is often to copy the text or link to the chat and send it back to the person who asked. 

While that solves the immediate question, it rarely solves the interruption problem. The AE will almost always have a follow-up: *"Does this workaround apply to enterprise tier accounts?"* or *"When does that beta end?"*

To stop acting as the middleman, share the **entire agent** rather than a single chat answer.

![Sharing modal granting access to workspace users](/assets/images/2026-12-30-how-to-add-unstructured-data-to-databricks-genie-agents-and-quiet-your-slack-dms/shot_06_00-06-06.jpg)

1. Click **Share** in the upper right corner of your agent screen.
2. Select your target group (such as all workspace users or a specific sales engineering group).
3. Copy the link and share it directly with your team.

When team members open the link, they land right in the agent's chat interface. They can run their own questions, explore follow-ups, and review citations on their own time.

---

## Key Takeaways

* **Unstructured data is natively supported:** Unity Catalog Volumes allow you to store raw Google Docs, PDFs, and notes alongside tabular data without separate infrastructure.
* **No-code configuration:** You can define agent behavior, tone, guardrails, and citation rules purely through natural language prompts.
* **Automated background indexing:** Databricks' built-in AI functions handle file parsing and semantic indexing automatically.
* **Share agents, not just answers:** Providing field teams with direct access to the agent lets them handle their own follow-ups and keeps product channels focused on roadmap work.

---

*Source: [Add unstructured data to your Genie Agent](https://www.youtube.com/watch?v=h_ImZC5ZH1U), presented by Kevin on the Databricks YouTube channel.*
