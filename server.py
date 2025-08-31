from typing import Any
import httpx
from mcp.server.fastmcp import FastMCP
import json
from datetime import datetime
import sys

# Initialize FastMCP server
mcp = FastMCP("enhanced-weather")

# Constants
NWS_API_BASE = "https://api.weather.gov"
USER_AGENT = "enhanced-weather-app/2.0"

async def make_nws_request(url: str) -> dict[str, Any] | None:
    """Make a request to the NWS API with proper error handling."""
    headers = {
        "User-Agent": USER_AGENT,
        "Accept": "application/geo+json"
    }
    
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(url, headers=headers, timeout=30.0)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"NWS API Error: {e}", file=sys.stderr, flush=True)
            return None

def format_alert(feature: dict) -> str:
    """Format an alert feature into a readable string."""
    props = feature["properties"]
    return f"""
Event: {props.get('event', 'Unknown')}
Area: {props.get('areaDesc', 'Unknown')}
Severity: {props.get('severity', 'Unknown')}
Status: {props.get('status', 'Unknown')}
Description: {props.get('description', 'No description available')}
Instructions: {props.get('instruction', 'No specific instructions provided')}
Effective: {props.get('effective', 'Unknown')}
Expires: {props.get('expires', 'Unknown')}
"""

# IMPORTANT: Ensure ALL tools are properly decorated
@mcp.tool()
async def get_alerts(state: str) -> str:
    """Get weather alerts for a US state.
    
    Args:
        state: Two-letter US state code (e.g. CA, NY)
    """
    url = f"{NWS_API_BASE}/alerts/active/area/{state}"
    data = await make_nws_request(url)
    
    if not data or "features" not in data:
        return "Unable to fetch alerts or no alerts found."
    
    if not data["features"]:
        return "No active alerts for this state."
    
    alerts = [format_alert(feature) for feature in data["features"]]
    return "\n---\n".join(alerts)

@mcp.tool()
async def get_forecast(latitude: float, longitude: float) -> str:
    """Get weather forecast for a location using coordinates.
    
    Args:
        latitude: Latitude of the location (US only)
        longitude: Longitude of the location (US only)
    """
    # First get the forecast grid endpoint
    points_url = f"{NWS_API_BASE}/points/{latitude},{longitude}"
    points_data = await make_nws_request(points_url)
    
    if not points_data:
        return "Unable to fetch forecast data for this location. Make sure coordinates are within the US."
    
    # Get the forecast URL from the points response
    forecast_url = points_data["properties"]["forecast"]
    forecast_data = await make_nws_request(forecast_url)
    
    if not forecast_data:
        return "Unable to fetch detailed forecast."
    
    # Format the periods into a readable forecast
    periods = forecast_data["properties"]["periods"]
    forecasts = []
    
    for period in periods[:7]:  # Show 7 periods
        forecast = f"""
{period['name']}:
Temperature: {period['temperature']}°{period['temperatureUnit']}
Wind: {period['windSpeed']} {period['windDirection']}
Forecast: {period['detailedForecast']}
"""
        forecasts.append(forecast)
    
    return "\n---\n".join(forecasts)

@mcp.tool()
async def get_hourly_forecast(latitude: float, longitude: float) -> str:
    """Get hourly weather forecast for a location using coordinates.
    
    Args:
        latitude: Latitude of the location (US only)
        longitude: Longitude of the location (US only)
    """
    # First get the forecast grid endpoint
    points_url = f"{NWS_API_BASE}/points/{latitude},{longitude}"
    points_data = await make_nws_request(points_url)
    
    if not points_data:
        return "Unable to fetch forecast data for this location. Make sure coordinates are within the US."
    
    # Get the hourly forecast URL
    hourly_url = points_data["properties"]["forecastHourly"]
    hourly_data = await make_nws_request(hourly_url)
    
    if not hourly_data:
        return "Unable to fetch hourly forecast."
    
    # Format the hourly periods
    periods = hourly_data["properties"]["periods"]
    forecasts = []
    
    for period in periods[:24]:  # Show next 24 hours
        forecast = f"""
{period['startTime'][:16].replace('T', ' ')}:
Temperature: {period['temperature']}°{period['temperatureUnit']}
Wind: {period['windSpeed']} {period['windDirection']}
Condition: {period['shortForecast']}
"""
        forecasts.append(forecast)
    
    return f"24-Hour Forecast:\n" + "\n---\n".join(forecasts)

