"""Compare fine-tuned model vs baseline on test set"""
import json
import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification, pipeline
from sklearn.metrics import accuracy_score, confusion_matrix
import numpy as np

LABEL_MAP = {"strategy": 0, "risk": 1, "financial": 2, "market": 3, "esg": 4, "general": 5}
ID_TO_LABEL = {v: k for k, v in LABEL_MAP.items()}

def load_test_data():
    texts, labels = [], []
    with open("test_data.jsonl") as f:
        for line in f:
            item = json.loads(line)
            texts.append(item["messages"][1]["content"])
            labels.append(LABEL_MAP[item["messages"][2]["content"]])
    return texts, labels

def evaluate_finetuned(texts, true_labels):
    tokenizer = AutoTokenizer.from_pretrained("./finetuned_classifier")
    model = AutoModelForSequenceClassification.from_pretrained("./finetuned_classifier")
    model.eval()
    
    predictions = []
    for text in texts:
        inputs = tokenizer(text, return_tensors="pt", truncation=True, max_length=256)
        with torch.no_grad():
            outputs = model(**inputs)
            pred = torch.argmax(outputs.logits, dim=-1).item()
            predictions.append(pred)
    
    return predictions

def evaluate_baseline(texts, true_labels):
    """Zero-shot classification with base model"""
    classifier = pipeline("zero-shot-classification", model="facebook/bart-large-mnli")
    candidate_labels = list(LABEL_MAP.keys())
    
    predictions = []
    for text in texts[:100]:  # Sample for speed
        result = classifier(text[:512], candidate_labels)
        pred_label = result["labels"][0]
        predictions.append(LABEL_MAP[pred_label])
    
    return predictions, true_labels[:100]

def print_comparison():
    print("Loading test data...")
    texts, true_labels = load_test_data()
    
    print(f"\nEvaluating fine-tuned model on {len(texts)} examples...")
    ft_predictions = evaluate_finetuned(texts, true_labels)
    ft_accuracy = accuracy_score(true_labels, ft_predictions)
    
    print("\nEvaluating baseline (zero-shot) on 100 examples...")
    baseline_preds, baseline_labels = evaluate_baseline(texts, true_labels)
    baseline_accuracy = accuracy_score(baseline_labels, baseline_preds)
    
    print("\n" + "="*60)
    print("COMPARISON RESULTS")
    print("="*60)
    print(f"Fine-tuned Model Accuracy: {ft_accuracy:.2%}")
    print(f"Baseline (Zero-shot) Accuracy: {baseline_accuracy:.2%}")
    print(f"Improvement: {(ft_accuracy - baseline_accuracy):.2%}")
    
    # Confusion matrix for fine-tuned
    cm = confusion_matrix(true_labels, ft_predictions)
    print("\nConfusion Matrix (Fine-tuned):")
    print("Rows=True, Cols=Predicted")
    print(f"{'':12}", end="")
    for label in LABEL_MAP.keys():
        print(f"{label[:8]:>8}", end="")
    print()
    for i, label in enumerate(LABEL_MAP.keys()):
        print(f"{label[:12]:12}", end="")
        for j in range(len(LABEL_MAP)):
            print(f"{cm[i][j]:8}", end="")
        print()

if __name__ == "__main__":
    print_comparison()
