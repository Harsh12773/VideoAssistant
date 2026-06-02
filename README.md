# AI Video & Meeting Assistant

An intelligent, API-driven meeting assistant that extracts transcripts, generates summaries, identifies decisions, and enables natural language Q&A (RAG) with video and audio files.

---

## 🛠️ Credits & Attribution

* **Core Architecture, Database, & API Integrations**: Developed by **Harsh** (Database migration, remote Chroma DB HttpClient architecture, Mistral AI embedding/retrieval integration, Sarvam AI audio processing pipeline, and server performance optimization).
* **Frontend UI**: Developed externally (Streamlit layout and CSS interface).

---

## ✨ Features

* **API-Based Transcription**: Fast English and Hinglish transcription via the remote **Sarvam AI Translation API**, avoiding heavy local machine learning downloads.
* **Semantic Search & RAG**: Interactive chat with meeting transcripts using **Mistral AI Embeddings** (`mistral-embed`) and LLM (`mistral-small-latest`).
* **Centralized Vector Store & Database**: Utilizes a centralized remote **Chroma DB HTTP Server** to store both vector embeddings (partitioned by meeting session) and structured meeting records.
* **Historic Meeting Index**: A sidebar displaying past meeting analyses loaded from Chroma, allowing users to browse reports and chat with previous meetings instantly without re-processing.
* **File Upload Fallback**: A local file uploader UI to bypass YouTube bot detection/IP blocks on cloud-hosted environments.

---

## 🚀 Getting Started

### 📋 Prerequisites

1. **Python 3.12+**
2. **FFmpeg** (installed and added to your system path)
3. API Keys for **Mistral AI** and **Sarvam AI**
4. A running **Chroma DB Server** (local Docker instance or cloud-hosted)

### ⚙️ Environment Configuration

Create a `.env` file in the root directory:

```ini
# API Keys
MISTRAL_API_KEY=your_mistral_api_key
SARVAM_API_KEY=your_sarvam_api_key

# Chroma Server Connection
CHROMA_SERVER_HOST=localhost
CHROMA_SERVER_PORT=8000
CHROMA_SERVER_SSL=false
CHROMA_SERVER_AUTH_TOKEN=
```

### 💻 Installation & Setup

1. **Clone the repository** and navigate to the project root.
2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
3. **Start the application**:
   ```bash
   python -m streamlit run app.py
   ```

---

## 🏗️ Architecture & Pipeline Flow

```mermaid
graph TD
    A[Video/Audio Input] -->|File Upload / YouTube| B(Audio Chunking & Conversion)
    B -->|WAV Chunks| C[Sarvam AI STT API]
    C -->|English Transcripts| D{Core Pipeline}
    D -->|Text Analysis| E[Mistral LLM Summarizer]
    D -->|Mistral Embeddings| F[Chroma DB HTTP Server]
    E -->|Summary & Actions| G[Meetings Metadata Collection]
    F -->|Vector Chunks| H[Chunks Collection v2]
    G -->|Sidebar History UI| I[Client Interface]
    H -->|RAG Question Answering| I
```
