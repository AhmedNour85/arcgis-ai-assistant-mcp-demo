_# Detailed Windows Setup Guide for ArcGIS AI Assistant

This guide provides step-by-step instructions for setting up the required environment on a Windows operating system.

## 1. Python Environment Setup

It is highly recommended to use a virtual environment to manage dependencies.

1.  **Install Python:** Download and install Python 3.9 or 3.10 from the official Python website. Make sure to check the box to "Add Python to PATH" during installation.
2.  **Create Virtual Environments:** Since the MCP Server and Streamlit Client have slightly different dependencies (and to isolate potential conflicts with `arcgis`), we will use two separate environments.

    ```bash
    # Navigate to the project root
    cd C:\path\to\arcgis-ai-assistant

    # Create environment for the MCP Server
    python -m venv venv_server
    .\venv_server\Scripts\activate
    cd arcgis_mcp_server
    pip install -r requirements.txt
    deactivate

    # Create environment for the Streamlit Client
    python -m venv venv_client
    .\venv_client\Scripts\activate
    cd ..\streamlit_client
    pip install -r requirements.txt
    deactivate
    ```

## 2. Ollama Setup

1.  **Download and Install Ollama:**
    *   Download the Windows installer from the official Ollama website.
    *   Run the installer and ensure Ollama is running in the background (it usually appears as a tray icon).
2.  **Pull the Model:**
    *   Open a command prompt or PowerShell window.
    *   Run the command to download the required model:
        ```bash
        ollama pull qwen2:1.5b
        ```

## 3. ArcGIS API for Python Setup

The `arcgis` library is installed in both virtual environments via the `requirements.txt` files.

1.  **Authentication:** The provided code uses an anonymous connection (`GIS()`). For more advanced features or private content, you will need to authenticate.
    *   The simplest way is to create a profile. In your command prompt (with either venv activated), run:
        ```bash
        python -c "from arcgis.gis import GIS; GIS('https://www.arcgis.com', 'your_username', 'your_password').save_credentials()"
        ```
        Replace `your_username` and `your_password` with your ArcGIS Online credentials. The `GIS()` call in the code will then automatically use these saved credentials.

## 4. Running the Application

### Step 4.1: Run the ArcGIS-MCP-Server

1.  Open a new command prompt/PowerShell and activate the server environment:
    ```bash
    cd C:\path\to\arcgis-ai-assistant\arcgis_mcp_server
    ..\venv_server\Scripts\activate
    ```
2.  Run the server:
    ```bash
    uvicorn main:app --host 0.0.0.0 --port 8000
    ```
    Keep this window open and running.

### Step 4.2: Run the Streamlit Client

1.  Open a second command prompt/PowerShell and activate the client environment:
    ```bash
    cd C:\path\to\arcgis-ai-assistant\streamlit_client
    ..\venv_client\Scripts\activate
    ```
2.  Run the Streamlit application:
    ```bash
    streamlit run app.py
    ```
    This will automatically open the web application in your default browser.
_
