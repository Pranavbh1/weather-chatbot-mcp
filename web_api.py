from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
import asyncio
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
import uvicorn

app = FastAPI(title="Weather Chatbot API")

# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve static files (HTML, CSS, JS)
app.mount("/static", StaticFiles(directory="static"), name="static")

class ChatRequest(BaseModel):
    message: str

class ChatResponse(BaseModel):
    response: str

async def query_weather_server(user_message: str) -> str:
    """Query the MCP weather server with user message."""
    
    # Simple message routing to appropriate weather tools
    message_lower = user_message.lower()
    
    try:
        # Define server parameters
        server_params = StdioServerParameters(
            command="python",
            args=["server.py"]
        )
        
        async with stdio_client(server_params) as (read_stream, write_stream):
            async with ClientSession(read_stream, write_stream) as session:
                await session.initialize()
                
                # Route user message to appropriate tool
                if "alert" in message_lower:
                    # Extract state from message (simple approach)
                    state = "CA"  # Default, could be improved with NLP
                    for word in user_message.split():
                        if len(word) == 2 and word.isupper():
                            state = word
                            break
                    
                    result = await session.call_tool("get_alerts", arguments={"state": state})
                    return f"Weather alerts for {state}:\n{result.content[0].text}"
                
                elif "forecast" in message_lower or "weather" in message_lower:
                    # Default to New York coordinates
                    result = await session.call_tool("get_forecast", 
                        arguments={"latitude": 40.7128, "longitude": -74.0060})
                    return f"Weather forecast:\n{result.content[0].text}"
                
                elif "current" in message_lower or "now" in message_lower:
                    result = await session.call_tool("get_current_conditions", 
                        arguments={"latitude": 40.7128, "longitude": -74.0060})
                    return f"Current conditions:\n{result.content[0].text}"
                
                elif "search" in message_lower or "location" in message_lower:
                    result = await session.call_tool("search_location", 
                        arguments={"city": "Miami", "state": "FL"})
                    return result.content[0].text
                
                else:
                    # Default response
                    result = await session.call_tool("get_alerts", arguments={"state": "CA"})
                    return f"Here are current weather alerts:\n{result.content[0].text}"
                    
    except Exception as e:
        return f"Sorry, I couldn't fetch weather data right now. Error: {str(e)}"

@app.post("/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest):
    """Handle chat messages from the frontend."""
    try:
        response = await query_weather_server(request.message)
        return ChatResponse(response=response)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/")
async def root():
    """Serve the main chatbot page."""
    return {"message": "Weather Chatbot API is running! Visit /static/weather_chatbot.html"}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8080)
