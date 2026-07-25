# Flare Hackathon — Consolidated Agent README

This document summarizes all AI agents currently implemented in this repository, their features, architecture, inputs/outputs, and demo-ready highlights for hackathon presentation use.

---

## 1) Agent Portfolio at a Glance

| Agent Package | Primary Role | Key Output |
|---|---|---|
| `financial_advisor` | Multi-step financial analysis coordinator | Structured strategy, execution, and risk outputs |
| `sre_agent` | Cloud Run log incident analysis coordinator | HTML incident report link in GCS |
| `gcpExpert` | GCP architecture and troubleshooting copilot | Production-grade guidance + Terraform/gcloud recommendations |
| `brd_generator` | Input document → Business Requirements Document generator | DOCX BRD uploaded to GCS with shareable link |

---

## 2) `financial_advisor` Agent

### Purpose
Guides users through a complete financial analysis workflow with specialized sub-agents.

### Core Features
- Orchestrates 4 specialized sub-agents:
  - `data_analyst_agent`
  - `trading_analyst_agent`
  - `execution_analyst_agent`
  - `risk_analyst_agent`
- End-to-end flow:
  1. Market data analysis (ticker-based)
  2. Trading strategy generation
  3. Execution planning
  4. Risk evaluation
- Built-in investment disclaimer workflow.
- Optional A2UI support for structured UI rendering.

### Sub-Agent Capabilities
- **Data Analyst**
  - Uses Google Search tool.
  - Builds a recent, source-backed market analysis report.
  - Output key: `market_data_analysis_output`
- **Trading Analyst**
  - Generates multiple strategy options aligned with risk profile + horizon.
  - Output key: `proposed_trading_strategies_output`
- **Execution Analyst**
  - Produces detailed entry/exit, order-type, and position-management guidance.
  - Output key: `execution_plan_output`
- **Risk Analyst**
  - Produces comprehensive risk and mitigation analysis.
  - Output key: `final_risk_assessment_output`

### Coordinator Details
- Root agent name: `financial_coordinator`
- Default model: `gemini-3-flash-preview` (env-overridable)
- Output key: `financial_coordinator_output`

---

## 3) `sre_agent` Agent

### Purpose
Automates Cloud Run log analysis and produces a structured incident report in HTML.

### Core Features
- Coordinates incident analysis workflow via `log_analyzer_agent`.
- Pulls logs from GCS and generates RCA-style HTML report.
- Uploads report back to GCS and returns report URL.

### Technical Workflow
1. Read logs from `gs://$LOG_BUCKET/logs/log.txt`
2. Generate incident report using Gemini (HTML-only output format)
3. Upload report to `gs://$LOG_BUCKET/reports/log_analysis_report.html`
4. Return link for viewing/sharing

### Components
- **Coordinator:** `sre_coordinator`
- **Sub-agent:** `log_analyzer_agent`
- **Tool chain:**
  - `summarize_logs()`
  - `analyze_log_with_gemini()`
  - `upload_html_report()`

### Environment Expectations
- `PROJECT_ID`
- `LOG_BUCKET`
- `GEMINI_MODEL` (or fallback model settings)

---

## 4) `gcpExpert` Agent

### Purpose
Acts as a Principal GCP Architect assistant for enterprise-grade cloud design and remediation.

### Core Features
- Focus areas:
  - Serverless architecture
  - Enterprise networking
  - IAM/security governance
  - Data architecture (BigQuery/Cloud SQL/Spanner/GCS)
  - Terraform + CI/CD implementation
- Enforces actionable outputs:
  - Root cause analysis
  - target-state architecture
  - step-by-step remediation
- Uses Google Search tool for documentation-grounded guidance.

### Agent Details
- Root agent name: `gcp_expert_agent`
- Default model: `gemini-3-flash-preview` (env-overridable)
- Tool: `google_search`
- Instruction source: `GCP_EXPERT_PROMPT` environment variable

---

## 5) `brd_generator` Agent

### Purpose
Converts input documents into structured Business Requirements Documents and persists them as styled DOCX files in GCS.

### Core Features
- Extracts and structures:
  - objectives, scope, stakeholders
  - functional/non-functional requirements
  - risks, dependencies, success metrics, open questions
- Enforces required BRD section set.
- Auto-uploads final BRD to GCS under `brd/`.
- Returns **only the BRD link** in chat response.

### Output and Storage
- File type: `.docx`
- Storage path pattern: `gs://<bucket>/brd/brd_<timestamp>.docx` (or custom name)
- Returns:
  - `gcs_uri`
  - `console_url` / `link`

### DOCX Styling Features
- Converts markdown-like formatting into Word formatting:
  - `**bold**`, `*italic*`, `` `code` ``
- Preserves heading levels (`#`, `##`, `###`)
- Converts bullet/numbered lists into native Word lists
- Converts markdown tables into native Word tables
- Base document style: Calibri, 11pt

### Environment Expectations
- Bucket: `BRD_BUCKET` (preferred) or `GOOGLE_CLOUD_STORAGE_BUCKET`
- Project: `GOOGLE_CLOUD_PROJECT` or `PROJECT_ID`

---

## 6) Shared Platform/Design Characteristics

- Uses Google ADK agent framework (`Agent` / `LlmAgent` patterns).
- Uses Vertex/Gemini model family with environment-driven model selection.
- GCS-centric persistence for generated artifacts (reports/BRDs).
- Modular composition via specialized sub-agents where needed.
- Configurable prompts via env vars in multiple components.

---

## 7) Suggested PPT Narrative (Ready-to-Use)

### Slide 1 — Vision
“A portfolio of domain-specialized agents for business, cloud reliability, and architecture acceleration.”

### Slide 2 — Agent Landscape
Show the four main agents and their business outcomes:
- Financial advisor
- SRE incident analyzer
- GCP architecture expert
- BRD generator

### Slide 3 — Orchestration Depth
Highlight multi-agent orchestration in `financial_advisor` and `sre_agent`.

### Slide 4 — Artifact Automation
Show generated outputs stored in GCS:
- HTML incident reports
- DOCX BRDs

### Slide 5 — Enterprise Readiness
Focus on:
- structured outputs
- reproducibility
- environment-configurable behavior
- cloud-native integration (GCS + Vertex AI)

---

## 8) Quick Demo Ideas

1. **Financial Demo**
   - Input: ticker + risk profile + horizon
   - Output: strategy + execution + risk stack
2. **SRE Demo**
   - Input: Cloud Run log file in GCS
   - Output: HTML RCA report URL
3. **BRD Demo**
   - Input: raw project brief
   - Output: styled DOCX BRD link from GCS
4. **GCP Expert Demo**
   - Input: deployment/IAM/network issue
   - Output: RCA + architecture + Terraform-centric remediation

---

## 9) Repository Pointers

- `financial_advisor/`
- `sre_agent/`
- `gcpExpert/`
- `brd_generator/`

These folders contain each agent’s `agent.py`, prompt definitions, and supporting tools/sub-agents.
