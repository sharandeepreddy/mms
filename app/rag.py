import os
import shutil
from typing import List, Optional

from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.documents import Document

# ===========================
#          CONFIG
# ===========================

CHROMA_PATH = "chroma_db"
EMBEDDING_MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
GROQ_MODEL_NAME = "llama-3.3-70b-versatile"  # Updated model

class RAGEngine:
    def __init__(self):
        self.embedding_function = HuggingFaceEmbeddings(model_name=EMBEDDING_MODEL_NAME)
        self.vector_store = Chroma(
            persist_directory=CHROMA_PATH,
            embedding_function=self.embedding_function,
        )
        
        # Initialize Groq LLM
        # Ensure GROQ_API_KEY is set in environment variables
        api_key = os.environ.get("GROQ_API_KEY")
        if not api_key:
            print("[WARNING] GROQ_API_KEY not found in environment variables. RAG will fail if queried.")
            self.llm = None
        else:
            self.llm = ChatGroq(
                groq_api_key=api_key,
                model_name=GROQ_MODEL_NAME
            )

    def ingest_pdf(self, file_path: str) -> int:
        """
        Ingest a PDF file: load, split, and add to Vector DB.
        Returns the number of chunks added.
        """
        loader = PyPDFLoader(file_path)
        documents = loader.load()

        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=2000,  # Increased from 1000
            chunk_overlap=400,  # Increased from 200
            add_start_index=True,
        )
        chunks = text_splitter.split_documents(documents)

        # Add to Chroma
        self.vector_store.add_documents(chunks)
        
        return len(chunks)

    def query(self, query_text: str) -> str:
        """
        Query the RAG system.
        """
        if not self.llm:
            return "Error: GROQ_API_KEY not set. Cannot perform RAG query."

        retriever = self.vector_store.as_retriever(search_kwargs={"k": 10})  # Increased from 5
        
        # Retrieve relevant documents
        docs = retriever.invoke(query_text)
        
        # Format context from documents with better structure
        context_parts = []
        for idx, doc in enumerate(docs, 1):
            context_parts.append(f"[Document {idx}]\n{doc.page_content}\n")
        
        context = "\n".join(context_parts)
        
        # Create improved prompt
        system_prompt = (
            "You are a technical assistant specializing in rotating machinery maintenance and fault diagnosis. "
            "Use the provided context documents to answer the user's question accurately and comprehensively. "
            "If the context contains relevant information, provide a detailed answer with specific details like costs, procedures, or specifications. "
            "If the information is not in the context, clearly state that. "
            "Be specific and cite relevant details from the documents."
        )
        
        messages = [
            ("system", system_prompt),
            ("system", f"Context Documents:\n\n{context}"),
            ("human", query_text),
        ]
        
        prompt = ChatPromptTemplate.from_messages(messages)
        chain = prompt | self.llm
        
        response = chain.invoke({})
        return response.content

    def clear_database(self):
        """
        Clear the vector database.
        """
        if os.path.exists(CHROMA_PATH):
            shutil.rmtree(CHROMA_PATH)
        # Re-initialize
        self.vector_store = Chroma(
            persist_directory=CHROMA_PATH,
            embedding_function=self.embedding_function,
        )
