from langchain_ollama import ChatOllama
from langchain.agents import AgentExecutor, create_tool_calling_agent
from langchain_core.prompts import ChatPromptTemplate
from langchain.tools import tool
from packages.geo_mcp.server import search_layers, generate_map_view, query_feature_layer, search_and_count_layer

# Wrap MCP tools as LangChain tools
@tool
def search_layers_tool(query: str, my_content: bool = False) -> str:
    """Search for feature layers in ArcGIS Online/Enterprise. Set my_content=True to search ONLY your own content."""
    return search_layers(query, my_content=my_content)

@tool
def generate_map_view_tool(location: str) -> str:
    """Geocodes a location to get coordinates for the map view."""
    return generate_map_view(location)

@tool
def query_feature_layer_tool(layer_url: str, where_clause: str = "1=1", return_count: bool = False) -> str:
    """Query a specific feature layer. YOU MUST HAVE A VALID URL. If you don't have the URL, use search_layers_tool FIRST to find it. Set return_count=True to get the total number of features."""
    return query_feature_layer(layer_url, where_clause, return_count=return_count)

@tool
def search_and_count_layer_tool(query: str, where_clause: str = "1=1") -> str:
    """Search for a layer and count its features in one step. Use this when the user asks 'how many...' and you don't have the URL."""
    return search_and_count_layer(query, where_clause)

def get_agent():
    # Initialize LLM
    llm = ChatOllama(model="qwen2.5:1.5b", temperature=0)
    
    # Define tools
    tools = [search_layers_tool, generate_map_view_tool, query_feature_layer_tool, search_and_count_layer_tool]
    
    # Define Prompt with ENFORCED JSON output for layers
    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are a GeoAI-Agents Assistant. You help users find maps, layers, and data using ArcGIS. "
                   "TOOLS:\n"
                   "- generate_map_view_tool(location): Show a map of a place (e.g. 'New York'). DO NOT use this to show layers.\n"
                   "- search_layers_tool(query, my_content=False): Search for layers. Use my_content=True ONLY if user asks for 'my layers'.\n"
                   "- query_feature_layer_tool(layer_url, where_clause='1=1', return_count=False): Query a layer. Use return_count=True for counting.\n"
                   "- search_and_count_layer_tool(query, where_clause='1=1'): Search and count in one step. USE THIS for 'how many' questions.\n\n"
                   "CRITICAL RULES:\n"
                   "1. 'How many...': CALL `search_and_count_layer_tool(query)` immediately.\n"
                   "2. Your response MUST contain the Markdown table returned by counting tools. Do not just summarize.\n"
                   "3. WHEN YOU FIND LAYERS: You MUST include a JSON code block at the END of your response.\n"
                   "4. The JSON block is MANDATORY for visualization. Without it, layers won't show on the map.\n\n"
                   "JSON FORMAT (REQUIRED when layers are found):\n"
                   "```json\n"
                   '{{\"center\": [0, 0], \"zoom\": 12, \"basemap\": \"topo-vector\", \"layers\": [{{\"url\": \"LAYER_URL\", \"title\": \"Layer Title\"}}]}}\n'
                   "```\n\n"
                   "EXAMPLE when finding palm_trees:\n"
                   "I found 2 palm tree layers:\n\n"
                   "- Title: Palm Trees\n"
                   "  URL: https://services.../palm_trees/FeatureServer\n\n"
                   "- Title: Palm Trees v2\n"
                   "  URL: https://services.../palm_trees_v2/FeatureServer\n\n"
                   "```json\n"
                   '{{\"center\": [0, 0], \"zoom\": 12, \"basemap\": \"topo-vector\", \"layers\": [{{\"url\": \"https://services.../palm_trees/FeatureServer\", \"title\": \"Palm Trees\"}}, {{\"url\": \"https://services.../palm_trees_v2/FeatureServer\", \"title\": \"Palm Trees v2\"}}]}}\n'
                   "```\n\n"
                   "Remember: ALWAYS end your response with the JSON block when you find layers!"),

        ("placeholder", "{chat_history}"),
        ("human", "{input}"),
        ("placeholder", "{agent_scratchpad}"),
    ])
    
    # Create Agent
    agent = create_tool_calling_agent(llm, tools, prompt)
    
    # Create Executor
    agent_executor = AgentExecutor(agent=agent, tools=tools, verbose=True, return_intermediate_steps=True)
    
    return agent_executor
