# n8n Agentic Workflow Engine

> Enterprise-grade n8n AI Agent Orchestration Engine: Autonomous Multi-Agent Workflows, Waterfall Enrichment, Self-Healing Dead-Letter Queues, and Production Docker Stack.

[![Workflows](https://img.shields.io/badge/n8n%20Workflows-5%20Production%20Templates-FF6D5A.svg)](workflows/)
[![Queue Mode](https://img.shields.io/badge/Architecture-Redis%20%2B%20Postgres%20Queue%20Mode-blue.svg)](docker-compose.yml)
[![Tests](https://img.shields.io/badge/Tests-Passing%20(6%2F6)-brightgreen.svg)](tests/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

## Overview

Most n8n implementations are fragile: they run in single-process SQLite mode, lock up when handling high-concurrency webhooks, fail silently when upstream APIs return rate limits, and rely on basic linear node logic.

**n8n Agentic Workflow Engine** is a battle-tested, production-ready blueprint for orchestrating autonomous AI agents and enterprise GTM pipelines with:
1. **Queue Mode Scalability**: Decoupled Main, Worker, and Webhook instances powered by PostgreSQL 16 and Redis 7.
2. **Autonomous ReAct Agents**: Dynamic tool selection, live search, and firmographic intelligence synthesis using LangChain ReAct nodes.
3. **Multi-Provider Waterfall Logic**: Cascading enrichment (Apollo &rarr; Hunter &rarr; Fallback) with automatic credit-budget optimization.
4. **Dead-Letter Recovery & Auto-Replay**: Global failure capture, error classification (transient vs terminal), and exponential backoff retry scheduling.
5. **Rigorous Validation & Evals**: Automated structural DAG linter and offline simulation test gates.

---

## System Architecture

```mermaid
flowchart TD
    subgraph Ingress ["Ingress & Reverse Proxy"]
        Client[External Webhook / Cron / App] -->|HTTPS 443| Caddy[Caddy Reverse Proxy]
        Caddy -->|/webhook/*| WebhookWorker[n8n Dedicated Webhook Worker]
        Caddy -->|/* UI & API| MainInstance[n8n Editor & Coordinator]
    end

    subgraph StateQueue ["Persistence & Queue Layer"]
        WebhookWorker -->|Enqueue Execution| Redis[(Redis 7 Bull Queue)]
        MainInstance -->|State & Schemas| Postgres[(PostgreSQL 16 DB)]
        Worker[n8n Scalable Task Workers] -->|Dequeue Task| Redis
        Worker -->|Persist Output & Logs| Postgres
    end

    subgraph Workflows ["Core Agentic DAGs"]
        Worker -.-> WF1["01 - Autonomous GTM Research Agent"]
        Worker -.-> WF2["02 - Waterfall Enrichment Pipeline"]
        Worker -.-> WF3["03 - Inbound Intent Scoring & SLA Router"]
        Worker -.-> WF4["04 - Multi-Channel Outreach Dispatcher"]
        Worker -.-> WF5["05 - Dead Letter Recovery & Replay"]
    end
```

---

## Production Workflows

| # | Workflow | Primary Trigger | Core Nodes / Technologies | Execution Proof |
|---|---|---|---|---|
| **01** | **Autonomous GTM Research Agent** | Webhook (`POST /research-target`) | LangChain ReAct Agent, OpenAI GPT-4o, Web Search Tool, Firmographic API, Markdown Formatter | [`output/execution-proof-01-research-agent.json`](output/execution-proof-01-research-agent.json) |
| **02** | **Waterfall Enrichment Pipeline** | Webhook (`POST /enrich-lead`) | Apollo API &rarr; Hunter.io Fallback, Deliverability Evaluator, Unified Audit Trail | [`output/execution-proof-02-waterfall-enrichment.json`](output/execution-proof-02-waterfall-enrichment.json) |
| **03** | **Inbound Intent Scoring & SLA Router** | Webhook (`POST /inbound-lead`) | 100-Point Composite Scorer (Firmographics + Intent + Tech Stack), VIP SLA (&lt;5m) Router | [`output/execution-proof-03-intent-router.json`](output/execution-proof-03-intent-router.json) |
| **04** | **Multi-Channel Outreach Dispatcher** | Cron Schedule (Every 15m) | Token Bucket Rate Limiter, Dynamic Channel Switch (Smartlead vs HeyReach), Postgres Outbox | [`workflows/04-multichannel-outreach-dispatcher.json`](workflows/04-multichannel-outreach-dispatcher.json) |
| **05** | **Dead Letter Recovery & Replay** | Global `errorTrigger` | Failure Classifier (Transient vs Terminal), Exponential Backoff Delay Queue, Slack P1 Alert | [`output/execution-proof-05-dead-letter-retry.json`](output/execution-proof-05-dead-letter-retry.json) |

---

## Quickstart: Self-Hosting with Docker Compose

### Prerequisites
- Docker Engine &ge; 24.0.0
- Docker Compose v2 &ge; 2.20.0
- Valid domain with DNS pointing to your host

### 1. Clone & Configure Environment
```bash
git clone https://github.com/Aditya-chouhan/n8n-agentic-workflow-engine.git
cd n8n-agentic-workflow-engine

cp .env.example .env
# Edit .env with your domain and secure passwords
```

### 2. Generate 32-Byte Encryption Key
```bash
openssl rand -hex 32
# Paste the generated key into N8N_ENCRYPTION_KEY inside .env
```

### 3. Launch the Stack
```bash
docker compose up -d
```

Check cluster health:
```bash
docker compose ps
```

The stack automatically boots:
- **`n8n-main`**: Editor UI at `https://n8n.yourdomain.com`
- **`n8n-webhook`**: Dedicated high-throughput webhook processor
- **`n8n-worker`**: Execution queue consumer
- **`postgres`**: Production relational store with automated healthchecks
- **`redis`**: Bull queue broker with password authentication
- **`caddy`**: Zero-configuration SSL certificates via Let's Encrypt

---

## Importing Workflows

All workflow definitions in [`workflows/`](workflows/) are valid, unredacted n8n workflow schemas:

1. Open your n8n web interface.
2. Click **Workflows** &rarr; **Add Workflow** &rarr; **... (Top right)** &rarr; **Import from File**.
3. Select any JSON file from `workflows/`.
4. Configure your API credentials (OpenAI, Apollo, Hunter, Slack) in the Credentials vault.
5. Toggle **Active** to begin live event processing.

---

## Local Verification & Simulation Suite

The repository includes standalone validation tools that do not depend on a running n8n instance:

```bash
# 1. Validate DAG integrity and node connectivity across all workflows
python3 scripts/validate_workflows.py

# 2. Run offline simulation against test payloads
python3 scripts/mock_runner.py

# 3. Run the automated unittest suite
python3 -m unittest discover -s tests -v
```

All 6 unit tests verify JSON syntax, node ID uniqueness, connection referential integrity, and payload schemas.

---

## License

MIT &copy; 2026 Aditya Chouhan. Built for production-grade agentic automation.
