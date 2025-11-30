# GeoAI-Agents - Setup and Run Instructions

## Prerequisites
1.  **Python 3.9+** installed.
2.  **Ollama** installed and running.
    - Pull the model: `ollama pull qwen2.5:1.5b`
    - Start the server: `ollama serve`

## Installation

### Windows (Automated)
1.  Double-click `setup_windows.bat` to create the virtual environment and install dependencies.
2.  (Optional) Edit the generated `.env` file with your ArcGIS credentials.

### Manual
1.  Install dependencies:
    ```bash
    pip install -r requirements.txt
    ```

## Configuration
1.  (Optional) Create a `.env` file based on `.env.example` if you have ArcGIS credentials.
    - You can also enter them in the Streamlit sidebar.

## Running the App
### Windows
1.  Double-click `run_app.bat`.

### Manual
1.  Run the Streamlit app:
    ```bash
    streamlit run app.py
    ```

## Usage
1.  **Chat**: Ask questions like "Find wildfire layers in California" or "Show me a map of Paris".
2.  **Map**: The map on the right will update when the agent identifies a location.
3.  **Layers**: The agent will list layers found in ArcGIS Online.
