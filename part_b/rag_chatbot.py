import os
from typing import List
import time
from datetime import datetime, timedelta
import pdfplumber
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_ollama import OllamaLLM
from langchain_community.vectorstores import FAISS
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

PDF_PATH = "../prudential-plc-ar-2022.pdf"
VECTOR_STORE_PATH = "vector_store"

def extract_text_with_metadata(pdf_path: str) -> List[dict]:
    documents = []
    with pdfplumber.open(pdf_path) as pdf:
        for i, page in enumerate(pdf.pages):
            text = page.extract_text()
            if text and len(text.strip()) > 100:
                documents.append({"content": text, "metadata": {"page": i + 1}})

    return documents

def create_chunks(documents: List[dict]) -> List[dict]:
    splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    chunks = []
    for doc in documents:
        for split in splitter.split_text(doc["content"]):
            chunks.append({"content": split, "metadata": doc["metadata"]})
    return chunks

def get_embeddings():
    return HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

def build_vector_store(chunks: List[dict]):
    embeddings = get_embeddings()
    texts = [c["content"] for c in chunks]
    metadatas = [c["metadata"] for c in chunks]
    vector_store = FAISS.from_texts(texts, embeddings, metadatas=metadatas)
    vector_store.save_local(VECTOR_STORE_PATH)
    return vector_store

def load_vector_store():
    embeddings = get_embeddings()
    return FAISS.load_local(VECTOR_STORE_PATH, embeddings, allow_dangerous_deserialization=True)

class PrudentialQA:
    def __init__(self):
        self.vector_store = None
        self.retriever = None
        self.llm = None
    
    def initialize(self, rebuild=False):
        if rebuild or not os.path.exists(VECTOR_STORE_PATH):
            print("Extracting text from PDF...")
            documents = extract_text_with_metadata(PDF_PATH)
            print(f"Extracted {len(documents)} pages")
            
            print("Creating chunks...")
            chunks = create_chunks(documents)
            print(f"Created {len(chunks)} chunks")
            
            print("Building vector store (using local embeddings)...")
            self.vector_store = build_vector_store(chunks)
        else:
            print("Loading existing vector store...")
            self.vector_store = load_vector_store()
        
        self.retriever = self.vector_store.as_retriever(search_kwargs={"k": 3})
        
        self.llm = OllamaLLM(
            model="llama3.2:1b",  
            temperature=0,
            timeout=120
        )
        print("QA system ready with local Ollama Llama3.2!")
    
    def ask(self, question: str) -> dict:
        """Ask a question using Ollama"""
        print(f"Processing question: {question}")
        
        print("Retrieving relevant documents...")
        docs = self.retriever.invoke(question)
        context = "\n\n".join(doc.page_content for doc in docs)
        sources = list(set(f"Page {doc.metadata.get('page', 'N/A')}" for doc in docs))        
        prompt = ChatPromptTemplate.from_template(
            """You are an expert analyst for Prudential PLC's 2022 Annual Report.
Use the context to answer the question. Be specific and cite page numbers when possible.

Context: {context}

Question: {question}

Answer:"""
        )
        
        chain = prompt | self.llm | StrOutputParser()
        
        try:
            print("Sending question to LLM... (this may take 15-20 seconds)")
            start_time = time.time()
            answer = chain.invoke({"context": context, "question": question})
            end_time = time.time()
            print(f"LLM responded in {end_time - start_time:.2f} seconds")
            
            return {"question": question, "answer": answer, "sources": sources}
        except Exception as e:
            print(f"Error occurred: {str(e)}")
            return {
                "question": question,
                "answer": f"Error: {str(e)}",
                "sources": sources
            }

EXAMPLE_QUESTIONS = [
    "What is Prudential's strategy and key priorities for growth?",
    "How did Hong Kong perform in 2022 and what were the challenges?",
    "What are the main risks facing Prudential according to the report?",
    "What is the CEO's message about the company's performance?",
    "How does Prudential manage its capital and solvency position?",
    "What is Prudential's approach to ESG and sustainability?",
    "How did the China business (CPL) perform in 2022?",
    "What are Prudential's distribution channels and their performance?"
]

if __name__ == "__main__":
    import sys
    
    qa = PrudentialQA()
    qa.initialize(rebuild="--rebuild" in sys.argv)
    
    if "--demo" in sys.argv:
        print("\n" + "="*80 + "\nDEMO: Running example questions\n" + "="*80)
        for i, q in enumerate(EXAMPLE_QUESTIONS[:3], 1):
            print(f"\n[{i}/3] Q: {q}")
            result = qa.ask(q)
            print(f"A: {result['answer'][:500]}...")
            print(f"Sources: {', '.join(result['sources'])}")
    else:
        print("\n" + "="*80)
        print("Prudential 2022 Annual Report Q&A System (Ollama Llama2)")
        print("Type 'quit' to exit, 'examples' to see sample questions")
        print("="*80)
        
        while True:
            question = input("\nYour question: ").strip()
            if question.lower() == 'quit': break
            if question.lower() == 'examples':
                for i, q in enumerate(EXAMPLE_QUESTIONS, 1): print(f"  {i}. {q}")
                continue
            if not question: continue
            
            result = qa.ask(question)
            print(f"\nAnswer: {result['answer']}")
            print(f"\nSources: {', '.join(result['sources'])}")