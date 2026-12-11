# System Architecture & Technical Specifications

This document outlines the architectural topology, data contracts, and reliability engineering principles governing the **n8n Agentic Workflow Engine**.

---

## 1. Concurrency & Queue Mode Topology

In standard deployment modes, n8n executes workflows in the same Node.js process that serves the web UI and handles HTTP webhooks. Under high traffic, long-running LLM completions or intensive loops block the Node event loop, leading to dropped webhooks (`502 Bad Gateway`) and UI freezes.

This architecture decouples the execution lifecycle across 3 dedicated service tiers:

```
                  ┌───────────────────────────────┐
                  │    Caddy TLS Reverse Proxy    │
                  └───────────────┬───────────────┘
                                  │
                 ┌────────────────┴────────────────┐
                 │                                 │
     (Path: /webhook/*)                   (Path: /* Other)
                 │                                 │
                 ▼                                 ▼
   ┌───────────────────────────┐     ┌───────────────────────────┐
   │        n8n-webhook        │     │         n8n-main          │
   │ (Headless Webhook Worker) │     │    (UI, Auth & Config)    │
   └─────────────┬─────────────┘     └─────────────┬─────────────┘
                 │                                 │
                 │ Enqueue Task                    │ Read/Write Config
                 ▼                                 ▼
   ┌───────────────────────────┐     ┌───────────────────────────┐
   │       Redis 7 Queue       │     │     PostgreSQL 16 DB      │
   │    (Bull Task Broker)     │     │ (Workflows, Executions)   │
   └─────────────┬─────────────┘     └─────────────┬─────────────┘
                 │                                 ▲
                 │ Dequeue Task                    │ Write Results
                 ▼                                 │
   ┌───────────────────────────────────────────────┴─────────────┐
   │                         n8n-worker                          │
   │            (Autoscaling Task Execution Engine)              │
   └─────────────────────────────────────────────────────────────┘
```

### Topology Benefits
- **Zero Event Loop Starvation**: Webhook ingestion returns an immediate HTTP response or pushes to Redis in &lt;10ms.
- **Horizontal Worker Scalability**: The `n8n-worker` container can be scaled to `N` replicas (`docker compose up --scale n8n-worker=4`) without reconfiguring networking or databases.
- **Fail-Safe Persistence**: Execution logs, secrets, and node state are durably committed to PostgreSQL 16 with ACID transactions.

---

## 2. Production Workflow Specifications

### 2.1. Autonomous GTM Research Agent (`01`)
- **Node Architecture**: Uses `@n8n/n8n-nodes-langchain.agent` implementing the ReAct (Reasoning + Acting) decision cycle.
- **Tools**:
  - `toolHttpRequest`: Real-time firmographic search and Google/Bing SERP retrieval.
  - LLM Backbone: GPT-4o / Claude 3.5 Sonnet pinned at `temperature=0.2` for deterministic analytical outputs.
- **Output Contract**: Markdown briefing with structured JSON meta containing verified decision-makers, tech stack vectors, and specific conversation hooks.

### 2.2. Waterfall Enrichment Pipeline (`02`)
- **Problem Solved**: Single-provider enrichment leads to low match rates (&lt;45%) or excessive credit waste.
- **Mechanism**:
  1. Primary Query: Apollo API (`people/match`).
  2. Fallback Condition: Checks if corporate email exists. If null, cascades to Hunter.io.
  3. Secondary Cascade: Drops to Hunter Finder (`v2/email-finder`).
  4. Cost Attribution: Records credit consumption per tier in `waterfall_trail`.

### 2.3. Inbound Intent Scoring & SLA Router (`03`)
- **Scoring Formula**:
  $$\text{Composite Score} = \text{Firmographic} (0\text{--}40) + \text{Behavioral} (0\text{--}40) + \text{Tech Fit} (0\text{--}20)$$
- **SLA Tiering**:
  - `Tier 1 (75 - 100)`: VIP SLA (&lt;5 min response). Instant Slack alerting, calendar reservation link injected, P1 deal creation.
  - `Tier 2 (50 - 74)`: Mid-Market queue. Round-robin SDR pool assignment and automated multi-touch email enrollment.
  - `Tier 3 (< 50)`: Low velocity / student / freemium. Tagged for automated asynchronous nurture.

### 2.4. Multi-Channel Outreach Dispatcher (`04`)
- **Rate-Limiting Strategy**: Implements a sliding-window token bucket algorithm to prevent triggering email provider spam blocks or LinkedIn account restrictions.
- **Dispatches**:
  - Email: Formats structured JSON for Smartlead / Instantly campaigns.
  - Social: Routes connection requests and InMails to HeyReach / Unipile.

### 2.5. Dead-Letter Recovery & Replay (`05`)
- **Error Classification**:
  - **Transient Errors**: `ETIMEDOUT`, `ECONNRESET`, HTTP 429, HTTP 503. Handled by scheduling an exponential backoff replay in Redis without human paging.
  - **Terminal Errors**: HTTP 401 Unauthorized, Schema Validation Mismatch, SQL Constraint Violations. Paged immediately to `#gtm-infrastructure-alerts` with incident trace payload.

---

## 3. Security & Operational Runbook

### Secrets Management
- All API keys, database credentials, and webhook secrets are resolved via environment variables (`.env`) or n8n's encrypted credentials vault.
- `N8N_ENCRYPTION_KEY` uses AES-256 to encrypt stored credentials in PostgreSQL.

### Execution Log Pruning
To prevent unbounded PostgreSQL table bloat:
```ini
EXECUTIONS_DATA_PRUNE=true
EXECUTIONS_DATA_MAX_AGE=336       # 14 days retention
EXECUTIONS_DATA_PRUNE_MAX_COUNT=50000
```
