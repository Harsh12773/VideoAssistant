import os
import chromadb
from langchain_chroma import Chroma
from langchain_mistralai import MistralAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document

CHUNKS_COLLECTION = "meeting_chunks_v2"
MEETINGS_COLLECTION = "meetings"

def get_chroma_client():
    return chromadb.HttpClient(
        host=os.getenv("CHROMA_SERVER_HOST", "localhost"),
        port=int(os.getenv("CHROMA_SERVER_PORT", "8000")),
        ssl=os.getenv("CHROMA_SERVER_SSL", "false").lower() == "true",
        headers={"Authorization": f"Bearer {os.getenv('CHROMA_SERVER_AUTH_TOKEN')}"} if os.getenv("CHROMA_SERVER_AUTH_TOKEN") else None
    )

def get_embeddings():
    return MistralAIEmbeddings(
        model="mistral-embed",
        mistral_api_key=os.getenv("MISTRAL_API_KEY")
    )

def build_vector_store(transcript: str, meeting_id: str) -> Chroma:
    print("Building vector store for meeting:", meeting_id)

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50
    )
    chunks = splitter.split_text(transcript)

    docs = [
        Document(page_content=chunk, metadata={"meeting_id": meeting_id, "chunk_index": i})
        for i, chunk in enumerate(chunks)
    ]

    client = get_chroma_client()
    vector_store = Chroma(
        client=client,
        collection_name=CHUNKS_COLLECTION,
        embedding_function=get_embeddings()
    )
    vector_store.add_documents(docs)
    return vector_store

def load_vector_store() -> Chroma:
    client = get_chroma_client()
    return Chroma(
        client=client,
        collection_name=CHUNKS_COLLECTION,
        embedding_function=get_embeddings()
    )

def get_retriever(vector_store: Chroma, meeting_id: str, k: int = 4):
    return vector_store.as_retriever(
        search_type="similarity",
        search_kwargs={
            "k": k,
            "filter": {"meeting_id": meeting_id}
        }
    )