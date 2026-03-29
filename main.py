import os
import json
import httpx
from fastmcp import FastMCP
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

BASE_URL = "https://stock.indianapi.in"

# Create server instance
mcp = FastMCP("IndiaStockExchange")

# Helper function for making API requests
async def make_api_request(endpoint: str, params: dict = None) -> dict | list | str:
    api_key = os.getenv("INDIAN_STOCK_API_KEY")
    if not api_key:
        return {"error": "INDIAN_STOCK_API_KEY environment variable is not set. Please provide the API key."}
    
    headers = {
        "x-api-key": api_key
    }
    
    url = f"{BASE_URL}{endpoint}"
    
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(url, headers=headers, params=params)
            response.raise_for_status()
            return response.json()
        except httpx.HTTPStatusError as e:
            return {"error": f"HTTP error! status: {e.response.status_code}", "details": e.response.text}
        except Exception as e:
            return {"error": f"Error making request: {str(e)}"}

@mcp.tool()
async def get_stock_details(name: str) -> str:
    """Get detailed company profiles, stock prices, and financials.
    
    Args:
        name: Name of the stock (e.g., 'RELIANCE')
    """
    result = await make_api_request("/stock", {"name": name})
    return json.dumps(result, indent=2)

@mcp.tool()
async def get_historical_data(stock_name: str, period: str, filter: str = "price") -> str:
    """Get historical price and metric data for a stock.
    
    Args:
        stock_name: Name of the stock (e.g., 'RELIANCE')
        period: Time period (options: '1m', '6m', '1yr', '3yr', '5yr', '10yr', 'max')
        filter: Metric to filter by (options: 'price', 'pe', 'sm', 'evebitda', 'ptb', 'mcs')
    """
    result = await make_api_request("/historical_data", {
        "stock_name": stock_name, 
        "period": period, 
        "filter": filter
    })
    return json.dumps(result, indent=2)

@mcp.tool()
async def search_industry(query: str) -> str:
    """Search for companies by industry.
    
    Args:
        query: Industry name or keyword (e.g., 'IT')
    """
    result = await make_api_request("/industry_search", {"query": query})
    return json.dumps(result, indent=2)

@mcp.tool()
async def search_mutual_fund(query: str) -> str:
    """Search for mutual funds by name or keyword.
    
    IMPORTANT: Use short keywords (1-3 words), NOT full fund names.
    The API does not support long search strings.
    
    Args:
        query: Short keyword to search for (e.g., 'Nippon', 'multi cap', 'HDFC flexi')
               DO NOT pass full fund names like 'Nippon India Multi Cap Fund Direct Growth'
               
    Examples of good queries: 'Nippon', 'SBI bluechip', 'HDFC mid cap', 'Axis small cap'
    """
    if len(query.split()) > 5:
        return json.dumps({
            "error": "Query too long. Use a short keyword (1-3 words) instead of the full fund name.",
            "hint": f"Try a shorter keyword, e.g. '{query.split()[0]} {query.split()[1]}' instead of the full name."
        }, indent=2)
    result = await make_api_request("/mutual_fund_search", {"query": query})
    return json.dumps(result, indent=2)

@mcp.tool()
async def get_trending_stocks() -> str:
    """Get a list of currently trending stocks."""
    result = await make_api_request("/trending")
    return json.dumps(result, indent=2)

@mcp.tool()
async def get_ipo_data() -> str:
    """Get ongoing and upcoming IPO data."""
    result = await make_api_request("/ipo")
    return json.dumps(result, indent=2)

@mcp.tool()
async def get_news() -> str:
    """Get the latest stock market and financial news."""
    result = await make_api_request("/news")
    return json.dumps(result, indent=2)

@mcp.tool()
async def get_stock_forecasts(stock_id: str) -> str:
    """Get analyst forecasts and target prices for a stock.
    
    Args:
        stock_id: ID of the stock
    """
    result = await make_api_request("/stock_forecasts", {"stock_id": stock_id})
    return json.dumps(result, indent=2)

@mcp.tool()
async def get_corporate_actions(stock_name: str) -> str:
    """Get data on dividends, splits, and other corporate actions for a stock.
    
    Args:
        stock_name: Name of the stock
    """
    result = await make_api_request("/corporate_actions", {"stock_name": stock_name})
    return json.dumps(result, indent=2)

@mcp.tool()
async def get_commodities() -> str:
    """Get commodity futures and spot prices."""
    result = await make_api_request("/commodities")
    return json.dumps(result, indent=2)

@mcp.tool()
async def get_price_shockers() -> str:
    """Get stocks with significant intraday price/volume movements."""
    result = await make_api_request("/price_shockers")
    return json.dumps(result, indent=2)

if __name__ == "__main__":
    mcp.run()
