# Twiggy Genie — System Architecture

## 1. Overview

Twiggy Genie is an AI-powered food ordering assistant built using FastAPI, SQLite, FastMCP, and a web-based chat interface.

The system allows users to discover restaurants, explore menus, manage carts, preview orders, place orders, and track order status.

## 2. Architecture Components

### Frontend
Technologies: HTML, CSS, JavaScript

Responsibilities:
- Provides a web-based chat interface.
- Accepts natural-language messages from users.
- Sends messages to the backend through HTTP requests.
- Displays Genie responses.

### Genie Chat Layer
File: `backend/genie.py`

Responsibilities:
- Processes incoming chat messages.
- Identifies supported food ordering intents using keyword-based routing.
- Calls appropriate MCP tools.
- Returns tool results to the user.

### REST API Backend
File: `backend/main.py`

Technology: FastAPI

Responsibilities:
- User registration and login.
- User profile management.
- Restaurant discovery and menu APIs.
- Cart management.
- Order preview and confirmation.
- Order placement, tracking, and cancellation.

### MCP Server
File: `backend/mcp_server.py`

Technology: FastMCP

Responsibilities:
- Exposes food ordering operations as MCP tools.
- Allows MCP clients to access restaurant and commerce functions.
- Connects tool operations to the SQLite database.

### Database Layer
Files:
- `backend/database.py`
- `backend/models.py`

Technology: SQLite and SQLAlchemy

Stores:
- User accounts
- Restaurant information
- Dish information
- Cart items
- Order records

## 3. System Flow

```text
              USER
               |
               v
        GENIE CHAT UI
       HTML / CSS / JS
               |
               v
          CHAT API
        FastAPI /chat
               |
               v
         GENIE ROUTER
       Keyword Intent Logic
               |
               v
          MCP CLIENT
               |
               v
          MCP SERVER
          FastMCP
               |
               v
         TOOL EXECUTION
               |
               v
        SQLAlchemy ORM
               |
               v
          SQLITE DB
               |
               v
        TOOL RESPONSE
               |
               v
         GENIE REPLY
               |
               v
          USER UI
```

## 4. Order Lifecycle

```text
Restaurant Search
        |
        v
    Menu Browse
        |
        v
    Add to Cart
        |
        v
    Preview Order
        |
        v
 Confirmation ID
        |
        v
    Place Order
        |
        v
   Track Order
        |
        v
 Cancel if Eligible
```

## 5. MCP Tools

The MCP server exposes the following operations:

1. `search_restaurants`
2. `get_menu`
3. `add_to_cart`
4. `view_cart`
5. `preview_order`
6. `place_order`
7. `track_order`
8. `cancel_order`

## 6. Technology Stack

| Layer | Technology |
|---|---|
| Front