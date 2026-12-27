# 🌿 Twiggy Genie
### AI-Powered Food Ordering Agent

Twiggy Genie is an intelligent food ordering assistant designed to simplify restaurant discovery, menu browsing, cart management, and order placement through a conversational interface.

The project combines a FastAPI commerce backend, a remote Model Context Protocol (MCP) server, and a web-based Genie chat interface.

## 🚀 Features

- User Registration and Login
- User Profile and Food Preferences
- Restaurant Discovery
- Restaurant Menu Browsing
- Food Cart Management
- Order Preview and Confirmation
- Order Placement
- Order Tracking
- Order Cancellation
- MCP Server with 8 Food Ordering Tools
- Web-Based Genie Chat Interface
- SQLite Database
- Evaluation Script with 30 Sample Test Intents

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend Development |
| FastAPI | REST API |
| SQLite | Database |
| SQLAlchemy | ORM |
| FastMCP | MCP Server |
| HTML | Frontend Structure |
| CSS | Frontend Styling |
| JavaScript | Chat Interface |
| JSON | Dataset and Evaluation Results |

## 📁 Project Structure

```text
Twiggy-Geniw/
│
├── backend/
│   ├── main.py
│   ├── models.py
│   ├── schemas.py
│   ├── database.py
│   ├── init_db.py
│   ├── import_data.py
│   ├── migrate_db.py
│   ├── mcp_server.py
│   ├── genie.py
│   ├── chat_routes.py
│   └── evaluate.py
│
├── frontend/
│   ├── templates/
│   │   └── chat.html
│   └── static/
│       ├── style.css
│       └── script.js
│
├── data/
│   ├── restaurants.json
│   ├── dishes.json
│   └── intents.json
│
├── evaluation_results.json
├── README.md
└── ARCHITECTURE.md
```

## ⚙️ Installation

### 1. Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd Twiggy-Geniw
```

### 2. Create Virtual Environment

```bash
python -m venv venv
```

### 3. Activate Virtual Environment

Windows:

```powershell
venv\Scripts\Activate.ps1
```

### 4. Install Dependencies

```bash
pip install fastapi uvicorn pandas python-multipart sqlalchemy pydantic fastmcp
```

### 5. Initialize Database

```bash
python -m backend.init_db
```

### 6. Import Dataset

```bash
python -m backend.import_data
```

### 7. Start FastAPI Backend

```bash
uvicorn backend.main:app --reload
```

## 🌐 Application URLs

| Component | URL |
|---|---|
| Backend | http://127.0.0.1:8000 |
| API Documentation | http://127.0.0.1:8000/docs |
| Health Check | http://127.0.0.1:8000/health |
| Genie Chat UI | http://127.0.0.1:8000/chat-ui |

## 🔌 MCP Server

Twiggy Genie provides an MCP server exposing food ordering operations as tools.

### Available MCP Tools

1. search_restaurants
2. get_menu
3. add_to_cart
4. view_cart
5. preview_order
6. place_order
7. track_order
8. cancel_order

### Start MCP Server

```bash
python -m backend.mcp_server
```

The MCP endpoint is configured at:

```text
http://127.0.0.1:8001/mcp
```

## 🧪 Evaluation

The project includes an evaluation script containing 30 sample food ordering intents.

Run:

```bash
python backend/evaluate.py
```

The script reports:

- Total Test Cases
- Successful API Responses
- Failed API Responses
- Success Rate
- Estimated Tool Calls
- Average Latency

Evaluation results are saved in:

```text
evaluation_results.json
```

The current local evaluation achieved a 100% successful API response rate across 30 test cases. This measures response availability, not full intent correctness or guardrail compliance.

## 🔒 Security and Limitations

This project is currently a development prototype.

Before production deployment, security improvements are required, including secure MCP user authentication, production-grade secret management, and comprehensive guardrail validation.

The current Genie implementation uses keyword-based intent routing and MCP tool integration. It is not yet a fully LLM-driven conversational agent.

## 🎯 Project Goal

To demonstrate how conversational interfaces, commerce APIs, and MCP tools can work together to create a food ordering assistant.

## 👩‍💻 Developer

Prachi Ahirwar