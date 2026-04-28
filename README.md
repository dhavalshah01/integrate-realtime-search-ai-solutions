# Integrate Real-Time Search in AI Solutions

A hands-on workshop demonstrating how to integrate real-time web search into AI solutions using the **Bing Grounding** service — via **Agent Service**, **API endpoints**, **MCP**, and the **Web Search** tool.

## Architecture Overview

```mermaid
graph TB
    subgraph "Azure Resource Group"
        subgraph "Microsoft Foundry Account"
            AI[AI Services Account<br/>S0 SKU]
            MODEL[GPT-4.1 Model<br/>Deployment]
            PROJECT[Foundry Project<br/>realtime-search-project]
        end
        
        BING[Bing Grounding Resource<br/>Microsoft.Bing/accounts<br/>G1 SKU]
        CONN[Bing Connection<br/>BingGrounding]
    end

    subgraph "Demo Applications"
        DEMO1[Demo 1: Web Search API<br/>Responses API + web_search tool]
        DEMO2[Demo 2: Bing Grounding Agent<br/>Agent Service + domain filtering]
        DEMO3[Demo 3: Bing Grounding REST API<br/>Direct Bing API calls]
        DEMO4[Demo 4: Bing Grounding MCP<br/>Model Context Protocol]
        DEMO5[Demo 5: Advanced Search<br/>Domain filtering + streaming]
    end

    DEMO1 -->|Responses API| AI
    DEMO2 -->|Agent Service| PROJECT
    PROJECT -->|Bing Connection| CONN
    CONN --> BING
    DEMO3 -->|REST API| BING
    DEMO3 -->|Responses API| AI
    DEMO4 -->|MCP Protocol| BING
    DEMO4 -->|Responses API| AI
    DEMO5 -->|Responses API| AI
    AI --> MODEL
    AI -->|web_search tool| BING
    BING -->|Real-time results| AI

    style DEMO1 fill:#4CAF50,color:#fff
    style DEMO2 fill:#E91E63,color:#fff
    style DEMO3 fill:#2196F3,color:#fff
    style DEMO4 fill:#9C27B0,color:#fff
    style DEMO5 fill:#FF9800,color:#fff
    style BING fill:#0078D4,color:#fff
    style AI fill:#FF9800,color:#fff
    style PROJECT fill:#00BCD4,color:#fff
```

## Key Concepts

| Approach | Agent Service? | Tool / Method | Best For |
|---|---|---|---|
| **Web Search (Responses API)** | No | `web_search` tool | Simplest integration, zero Bing setup |
| **Bing Grounding Agent** | **Yes** | Agent + BingGroundingTool | Multi-turn conversations with search |
| **Bing Grounding REST API** | No | Direct HTTP calls | Full control over search parameters |
| **Bing Grounding MCP** | No | Model Context Protocol | Standardized tool integration |
| **Domain-Filtered Search** | No | `web_search` + filters | Restricting to trusted domains |

## Project Structure

```text
├── README.md                       # This file
├── usecase.txt                     # Workshop use case description
├── infra/                          # Bicep infrastructure-as-code
│   ├── main.bicep                  # Main deployment template
│   ├── main.bicepparam             # Parameters file
│   └── modules/
│       ├── ai-account.bicep        # AI Services account + model
│       ├── ai-project.bicep        # Foundry Project
│       └── bing-grounding.bicep    # Bing Grounding resource + connection
├── src/                            # Python demo applications
│   ├── requirements.txt            # Python dependencies
│   ├── demo1_web_search_api.py     # Web Search via Responses API
│   ├── demo2_bing_grounding_agent.py # Bing Grounding Agent (Agent Service)
│   ├── demo3_bing_rest_api.py      # Bing Grounding REST API (no agent)
│   ├── demo4_bing_mcp.py           # Bing Grounding via MCP
│   └── demo5_advanced_search.py    # Domain filtering + streaming
└── docs/                           # Step-by-step workshop labs
    ├── lab1-deploy-infrastructure.md
    ├── lab2-web-search-api.md
    ├── lab3-bing-grounding-agent.md
    ├── lab4-bing-grounding-api.md
    ├── lab5-bing-grounding-mcp.md
    └── lab6-advanced-search.md
```

## Prerequisites

- Azure subscription (paid — free credits don't support Bing Grounding)
- Azure CLI installed and logged in
- Python 3.10+
- Contributor or Owner role on the resource group

## Quick Start

```bash
# 1. Deploy infrastructure
az group create --name rg-realtime-search-demo --location eastus
az deployment group create \
  --resource-group rg-realtime-search-demo \
  --template-file infra/main.bicep

# 2. Setup Python environment
cd src
python -m venv .venv
.venv\Scripts\activate      # Windows
pip install -r requirements.txt

# 3. Configure environment
# Create .env file with deployment outputs + API keys

# 4. Run demos
python demo1_web_search_api.py       # Web Search (simplest)
python demo2_bing_grounding_agent.py # Bing Grounding Agent (Agent Service)
python demo3_bing_rest_api.py        # Bing REST API (full control)
python demo4_bing_mcp.py             # MCP integration
python demo5_advanced_search.py      # Domain filtering + streaming
```

## Labs

| Lab | Title | Duration |
|-----|-------|----------|
| 1 | [Deploy Infrastructure](docs/lab1-deploy-infrastructure.md) | 15 min |
| 2 | [Web Search via Responses API](docs/lab2-web-search-api.md) | 15 min |
| 3 | [Bing Grounding Agent with Domain Filtering](docs/lab3-bing-grounding-agent.md) | 20 min |
| 4 | [Bing Grounding REST API](docs/lab4-bing-grounding-api.md) | 15 min |
| 5 | [Bing Grounding via MCP](docs/lab5-bing-grounding-mcp.md) | 15 min |
| 6 | [Advanced: Domain Filtering, Streaming & Citations](docs/lab6-advanced-search.md) | 20 min |

## Skills You'll Learn

By completing this workshop, you will gain hands-on experience with:

| Skill | Labs | Description |
|-------|------|-------------|
| **Azure Infrastructure as Code** | 1 | Deploy and manage Azure resources using Bicep templates |
| **Azure OpenAI Responses API** | 2, 6 | Use the Responses API with tool integrations for grounded answers |
| **Real-Time Web Grounding** | 2–6 | Ground LLM responses in live web data to eliminate hallucinations |
| **Azure AI Agent Service** | 3 | Create persistent agents with conversation threads and tool orchestration |
| **Bing Grounding Service** | 3, 4, 5 | Integrate Bing search via connections, REST API, and MCP |
| **REST API Integration** | 4 | Call Bing directly for full control over search parameters and raw results |
| **Model Context Protocol (MCP)** | 5 | Connect AI models to external tools using the open MCP standard |
| **Domain Filtering** | 3, 6 | Restrict search results to trusted domains (soft and hard enforcement) |
| **Streaming Responses** | 6 | Deliver real-time token-by-token output for better user experience |
| **Geo-Located Search** | 6 | Return region-specific results based on user location |
| **Citation Handling** | 2–6 | Extract and display source URLs per Bing's terms of use |
| **Python SDK (OpenAI & Azure AI)** | 2–6 | Use the `openai` and `azure-ai-projects` Python SDKs |
