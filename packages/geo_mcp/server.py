import os
from mcp.server.fastmcp import FastMCP
from arcgis.gis import GIS
from arcgis.geocoding import geocode
from dotenv import load_dotenv

load_dotenv()

# Initialize MCP Server
mcp = FastMCP("ArcGIS GeoAI")

# Initialize MCP Server
mcp = FastMCP("ArcGIS GeoAI")

def get_gis():
    """Get a GIS connection using current environment variables."""
    try:
        return GIS(
            url=os.getenv("ARCGIS_URL"),
            username=os.getenv("ARCGIS_USERNAME"),
            password=os.getenv("ARCGIS_PASSWORD")
        )
    except Exception as e:
        print(f"Failed to connect to ArcGIS, falling back to anonymous: {e}")
        return GIS()

@mcp.tool()
def search_layers(query: str, max_results: int = 5, my_content: bool = False) -> str:
    """
    Search for feature layers in ArcGIS Online/Enterprise.
    
    Args:
        query: The search query string (e.g., "wildfires", "hospitals").
        max_results: Maximum number of results to return.
        my_content: If True, searches only within the current user's content.
        
    Returns:
        A formatted string list of found layers with titles and URLs.
    """
    try:
        gis = get_gis()
        
        search_query = f"{query} type:Feature Service"
        if my_content:
            try:
                if hasattr(gis.properties, 'user'):
                    user = gis.properties.user.username
                elif hasattr(gis, 'users') and gis.users.me:
                    user = gis.users.me.username
                else:
                    return "Error: Cannot search 'my content' when not logged in."
                search_query += f" owner:{user}"
            except Exception as e:
                return f"Error determining current user: {e}"
                
        # Search for Feature Layers
        content = gis.content.search(query=search_query, max_items=max_results)
        
        if not content:
            user = "Anonymous"
            try:
                if hasattr(gis.properties, 'user'):
                    user = gis.properties.user.username
                elif hasattr(gis, 'users') and gis.users.me:
                    user = gis.users.me.username
            except:
                pass
            return f"No layers found for query: {query}. (Connected as: {user})"
        
        results = []
        for item in content:
            results.append(f"- Title: {item.title}\n  ID: {item.id}\n  URL: {item.url}\n  Snippet: {item.snippet}")
            
        return "\n\n".join(results)
    except Exception as e:
        return f"Error searching layers: {str(e)}"

@mcp.tool()
def generate_map_view(location: str) -> str:
    """
    Geocodes a location to get coordinates for the map view.
    
    Args:
        location: The place name or address (e.g., "New York City", "Paris").
        
    Returns:
        A JSON-like string with latitude, longitude, and suggested zoom level.
    """
    try:
        # geocode function doesn't need gis object usually, but let's keep it as is
        results = geocode(location)
        if not results:
            return f"Could not find location: {location}"
        
        # Get the first result
        loc = results[0]
        location_data = loc['location']
        # Simple logic to guess zoom, or just return extent
        return str({
            "center": [location_data['y'], location_data['x']],
            "zoom": 12, # Default zoom
            "name": loc['address']
        })
    except Exception as e:
        return f"Error geocoding location: {str(e)}"

@mcp.tool()
def query_feature_layer(layer_url: str, where_clause: str = "1=1", out_fields: str = "*", max_record_count: int = 5, return_count: bool = False) -> str:
    """
    Query a specific feature layer for data.
    
    Args:
        layer_url: The URL of the feature layer.
        where_clause: SQL-like where clause (default "1=1").
        out_fields: Fields to retrieve (default "*").
        max_record_count: Max records to return (ignored if return_count is True).
        return_count: If True, returns the total count of features matching the query.
        
    Returns:
        String representation of the features found or the count.
    """
    try:
        from arcgis.features import FeatureLayer
        gis = get_gis()
        
        # Ensure URL points to a layer (ends with /<id>)
        # If it ends with FeatureServer or MapServer, try to find the first layer
        if layer_url.rstrip("/").endswith("Server"):
            try:
                import requests
                # Query the service definition
                params = {"f": "json"}
                if hasattr(gis, '_con') and gis._con.token:
                    params["token"] = gis._con.token
                
                resp = requests.get(layer_url, params=params)
                data = resp.json()
                
                if "layers" in data and data["layers"]:
                    # Get the first layer ID
                    layer_id = data["layers"][0]["id"]
                    layer_url = f"{layer_url.rstrip('/')}/{layer_id}"
                    print(f"DEBUG: Auto-detected layer URL: {layer_url}")
                else:
                    print("Warning: Could not find layers in service definition, defaulting to /0")
                    layer_url = layer_url.rstrip("/") + "/0"
            except Exception as e:
                print(f"Warning: Failed to query service definition ({e}), defaulting to /0")
                layer_url = layer_url.rstrip("/") + "/0"
            
        layer = FeatureLayer(layer_url, gis=gis)
        
        if return_count:
            try:
                # Try using ArcGIS API first
                count = layer.query(where=where_clause, return_count_only=True)
                return f"| Count | Filter |\n|---|---|\n| {count} | {where_clause} |\n\n(Hint: If you want to visualize these specific features, include 'definition_expression': '{where_clause}' in the layer JSON)"
            except Exception as e:
                print(f"Warning: layer.query failed ({e}), attempting direct REST request...")
                try:
                    import requests
                    # Construct query URL
                    query_url = f"{layer_url}/query"
                    params = {
                        "where": where_clause,
                        "returnCountOnly": "true",
                        "f": "json"
                    }
                    # Handle token if available
                    if hasattr(gis, '_con') and gis._con.token:
                        params["token"] = gis._con.token
                        
                    response = requests.get(query_url, params=params)
                    data = response.json()
                    
                    if "count" in data:
                        return f"| Count | Filter |\n|---|---|\n| {data['count']} | {where_clause} |\n\n(Hint: If you want to visualize these specific features, include 'definition_expression': '{where_clause}' in the layer JSON)"
                    elif "error" in data:
                        return f"Error from REST API: {data['error']}"
                    else:
                        return f"Unexpected response from REST API: {data}"
                        
                except Exception as e2:
                    return f"Error counting features: {str(e)} | REST fallback error: {str(e2)}"
            
        features = layer.query(where=where_clause, out_fields=out_fields, return_geometry=False, result_record_count=max_record_count)
        
        if not features.features:
            return "No features found matching the criteria."
            
        return str(features.sdf.head(max_record_count).to_markdown())
    except Exception as e:
        return f"Error querying layer: {str(e)}"

@mcp.tool()
def search_and_count_layer(query: str, where_clause: str = "1=1") -> str:
    """
    Search for a layer and count its features in one step.
    Use this when the user asks "how many..." and you don't have the URL.
    
    Args:
        query: The layer name to search for.
        where_clause: The filter to apply (default "1=1").
        
    Returns:
        A Markdown table with the count.
    """
    try:
        # Reuse search_layers logic but get objects
        gis = get_gis()
        search_query = f"{query} type:Feature Service"
        
        # Try to find my content first if logged in, else general
        # For simplicity, just search everything but prioritize
        content = gis.content.search(query=search_query, max_items=5)
        
        if not content:
            return f"No layers found for query: {query}"
            
        # Pick the best match (first one for now)
        target_item = content[0]
        layer_url = target_item.url
        
        # Call query_feature_layer logic
        count_result = query_feature_layer(layer_url, where_clause=where_clause, return_count=True)
        
        return f"Found Layer: {target_item.title}\nURL: {layer_url}\n\n{count_result}"
        
    except Exception as e:
        return f"Error in search_and_count: {str(e)}"


if __name__ == "__main__":
    mcp.run()
