# 🌤️ Weather Chatbot (MCP-Enabled)

A **Model Context Protocol (MCP)** powered weather assistant that allows users to query **live weather conditions, forecasts, alerts, and city coordinates** via multiple interfaces:
- 📡 **Web UI** (chatbot interface)  
- 🐍 **Python clients** (`client.py`, `client-stdio.py`, `client-sse.py`)  
- 🐳 **Dockerized API bridge & server**  

---

## 🚀 Features
- Query **weather alerts by state**
- Get **current weather conditions**
- Fetch **weather forecasts**
- Lookup **city coordinates**
- MCP-compliant server and clients
- Lightweight Dockerized deployment

---

## 🏗️ Architecture

This project follows the **MCP model** where a client communicates with an MCP server that processes weather queries.

### 🔹 High-Level Flow
1. User asks a weather-related question in the **chatbot UI** or via a **Python client**.  
2. Query is sent to the **Web API Bridge** (FastAPI service).  
3. The **Weather MCP Server (`server.py`)** receives the request.  
4. **Weather logic (`weather.py`)** processes the request using **data from `weather.json`**.  
5. Response flows back to the user through the same pipeline.  

---

## 📊 System Flowchart

![Weather Chatbot Flowchart](./weather_chatbot_flowchart.png)

---

## 📦 Installation & Setup

### 1️⃣ Clone Repository
```bash
git clone https://github.com/your-username/weather-mcp-chatbot.git
cd weather-mcp-chatbot
```

### 2️⃣ MCP Server Setup
Run the server directly:
```bash
python server.py
```

This uses configuration from **`weather.json`**:
```json
{
  "mcpServers": {
    "weather": {
      "command": "python", 
      "args": ["server.py"]
    }
  }
}
```

### 3️⃣ Run with Docker
Start both the server & API bridge:
```bash
docker-compose -f docker-compose.live.yml up --build
```

- Weather MCP Server runs inside `weather-mcp-server`  
- Web API Bridge (FastAPI) runs on **http://localhost:8081**  

### 4️⃣ Access Web Chatbot
Open in your browser:
```
http://localhost:8081/static/enhanced_chatbot.html
```

---

## 🐍 MCP Clients

This repo provides **3 Python clients** to connect with the MCP weather server:

- `client.py` → Basic synchronous client  
- `client-stdio.py` → STDIO-based client (MCP-compliant)  
- `client-sse.py` → SSE-based client  

Example usage:
```bash
python client.py
```

---

## 💻 Example Queries
- **Alerts** → "Weather alerts for California"  
- **Conditions** → "Current weather conditions"  
- **Forecast** → "Weather forecast"  
- **Coordinates** → "Search Miami location"  

---

## 📁 Project Structure
```
.
├── client.py               # Basic MCP client
├── client-stdio.py         # STDIO-based client
├── client-sse.py           # SSE-based client
├── server.py               # MCP weather server
├── weather.py              # Weather logic/handlers
├── weather.json            # MCP server config
├── enhanced_chatbot.html   # Web UI
├── Dockerfile              # Server Dockerfile
├── Dockerfile.api          # API bridge Dockerfile
├── docker-compose.live.yml # Orchestration
└── weather_chatbot_flowchart.png # System diagram
```

---

## 🤝 Contributing
Pull requests are welcome! For major changes, please open an issue first to discuss what you’d like to improve.

---

## 📜 License
MIT License © 2025 [Your Name]  
