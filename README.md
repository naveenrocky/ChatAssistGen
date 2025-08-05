# ChatAssistGen

A Retrieval-Augmented Generation (RAG) Chat Assistant using Azure OpenAI, FastAPI, Streamlit, and ChromaDB.

---

## Features

- **User Authentication** (demo)
- **Department Selection** (Pharmacy, Claims, Retail)
- **Document Upload** (PDF, TXT, CSV, JSON)
- **RAG Pipeline**: Ingest, chunk, embed, and store documents with ChromaDB
- **Semantic Search**: Retrieve relevant chunks using Azure OpenAI embeddings
- **Chat Interface**: Ask questions and get contextual answers using Azure OpenAI chat models

---

## Project Structure
ChatAssistGen/ ├── rag_pipeline/ │ └── rag.py # FastAPI backend (RAG logic) ├── ui/ │ └── app.py # Streamlit frontend ├── requirements.txt # Python dependencies ├── .env.example # Example environment variables └── README.md # This file'


---

## Setup Instructions

### 1. Clone the Repository

git clone <your-repo-url>
cd ChatAssistGen

---

### 2. Create and Activate a Virtual Environment

python3 -m venv venv
source venv/bin/activate

### 3. Install Dependencies
pip install -r requirements.txt

### 4. Configure Environment Variables

Copy .env.example to .env:
cp .env.example .env

Fill in your Azure OpenAI credentials and deployment names in .env.

### 5. Start the Backend (FastAPI)

uvicorn rag_pipeline.rag:app --reload --port 8000

### 6. Start the Frontend (Streamlit)
Open a new terminal, activate your environment, then run:

streamlit run ui/app.py


# Usage
Open the Streamlit URL shown in your terminal (usually http://localhost:8501).
Log in with username: admin and password: admin.
Select a department.
Upload documents (PDF, TXT, CSV, JSON).
Ask questions in the chat window and get contextual answers!


# Notes
Do NOT commit your real .env file. Only share .env.example.
Make sure your Azure OpenAI deployments are correct and active.
For production, implement secure authentication and proper error handling.
If you see SSL/LibreSSL warnings, you can ignore them for development.


# Troubleshooting
Backend connection errors: Ensure FastAPI is running on port 8000.
Embedding/Chat errors: Make sure your deployment names and API versions match your Azure OpenAI resource.
Port already in use: Kill the process using the port or use a different port.


# License
Cognizant Techonology Solutions License

# Authors
Naveen Kumar Radhakrishnan
Vibing Team