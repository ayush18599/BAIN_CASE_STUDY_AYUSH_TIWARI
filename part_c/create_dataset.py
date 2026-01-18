import json
import os
import pdfplumber
from sklearn.model_selection import train_test_split

PDF_PATH = "../prudential-plc-ar-2022.pdf"

CATEGORIES = {
    "strategy": ["strategy", "priorities", "growth", "objectives", "vision", "mission"],
    "risk": ["risk", "uncertainty", "threat", "mitigation", "exposure", "volatility"],
    "financial": ["profit", "revenue", "earnings", "capital", "solvency", "dividend"],
    "market": ["market", "competition", "industry", "economic", "geopolitical"],
    "esg": ["sustainability", "climate", "environmental", "social", "governance", "carbon"]
}

def classify_chunk(text: str) -> str:
    """Simple rule-based classification for labeling"""
    text_lower = text.lower()
    scores = {}
    for category, keywords in CATEGORIES.items():
        scores[category] = sum(1 for kw in keywords if kw in text_lower)
    
    if max(scores.values()) == 0:
        return "general"
    return max(scores, key=scores.get)

def create_training_dataset():
    """Create labeled dataset from PDF"""
    from langchain_text_splitters import RecursiveCharacterTextSplitter
    
    splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
    
    dataset = []
    with pdfplumber.open(PDF_PATH) as pdf:
        for i, page in enumerate(pdf.pages[:100]):  # First 100 pages
            text = page.extract_text()
            if not text:
                continue
            
            chunks = splitter.split_text(text)
            for chunk in chunks:
                if len(chunk) > 100:
                    label = classify_chunk(chunk)
                    dataset.append({
                        "text": chunk,
                        "label": label,
                        "page": i + 1
                    })
    
    return dataset

def prepare_for_training(dataset):
    
    from collections import Counter
    
    label_counts = Counter(d["label"] for d in dataset)
    print("Label distribution:", dict(label_counts))
    
    train_data, test_data = train_test_split(dataset, test_size=0.2, random_state=42)
    
    with open("train_data.jsonl", "w") as f:
        for item in train_data:
            f.write(json.dumps({
                "messages": [
                    {"role": "system", "content": "Classify the following text into one of: strategy, risk, financial, market, esg, general"},
                    {"role": "user", "content": item["text"]},
                    {"role": "assistant", "content": item["label"]}
                ]
            }) + "\n")
    
    with open("test_data.jsonl", "w") as f:
        for item in test_data:
            f.write(json.dumps({
                "messages": [
                    {"role": "system", "content": "Classify the following text into one of: strategy, risk, financial, market, esg, general"},
                    {"role": "user", "content": item["text"]},
                    {"role": "assistant", "content": item["label"]}
                ]
            }) + "\n")
    
    return len(train_data), len(test_data)

if __name__ == "__main__":
    print("Creating training dataset...")
    dataset = create_training_dataset()
    print(f"Created {len(dataset)} labeled examples")
    
    train_size, test_size = prepare_for_training(dataset)
    print(f"Train: {train_size}, Test: {test_size}")
    print("\nFiles created: train_data.jsonl, test_data.jsonl")
    print("\nTo fine-tune with OpenAI:")
    print("  openai api fine_tunes.create -t train_data.jsonl -v test_data.jsonl -m gpt-3.5-turbo")
