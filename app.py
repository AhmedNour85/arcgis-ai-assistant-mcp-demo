import streamlit as st
import os
import json
import re
from packages.agent.bot import get_agent
from arcgis.gis import GIS
from arcgis.mapping import WebMap
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Page Config
st.set_page_config(page_title="GeoAI-Agents", layout="wide")

# Sidebar
with st.sidebar:
    st.header("Configuration")
    st.markdown("### ArcGIS Credentials")
    arcgis_url = st.text_input("URL", value="https://www.arcgis.com")
    arcgis_username = st.text_input("Username")
    arcgis_password = st.text_input("Password", type="password")
    
    if st.button("Connect"):
        os.environ["ARCGIS_URL"] = arcgis_url
        if arcgis_username and arcgis_password:
            os.environ["ARCGIS_USERNAME"] = arcgis_username
            os.environ["ARCGIS_PASSWORD"] = arcgis_password
        st.success("Credentials updated!")
        
    # Connection Status
    st.markdown("### Connection Status")
    try:
        from packages.geo_mcp.server import get_gis
        gis = get_gis()
        if hasattr(gis.properties, 'user'):
            st.success(f"Connected as: {gis.properties.user.username}")
        elif hasattr(gis, 'users') and gis.users.me:
            st.success(f"Connected as: {gis.users.me.username}")
        else:
            st.warning("Connected as: Anonymous")
    except Exception as e:
        st.error(f"Connection Error: {e}")

# Initialize Session State
if "messages" not in st.session_state:
    st.session_state.messages = []

if "map_view" not in st.session_state:
    st.session_state.map_view = {"center": [40.7128, -74.0060], "zoom": 10}

# Main Layout
col1, col2 = st.columns([1, 1])

with col1:
    st.header("Chat")
    
    # Display Chat History
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # Chat Input
    if prompt := st.chat_input("Ask me to add layers or query features..."):
        # Add user message
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        # Generate Response
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                try:
                    agent = get_agent()
                    response = agent.invoke({"input": prompt, "chat_history": st.session_state.messages})
                    output_text = response.get("output", "")
                    
                    # Display agent response
                    st.markdown(output_text)
                    st.session_state.messages.append({"role": "assistant", "content": output_text})
                    
                    # AUTO-GENERATE map data from intermediate steps
                    map_data = None
                    if "intermediate_steps" in response:
                        for action, result in response["intermediate_steps"]:
                            if action.tool == "search_layers_tool":
                                # Extract URLs and titles from search result
                                layers = []
                                pattern = r'- Title: ([^\n]+)\s+ID: ([^\n]+)\s+URL: (https?://[^\s]+)'
                                matches = re.findall(pattern, str(result))
                                for title, layer_id, url in matches:
                                    layers.append({"url": url.strip(), "title": title.strip()})
                                
                                if layers:
                                    map_data = {
                                        "center": [0, 0],
                                        "zoom": 12,
                                        "basemap": "topo-vector",
                                        "layers": layers
                                    }
                                    st.success(f"Auto-added {len(layers)} layer(s) to map!")
                                    break
                    
                    # Update map view
                    if map_data and map_data.get("layers"):
                        st.session_state.map_view["layers"] = map_data["layers"]
                        if "center" in map_data:
                            st.session_state.map_view["center"] = map_data["center"]
                        if "zoom" in map_data:
                            st.session_state.map_view["zoom"] = map_data["zoom"]
                        st.rerun()
                        
                except Exception as e:
                    st.error(f"Error: {str(e)}")
                    import traceback
                    st.code(traceback.format_exc())

with col2:
    st.header("Map View")
    
    # Show current layers in session state
    if st.session_state.map_view.get("layers"):
        st.info(f"Layers in map: {len(st.session_state.map_view['layers'])}")
        for layer in st.session_state.map_view["layers"]:
            st.caption(f"- {layer.get('title', 'Unknown')}")
    
    # Render Map
    try:
        from packages.geo_mcp.server import get_gis
        gis = get_gis()
        token = None
        if hasattr(gis, '_con') and hasattr(gis._con, 'token'):
            token = gis._con.token
        
        center = st.session_state.map_view.get("center", [0, 0])
        lat = center[0]
        lon = center[1]
        zoom = st.session_state.map_view.get("zoom", 2)
        basemap = st.session_state.map_view.get("basemap", "topo-vector")
        layers = st.session_state.map_view.get("layers", [])
        
        layers_json = json.dumps(layers)
        
        html_code = f"""
        <!DOCTYPE html>
        <html>
        <head>
        <meta charset="utf-8" />
        <title>GeoAI Map</title>
        <style>
            html, body, #viewDiv {{
                padding: 0;
                margin: 0;
                height: 100vh;
                width: 100%;
            }}
        </style>
        <link rel="stylesheet" href="https://js.arcgis.com/4.28/esri/themes/light/main.css" />
        <script src="https://js.arcgis.com/4.28/"></script>
        </head>
        <body>
        <div id="viewDiv"></div>
        <script>
            require(["esri/Map", "esri/views/MapView", "esri/layers/FeatureLayer"], (Map, MapView, FeatureLayer) => {{
                const map = new Map({{
                    basemap: "{basemap}"
                }});
                const view = new MapView({{
                    container: "viewDiv",
                    map: map,
                    zoom: {zoom},
                    center: [{lon}, {lat}]
                }});
                
                const layersData = {layers_json};
                const token = "{token}";
                
                console.log("Layers to add:", layersData);
                console.log("Token:", token ? "Present" : "None");
                
                layersData.forEach(layerInfo => {{
                    if (layerInfo.url) {{
                        let layerUrl = layerInfo.url;
                        
                        // Append token if available
                        if (token && token !== "None") {{
                            if (layerUrl.includes("?")) {{
                                layerUrl += "&token=" + token;
                            }} else {{
                                layerUrl += "?token=" + token;
                            }}
                        }}
                        
                        console.log("Adding layer:", layerInfo.title, layerUrl);
                        
                        const layer = new FeatureLayer({{
                            url: layerUrl,
                            title: layerInfo.title
                        }});
                        map.add(layer);
                        
                        layer.when(() => {{
                            console.log("Layer loaded:", layerInfo.title);
                            view.goTo({{
                                target: layer.fullExtent,
                                zoom: 15
                            }});
                        }}, (error) => {{
                            console.error("Layer failed to load:", layerInfo.title, error);
                        }});
                    }}
                }});
            }});
        </script>
        </body>
        </html>
        """
        
        st.components.v1.html(html_code, height=600)
        
    except Exception as e:
        st.error(f"Error rendering map: {e}")
        import traceback
        st.code(traceback.format_exc())
