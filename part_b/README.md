# Part B: RAG Q&A Chatbot - Prudential PLC 2022 Annual Report

## Overview
A Retrieval-Augmented Generation (RAG) system that answers questions about Prudential PLC's 2022 Annual Report using local LLM (Ollama Llama3.2) and FAISS vector search.

---

## Architecture

### Components
1. **Text Extraction**: `pdfplumber` extracts text with page metadata
2. **Chunking**: Text split into 1000-character chunks with 200-character overlap
3. **Embeddings**: HuggingFace `all-MiniLM-L6-v2` for local vector embeddings
4. **Vector Store**: FAISS for efficient similarity search
5. **LLM**: Ollama Llama3.2:1b for answer generation
6. **Interface**: CLI and Streamlit web UI

### Why Local Models?
- **Privacy**: No data sent to external APIs
- **Cost**: No API usage fees
- **Speed**: Fast inference with small models
- **Reliability**: No rate limits or network dependencies

---

## Setup & Installation

### Prerequisites
1. **Install Ollama**: Download from [ollama.ai](https://ollama.ai)
2. **Pull Llama3.2 model**:
   ```bash
   ollama pull llama3.2:1b
   ```

### Dependencies
```bash
cd part_b
pip install -r requirements.txt
```


---

## Usage

### 1. CLI Interface (Recommended)

#### Interactive Mode
```bash
cd part_b
python rag_chatbot.py
```
- Type questions interactively
- Type 'quit' to exit


#### Demo Mode (Pre-defined Questions)
```bash
python rag_chatbot.py --demo
```
Runs through 8 example questions automatically

#### Rebuild Vector Store
```bash
python rag_chatbot.py --rebuild
```
Re-extracts PDF and rebuilds FAISS index

### 2. Streamlit Web Interface
```bash
cd part_b
streamlit run app.py
```
- Open browser to `http://localhost:8501`
- Click example questions or type custom ones
- Responses are cached to avoid re-processing

---

## Example Questions & Expected Outputs

### 1. Strategy & Priorities
**Q**: "What is Prudential's strategy and key priorities for growth?"
**Expected**: Discussion of Asia focus, digital transformation, ESG integration

### 2. Hong Kong Performance
**Q**: "How did Hong Kong perform in 2022 and what were the challenges?"
**Expected**: COVID-19 impact, 48% NBP decline, regulatory challenges

### 3. Risk Management
**Q**: "What are the main risks facing Prudential according to the report?"
**Expected**: Market risk, regulatory risk, operational risk, climate risk

### 4. CEO Message
**Q**: "What is the CEO's message about the company's performance?"
**Expected**: Resilience narrative, strategic progress, future outlook

### 5. Capital Management
**Q**: "How does Prudential manage its capital and solvency position?"
**Expected**: Solvency II ratios, capital generation, dividend policy

### 6. ESG Approach
**Q**: "What is Prudential's approach to ESG and sustainability?"
**Expected**: Climate commitments, social impact, governance practices

### 7. China Business (CPL)
**Q**: "How did the China business (CPL) perform in 2022?"
**Expected**: 10% NBP growth, Greater Bay Area expansion, regulatory environment

### 8. Distribution Channels
**Q**: "What are Prudential's distribution channels and their performance?"
**Expected**: Agency, bancassurance, digital channels with growth rates

---

## Technical Implementation

### Text Extraction & Chunking
```python
def extract_text_with_metadata(pdf_path):
    """Extract text from PDF with page numbers"""
    documents = []
    with pdfplumber.open(pdf_path) as pdf:
        for page_num, page in enumerate(pdf.pages, 1):
            text = page.extract_text()
            if text and len(text.strip()) > 50:
                documents.append(Document(
                    page_content=text,
                    metadata={"page": page_num, "source": pdf_path}
                ))
    return documents

def create_chunks(documents):
    """Split documents into overlapping chunks"""
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200,
        separators=["\n\n", "\n", ". ", " "]
    )
    return text_splitter.split_documents(documents)
```

### Vector Store Creation
```python
def build_vector_store(chunks):
    """Build FAISS vector store with local embeddings"""
    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )
    vector_store = FAISS.from_documents(chunks, embeddings)
    vector_store.save_local(VECTOR_STORE_PATH)
    return vector_store
```

### Question Answering
```python
def ask(self, question: str) -> dict:
    """Process question using RAG pipeline"""
    # 1. Retrieve relevant documents
    docs = self.retriever.invoke(question)
    context = "\n\n".join(doc.page_content for doc in docs)
    
    # 2. Generate answer with Ollama
    prompt = ChatPromptTemplate.from_template(
        """You are an expert analyst for Prudential PLC's 2022 Annual Report.
        Use the context to answer the question. Be specific and cite page numbers.
        
        Context: {context}
        Question: {question}
        Answer:"""
    )
    
    chain = prompt | self.llm | StrOutputParser()
    answer = chain.invoke({"context": context, "question": question})
    
    return {"question": question, "answer": answer, "sources": sources}
```

---

## Performance & Optimization

### Response Times
- **Vector Search**: ~0.1-0.5 seconds
- **LLM Generation**: ~15-25 seconds (Llama3.2:1b)
- **Total**: ~15-25 seconds per question

### Memory Usage
- **Vector Store**: ~50MB (FAISS index)
- **Model**: ~1.3GB (Llama3.2:1b)
- **Embeddings**: ~90MB (MiniLM-L6-v2)

### Optimization Strategies
1. **Caching**: Streamlit caches responses to avoid re-processing
2. **Small Model**: Llama3.2:1b balances speed vs quality
3. **Local Embeddings**: No API calls for vector generation
4. **Efficient Retrieval**: FAISS provides fast similarity search

---

## File Structure
```
part_b/
├── rag_chatbot.py          # Core RAG implementation
├── app.py                  # Streamlit web interface
├── requirements.txt        # Python dependencies
├── .env                    # Environment variables (optional)
├── vector_store/           # FAISS index (generated)
│   ├── index.faiss
│   └── index.pkl
└── README.md               # This file
```

---

## Troubleshooting

### Common Issues

#### 1. Ollama Not Found
```bash
# Install Ollama first
curl -fsSL https://ollama.ai/install.sh | sh
ollama pull llama3.2:1b
```

#### 2. Slow Response Times
- Use smaller model: `ollama pull llama3.2:1b` (faster than 3b/7b)
- Increase timeout in code if needed
- Consider GPU acceleration for Ollama

#### 3. Memory Issues
- Close other applications
- Use smaller chunk size (500 instead of 1000)
- Reduce retrieval results (k=2 instead of k=3)

#### 4. Vector Store Errors
```bash
# Rebuild vector store
python rag_chatbot.py --rebuild
```



---

## Dependencies
See `requirements.txt` for complete list:
- `langchain` - RAG framework
- `faiss-cpu` - Vector search
- `sentence-transformers` - Local embeddings
- `pdfplumber` - PDF text extraction
- `streamlit` - Web interface
- `ollama` - Local LLM integration

## Notes
- **No API Keys Required**: Fully local implementation
- **Privacy First**: No data sent to external services
- **Extensible**: Easy to swap models or add features
