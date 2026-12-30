---
title: "Building and Deploying Production AI Agents with Agent Bricks: CLI, Memory, and Sandboxes"
date: 2026-12-30
author: "Rabindra Jaiswal"
description: "Writing agent logic is only half the battle. Databricks PM Sari shows how Agent Bricks handles the hard operational layers—safe code sandboxing, persistent Lakebase memory, model routing, and local CLI workflows."
categories:
  - "Databricks"
  - "AI Agents"
  - "Agent Bricks"
  - "Langgraph"
  - "Devops"
  - "Llm Ops"
tags:
  - "databricks"
  - "ai agents"
  - "agent bricks"
  - "langgraph"
  - "devops"
  - "llm ops"
source_url: "https://www.youtube.com/watch?v=mdh206KrUkA"
video_id: "mdh206KrUkA"
channel: "Databricks"
---

# Building and Deploying Production AI Agents with Agent Bricks: CLI, Memory, and Sandboxes

Anyone who has tried moving an LLM agent from a simple prototype into production quickly runs into the same unglamorous hurdles: Where does the agent safely run the code it writes? How does it remember what happened three sessions ago without blowing up your token budget? How do you swap frontier models when a new release drops?

In a brief walkthrough, Databricks Product Manager Sari demonstrated how **Agent Bricks** addresses these operational pain points. By combining an intuitive command-line interface, managed model routing, persistent memory on Lakebase, and isolated execution sandboxes, developers can focus on writing agent logic rather than piecing together infrastructure.

---

## From Terminal to Local Workbench in Under a Minute

Starting a new agent project often requires wiring up boilerplate for orchestration frameworks, setting up API keys, and building some makeshift UI to inspect responses.

With the AgentOps CLI, that entire bootstrap process takes two commands:

```bash
agentops init
```

Running `agentops init` prompts you to name your agent and pick an orchestration framework. While it supports multiple frameworks, the demo scaffolds a project using **LangGraph**.

![Terminal showing agentops init scaffolding project files](/assets/images/2026-12-30-building-and-deploying-production-ai-agents-with-agent-bricks-cli-memory-and-sandboxes/shot_01_00-00-38.jpg)

The CLI immediately generates all directory structures, boilerplate logic, and configuration files. From there, navigating into the folder and running `agentops dev` spins up a local interactive developer workbench.

```bash
cd my_first_agent
agentops dev
```

![Agent development workbench UI with model and gateway controls](/assets/images/2026-12-30-building-and-deploying-production-ai-agents-with-agent-bricks-cli-memory-and-sandboxes/shot_02_00-01-10.jpg)

Rather than forcing you to test your agent via raw curl commands or terminal prompts, the workbench provides an out-of-the-box browser interface to chat with the agent, test prompts, and observe real-time behavior.

---

## Turnkey Models, Lakebase Memory, and Tracing

One of the biggest friction points in building multi-agent systems is managing external integrations. The Agent Bricks workbench comes pre-configured with several essential architectural layers:

### 1. Centralized Model Routing via Unity Gateway
Instead of hardcoding API keys and endpoints for individual LLMs, the agent connects directly to Unity Gateway. This allows you to hot-swap between Databricks foundation models, OpenAI models, and other frontier architectures from a single dropdown without altering your underlying code.

### 2. Stateful Memory on Lakebase
Most agents suffer from amnesia between user sessions. Storing conversational history and learned preferences manually usually requires spinning up external vector databases or cache layers. Agent Bricks hooks directly into **Lakebase** to provide low-latency session and long-term memory. Databricks internal evaluations indicate this persistent context yields up to a 3x task pass rate while cutting token usage by 31%.

![Workbench configuration panel highlighting memory, tools, and tracing](/assets/images/2026-12-30-building-and-deploying-production-ai-agents-with-agent-bricks-cli-memory-and-sandboxes/shot_03_00-01-48.jpg)

### 3. Integrated Tooling and Observability
The setup includes immediate hooks to tools like web search and Genie (Databricks' conversational data analytics tool). Crucially, every step, tool invocation, and prompt evaluation is automatically traced and logged directly back to the Databricks Lakehouse for debugging and auditability.

---

## Real-World Demo: An Agent That Improves Its Own Product

To show what this looks like in practice, Sari shared an internal product manager agent built on top of Agent Bricks. 

The agent acts as an autonomous feedback listener: it monitors user feedback, support channels, and product telemetry, identifies recurring friction points, and surfaces concrete recommendations.

![Product feedback triage dashboard showing customer verbatim issues](/assets/images/2026-12-30-building-and-deploying-production-ai-agents-with-agent-bricks-cli-memory-and-sandboxes/shot_04_00-02-45.jpg)

In one instance, the agent flagged that several users were struggling with naming restrictions when configuring memory stores. Along with quoting the raw customer verbatim, the agent didn't just summarize the complaint—it opened the documentation source file and proposed a targeted Markdown fix clarifying the naming rules.

![Documentation diff view with suggested agent updates and approval actions](/assets/images/2026-12-30-building-and-deploying-production-ai-agents-with-agent-bricks-cli-memory-and-sandboxes/shot_05_00-03-10.jpg)

This workflow keeps a human in the loop. The product manager can review the side-by-side diff, leave inline comments, request modifications, or hit **Approve** to push the update forward.

---

## Autonomous Code Fixes Inside Sandboxes

Fixing documentation is helpful, but the agent's capabilities go a step further when paired with **isolated execution sandboxes**.

Looking through usage telemetry, the agent detected an unexpected drop-off in user engagement tied to a specific CLI workflow. It diagnosed the usability flaw, checked out the CLI codebase, and authored a code change to simplify the command interaction.

![CLI usability issue report featuring before-and-after video proof](/assets/images/2026-12-30-building-and-deploying-production-ai-agents-with-agent-bricks-cli-memory-and-sandboxes/shot_06_00-03-42.jpg)

Because running agent-written code locally or on a production host poses obvious security and stability risks, the agent executes and tests its changes inside an isolated sandbox. 

To make human review effortless, the agent ran the old CLI command, ran the newly updated command, and recorded a side-by-side verification video demonstrating the improvement before requesting PM approval.

---

## Key Takeaways

- **Scaffold in seconds**: Commands like `agentops init` and `agentops dev` eliminate boilerplate setup, giving you a working LangGraph agent and visual test workbench immediately.
- **Unified model access**: Unity Gateway lets you swap between open and proprietary frontier models without rewriting integration code.
- **Persistent state built-in**: Lakebase-backed memory gives agents session-to-session recall, improving task success rates while significantly lowering token overhead.
- **Safe code execution**: Sandboxed runtimes allow agents to modify codebases, run test suites, and generate visual proof of their work without risking surrounding infrastructure.
- **Lakehouse-native observability**: Every prompt, tool call, and decision branch is automatically traced back to your lakehouse for transparent auditing.

---

*To see the full walkthrough and live CLI demonstration, check out the original video: [Agent Bricks Sandbox, Memory and CLI on YouTube](https://www.youtube.com/watch?v=mdh206KrUkA).*
