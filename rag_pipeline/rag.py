import os
from fastapi import FastAPI, UploadFile, File
from pydantic import BaseModel
from dotenv import load_dotenv

# Import Azure OpenAI and Chroma vector store integrations
from langchain_openai import AzureOpenAIEmbeddings, AzureChatOpenAI
from langchain_chroma import Chroma
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import PyPDFLoader, TextLoader, CSVLoader, JSONLoader

# Load environment variables from .env file for secure credential management
load_dotenv()

# Initialize FastAPI app
app = FastAPI()

# Define the request schema for chat queries
class QueryRequest(BaseModel):
    question: str
    chat_history: list = []

# Path to persist Chroma vector database
CHROMA_PATH = "chroma_db"

# Initialize Azure OpenAI Embeddings for document vectorization
EMBEDDINGS = AzureOpenAIEmbeddings(
    azure_deployment=os.getenv("AZURE_OPENAI_EMBEDDING_DEPLOYMENT_NAME"),  # Embedding deployment name
    api_key=os.getenv("AZURE_OPENAI_EMBEDDING_API_KEY"),                   # Embedding API key
    azure_endpoint=os.getenv("AZURE_OPENAI_EMBEDDING_ENDPOINT"),           # Embedding endpoint
    api_version=os.getenv("AZURE_OPENAI_EMBEDDING_API_VERSION"),           # Embedding API version
    openai_api_type="azure",                                               # API type
    chunk_size=1000                                                        # Chunk size for batching
)

# Initialize Chroma vector store with the embedding function
VECTORSTORE = Chroma(persist_directory=CHROMA_PATH, embedding_function=EMBEDDINGS)

def ingest_document(file_path):
    """
    Ingests and processes a document for semantic search.
    Supports PDF, TXT, CSV, and JSON formats.
    Splits documents into manageable chunks and adds them to the vector store.
    """
    ext = file_path.split('.')[-1].lower()
    # Select appropriate loader based on file extension
    if ext == "pdf":
        loader = PyPDFLoader(file_path)
    elif ext == "txt":
        loader = TextLoader(file_path)
    elif ext == "csv":
        loader = CSVLoader(file_path)
    elif ext == "json":
        loader = JSONLoader(file_path)
    else:
        raise ValueError("Unsupported file type")
    # Load and split document into chunks for embedding
    docs = loader.load()
    splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
    chunks = splitter.split_documents(docs)
    # Add document chunks to the vector store
    VECTORSTORE.add_documents(chunks)

@app.post("/upload")
async def upload(file: UploadFile = File(...)):
    """
    Endpoint to upload and ingest documents.
    Saves the uploaded file and processes it for semantic search.
    """
    file_path = f"uploads/{file.filename}"
    os.makedirs("uploads", exist_ok=True)
    with open(file_path, "wb") as f:
        f.write(await file.read())
    ingest_document(file_path)
    return {"status": "uploaded"}

@app.post("/query")
async def query(request: QueryRequest):
    """
    Endpoint to handle chat queries.
    Retrieves relevant document chunks using semantic search and generates a contextual answer using Azure OpenAI.
    """
    try:
        query = request.question
        # Retrieve top 4 relevant document chunks from the vector store
        docs = VECTORSTORE.similarity_search(query, k=4)
        context = "\n".join([d.page_content for d in docs])
        # Initialize Azure OpenAI chat model for answer generation
        llm = AzureChatOpenAI(
            azure_deployment=os.getenv("AZURE_OPENAI_DEPLOYMENT_NAME"),    # Chat deployment name
            api_key=os.getenv("AZURE_OPENAI_API_KEY"),                     # Chat API key
            azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),             # Chat endpoint
            api_version=os.getenv("AZURE_OPENAI_API_VERSION"),             # Chat API version
            openai_api_type="azure"                                        # API type
        )
        # Construct prompt with context and user question
        prompt = f"Context:\n{context}\n\nQuestion: {query}\nAnswer:"
        # Generate answer using the chat model
        answer = llm.invoke(prompt)
        # Return the answer in a consistent JSON format
        return {"answer": answer.content if hasattr(answer, "content") else str(answer)}
    except Exception as e:
        # Return error message in case of failure
        return {"answer": f"Error: {str(e)}"}