@mcp.tool()
async def get_current_conditions(latitude: float, longitude: float) -> str:
    """Get current weather conditions for a location.
    
    Args:
        latitude: Latitude of the location (US only)
        longitude: Longitude of the location (US only)
    """
    # Get the nearest weather station
    points_url = f"{NWS_API_BASE}/points/{latitude},{longitude}"
    points_data = await make_nws_request(points_url)
    
    if not points_data:
        return "Unable to fetch weather station data for this location."
    
    # Get current conditions from the nearest station
    stations_url = points_data["properties"]["observationStations"]
    stations_data = await make_nws_request(stations_url)
    
    if not stations_data or not stations_data.get("features"):
        return "No weather stations found for this location."
    
    # Get observations from first available station
    station_url = stations_data["features"][0]["id"]
    observations_url = f"{station_url}/observations/latest"
    obs_data = await make_nws_request(observations_url)
    
    if not obs_data:
        return "Unable to fetch current weather observations."
    
    props = obs_data["properties"]
    
    # Convert Celsius to Fahrenheit for temperature
    temp_c = props.get("temperature", {}).get("value")
    temp_f = (temp_c * 9/5) + 32 if temp_c is not None else "N/A"
    
    return f"""
Current Weather Conditions:
Station: {props.get('station', 'Unknown')}
Temperature: {temp_f}°F ({temp_c}°C)
Description: {props.get('textDescription', 'N/A')}
Wind Speed: {props.get('windSpeed', {}).get('value', 'N/A')} m/s
Wind Direction: {props.get('windDirection', {}).get('value', 'N/A')}°
Humidity: {props.get('relativeHumidity', {}).get('value', 'N/A')}%
Pressure: {props.get('barometricPressure', {}).get('value', 'N/A')} Pa
Visibility: {props.get('visibility', {}).get('value', 'N/A')} meters
Observation Time: {props.get('timestamp', 'N/A')}
"""

@mcp.tool()
async def search_location(city: str, state: str) -> str:
    """Search for coordinates of a US city to use with other weather tools.
    
    Args:
        city: City name
        state: Two-letter state code (e.g. CA, NY)
    """
    # Common city coordinates database
    common_cities = {
        "new york,ny": (40.7128, -74.0060),
        "los angeles,ca": (34.0522, -118.2437),
        "chicago,il": (41.8781, -87.6298),
        "houston,tx": (29.7604, -95.3698),
        "miami,fl": (25.7617, -80.1918),
        "seattle,wa": (47.6062, -122.3321),
        "denver,co": (39.7392, -104.9903)
    }
    
    key = f"{city.lower()},{state.lower()}"
    if key in common_cities:
        lat, lon = common_cities[key]
        return f"""
Location found: {city}, {state}
Coordinates: {lat}, {lon}
Use these coordinates with other weather tools like get_forecast() or get_current_conditions()
"""
    
    return f"""
Location search for {city}, {state} - coordinates not in database.
Try using major cities like:
- New York, NY (40.7128, -74.0060)
- Los Angeles, CA (34.0522, -118.2437)
- Chicago, IL (41.8781, -87.6298)
- Houston, TX (29.7604, -95.3698)
- Miami, FL (25.7617, -80.1918)
- Seattle, WA (47.6062, -122.3321)
"""

# Tool verification function
async def verify_tools():
    """Verify all tools are registered correctly."""
    tools = mcp.list_tools()
    print(f"Registered {len(tools)} tools:", file=sys.stderr, flush=True)
    for tool in tools:
        print(f"  - {tool.name}: {tool.description}", file=sys.stderr, flush=True)

# Fixed server startup with proper async handling
if __name__ == "__main__":
    import asyncio
    import sys

    async def verify_tools():
        """Verify all tools are registered correctly."""
        tools = await mcp.list_tools()  # Added 'await' here!
        print(f"Registered {len(tools)} tools:", file=sys.stderr, flush=True)
        for tool in tools:
            print(f"  - {tool.name}: {tool.description}", file=sys.stderr, flush=True)

    transport = "stdio"

    try:
        print("Starting NWS weather server...", file=sys.stderr, flush=True)
        
        # Verify tools are registered  
        asyncio.run(verify_tools())
        
        print("Server ready with all tools registered!", file=sys.stderr, flush=True)
        
        # This keeps the server alive
        mcp.run(transport="stdio")
        
    except Exception as e:
        print(f"Fatal server error: {e}", file=sys.stderr, flush=True)
        sys.exit(1)
