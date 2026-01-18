# Prudential PLC 2022 Annual Report - Case Study Solution

## Overview
This solution provides a comprehensive analysis of Prudential PLC's 2022 Annual Report through:
- **ETL Pipeline**: Extracts and structures financial tables from PDF
- **Data Insights**: Generates 5 data-backed insights with visualizations  
- **RAG Chatbot**: Q&A system using local LLM (Ollama) and vector search
- **Fine-tuning**: Optional text classification model for enhanced retrieval

**Key Features**: Fully local implementation, no API dependencies, production-ready code

---

## Project Structure
```
solution/
├── part_a/                    # ETL & Insights
│   ├── csv_outputs/           # 5 extracted financial tables (CSV)
│   ├── visualizations/        # 5 insight charts (PNG)
│   ├── extract_tables.py      # Table extraction script
│   ├── generate_insights.py   # Manual insights + visualizations
│   ├── automated_insights.py  # BONUS: LLM-generated insights
│   ├── insights_summary.txt   # Written insights
│   ├── automated_insights.txt # LLM insights output
│   └── README.md              # Part A documentation
├── part_b/                    # RAG Q&A Chatbot
│   ├── rag_chatbot.py         # Core RAG implementation
│   ├── app.py                 # Streamlit web interface
│   ├── vector_store/          # FAISS index (auto-generated)
│   ├── requirements.txt       # Part B dependencies
│   └── README.md              # Part B documentation
├── part_c/                    # Fine-tuning (Optional)
│   ├── create_dataset.py      # Dataset creation from PDF
│   ├── finetune_classifier.py # DistilBERT training script
│   ├── compare_models.py
    ├── requirements.txt       # Part C dependencies
│   └── test_classifier.py     # Test the classification model
│   ├── rag_integration_example.py # Integration with RAG
│   ├── train_data.jsonl       # Training data (~2,700 samples)
│   ├── test_data.jsonl        # Test data (~680 samples)
│   ├── finetuned_classifier/  # Saved model (post-training)
│   ├── results/               # Evaluation outputs
│   ├── requirements.txt       # Part C dependencies
│   └── README.md              # Part C documentation
├── venv/                      # Python virtual environment
├── requirements.txt           # Main project dependencies
├── prudential-plc-ar-2022.pdf # Source PDF document
└── README.md                  # This file
```

---

## Quick Start

### 1. Environment Setup
```bash
cd solution
source venv/bin/activate  # or `venv\Scripts\activate` on Windows
pip install -r requirements.txt
```

### 2. For RAG Chatbot (Part B)
```bash
# Install Ollama (one-time setup)
curl -fsSL https://ollama.ai/install.sh | sh
ollama pull llama3.2:1b

# Run chatbot
cd part_b
python rag_chatbot.py --demo  # Demo mode with example questions
# OR
streamlit run app.py          # Web interface
```

### 3. For ETL & Insights (Part A)
```bash
cd part_a
python extract_tables.py     # Extract 5 CSV tables
python generate_insights.py  # Generate 5 insights + charts
```

### 4. For Fine-tuning (Part C - Optional)
```bash
cd part_c
python create_dataset.py     # Create training data
python finetune_classifier.py # Train DistilBERT model
python compare_models.py     # Evaluate performance
```

## Part A: ETL & Insights

### Use Case 1: Data Extraction ✅
Extracted **5 comprehensive financial tables** with quantitative data:
1. **Segment Performance** - APE sales, NBP, and margins by geographic segment (6 rows)
2. **Key Financial Metrics** - NBP, Operating Profit, Revenue, Embedded Value (5 metrics)
3. **Capital Position** - Solvency ratio, capital surplus, capital generation (3 metrics)
4. **Distribution Channels** - Channel-wise APE, growth rates, and NBP margins (3 channels)
5. **Geographic Breakdown** - Regional revenue with YoY changes (6 regions)

**Data Quality**: All tables contain quantitative metrics, standardized formats, cleaned OCR artifacts

