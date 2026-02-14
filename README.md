# FreeClaw (The Sovereign Agent) 🦅

**FreeClaw** is a zero-cost, open-source AI agent framework designed to supersede "OpenClaw" by running entirely on free-tier infrastructure while offering powerful multi-modal capabilities.

## 🌟 Core Features

-   **Dual-Lane Architecture**:
    -   **Lane A (DOM)**: Uses `browser-use` for high-speed, accessibility-tree based web automation.
    -   **Lane B (Vision)**: Uses **Ollama (Llava/Moondream)** for pixel-level analysis and visual tasks.
    -   **Lane C (Chat)**: Handles conversational prompts efficiently without spawning browsers.
    -   **Lane D (Client)**: Executes local OS commands (e.g., "Open Notepad") securely.
-   **Zero-Cost "Brain"**: Powered exclusively by **NVIDIA NIM** (Llama 3.1 405B) for reasoning. **No OpenAI/Anthropic/Gemini keys required.**
-   **Host-Side Integration**: Includes a Python client that listens for `Alt+Space` to trigger the agent overlay.
-   **Dockerized**: Fully containerized server ready for easy deployment (ARM64 supported).

## 🚀 Getting Started

### Prerequisites

-   **Docker** & **Docker Compose**
-   **Python 3.11+** (for the client)
-   **NVIDIA NIM API Key** (Free tier available at [build.nvidia.com](https://build.nvidia.com))

### Installation

1.  **Clone the repository:**
    ```bash
    git clone https://github.com/yourusername/freeclaw.git
    cd freeclaw
    ```

2.  **Configure Environment:**
    Copy the `.env.example` (or create `.env`) and add your key:
    ```bash
    NVIDIA_API_KEY=nvapi-...
    OLLAMA_BASE_URL=http://host.docker.internal:11434
    ```

3.  **Start the Server (Brain):**
    ```bash
    # Using Docker (Recommended)
    docker-compose up --build

    # OR Local Python
    cd server
    pip install -r requirements.txt
    python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
    ```

4.  **Start the Client (Nervous System):**
    Open a new terminal:
    ```bash
    cd freeclaw
    python client/main.py
    ```

### Usage

1.  Press **`Alt+Space`** to summon FreeClaw.
2.  Type your command:
    -   *"Go to github.com and search for 'browser-use'"* (DOM Lane)
    -   *"Hi, how are you?"* (Chat Lane)
    -   *"Open Calculator"* (Client Lane)

## 🛠️ Architecture

```mermaid
graph TD
    User((User)) -->|Alt+Space| Client[Client (Python/Pynput)]
    Client -->|HTTP POST| Server[Server (FastAPI)]
    Server -->|Router (NVIDIA NIM)| Brain{Brain Logic}
    
    Brain -->|Web Task| LaneA[Lane A: Browser-Use]
    Brain -->|Visual Task| LaneB[Lane B: Vision (Ollama)]
    Brain -->|Conversation| LaneC[Lane C: Chat]
    Brain -->|OS Command| LaneD[Lane D: Client Execution]
    
    LaneD -->|Shell Command| Client
```

## 📜 License

MIT License. Free to use, modify, and distribute.
