import asyncio
import nest_asyncio
from mcp import ClientSession
from mcp.client.sse import sse_client

nest_asyncio.apply()

async def main():
    # Connect to the server using SSE (updated port)
    async with sse_client("http://localhost:9000/sse") as (read_stream, write_stream):
        async with ClientSession(read_stream, write_stream) as session:
            # Initialize the connection
            await session.initialize()
            
            # List available tools
            tools_result = await session.list_tools()
            print("Available tools:")
            for tool in tools_result.tools:
                print(f" - {tool.name}: {tool.description}")
            
            print("\n" + "="*50)
            
            # Test 1: Weather alerts (this one was already correct)
            print("\n1. Testing Weather Alerts (CA):")
            result = await session.call_tool("get_alerts", arguments={"state": "CA"})
            print(f"Weather alerts: {result.content[0].text}")
            
            print("\n" + "="*50)
            
            # Test 2: Search for city coordinates
            print("\n2. Testing Location Search (Miami, FL):")
            result = await session.call_tool("search_location", arguments={"city": "Miami", "state": "FL"})
            print(f"Location search: {result.content[0].text}")
            
            print("\n" + "="*50)
            
            # Test 3: Get forecast for New York coordinates
            print("\n3. Testing Forecast (New York coordinates):")
            result = await session.call_tool("get_forecast", arguments={"latitude": 40.7128, "longitude": -74.0060})
            print(f"Forecast: {result.content[0].text}")
            
            print("\n" + "="*50)
            
            # Test 4: Get current conditions for Miami coordinates
            print("\n4. Testing Current Conditions (Miami coordinates):")
            result = await session.call_tool("get_current_conditions", arguments={"latitude": 25.7617, "longitude": -80.1918})
            print(f"Current conditions: {result.content[0].text}")
            
            print("\n" + "="*50)
            
            # Test 5: Get hourly forecast for Chicago coordinates
            print("\n5. Testing Hourly Forecast (Chicago coordinates):")
            result = await session.call_tool("get_hourly_forecast", arguments={"latitude": 41.8781, "longitude": -87.6298})
            print(f"Hourly forecast: {result.content[0].text}")

if __name__ == "__main__":
    asyncio.run(main())