Run extraction:
```bash
cd part_a && python3 extract_tables.py
```

### Use Case 2: Insights ✅
Generated **5 data-backed insights** with professional visualizations:

1. **China Growth vs Hong Kong Decline** - CPL +10% NBP, HK -48% due to Covid
2. **Bancassurance Leadership** - 9.1% growth, outpacing agency (2.4%) and digital (3.4%)
3. **Geographic Resilience** - SE Asia (+5.7% to +7.1%) offset HK decline (-14.3%)
4. **Volume vs Margin Trade-off** - Singapore balances 65% margin with 7% growth
5. **Operating Profit Resilience** - +8% despite NBP decline, cost discipline key

Run insights generation:
```bash
cd part_a && python3 generate_insights.py
```

### BONUS: Automated Insight Generation ✅
Uses **Ollama** to automatically analyze tables and generate insights:
```bash
cd part_a && python3 automated_insights.py
```

**Documentation**: See `part_a/README.md` for detailed methodology and approach

### Use Case 2: Insights ✅
Generated **5 data-backed insights** with professional visualizations:

1. **China Growth vs Hong Kong Decline** - CPL +10% NBP, HK -48% due to Covid
2. **Bancassurance Leadership** - 9.1% growth, outpacing agency (2.4%) and digital (3.4%)
3. **Geographic Resilience** - SE Asia (+5.7% to +7.1%) offset HK decline (-14.3%)
4. **Volume vs Margin Trade-off** - Singapore balances 65% margin with 7% growth
5. **Operating Profit Resilience** - +8% despite NBP decline, cost discipline key

Run insights generation:
```bash
cd part_a && python3 generate_insights.py
```

### BONUS: Automated Insight Generation ✅
Uses **Ollama** to automatically analyze tables and generate insights:
```bash
cd part_a && python3 automated_insights.py
```

**Documentation**: See `part_a/README.md` for detailed methodology and approach

## Part B: RAG Q&A Chatbot

### Features
- PDF text extraction with page metadata
- Chunking with 1000 char chunks, 200 overlap
- FAISS vector store for retrieval
- Ollama Llama3.2:1b for answer generation
- CLI and Streamlit interfaces

### Run CLI:
```bash
cd part_b
python rag_chatbot.py              # Interactive mode
python rag_chatbot.py --demo       # Run example questions
python rag_chatbot.py --rebuild    # Rebuild vector store
```

### Run Streamlit:
```bash
cd part_b
streamlit run app.py
```

### Example Questions:
1. What is Prudential's strategy and key priorities for growth?
2. How did Hong Kong perform in 2022 and what were the challenges?
3. What are the main risks facing Prudential according to the report?
4. What is the CEO's message about the company's performance?
5. How does Prudential manage its capital and solvency position?
6. What is Prudential's approach to ESG and sustainability?
7. How did the China business (CPL) perform in 2022?
8. What are Prudential's distribution channels and their performance?

## Part C: Fine-Tuning (Optional)

### Approach
Created a text classification dataset to categorize report sections into:
- Strategy, Risk, Financial, Market, ESG, General

### Create Dataset:
```bash
cd part_c && python create_dataset.py
```

### Fine-tune DistilBERT:
```bash
cd part_c
python finetune_classifier.py  # Train model
python compare_models.py       # Evaluate vs baseline
```

---



## Dependencies
```bash
# Core data processing
pandas==2.1.4
numpy==1.24.3
pdfplumber==0.10.3

# Visualization
matplotlib==3.8.2
seaborn==0.13.0

# Machine Learning
scikit-learn==1.3.2
transformers==4.36.2
torch==2.1.2

# RAG & Vector Search
langchain==0.1.0
faiss-cpu==1.7.4
sentence-transformers==2.2.2
ollama==0.1.7

# Web Interface
streamlit==1.29.0


```

---

## Notes
- **No API Keys Required**: All parts use local Ollama LLM
- **Extensible**: Easy to swap models or add new features
- **Privacy First**: Local processing ensures data security
