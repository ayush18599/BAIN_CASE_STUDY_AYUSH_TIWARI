import json
import torch
from torch.utils.data import Dataset, DataLoader
from transformers import (
    AutoTokenizer, 
    AutoModelForSequenceClassification,
    TrainingArguments, 
    Trainer
)
from sklearn.metrics import accuracy_score, classification_report
import numpy as np

LABEL_MAP = {"strategy": 0, "risk": 1, "financial": 2, "market": 3, "esg": 4, "general": 5}
ID_TO_LABEL = {v: k for k, v in LABEL_MAP.items()}

class TextDataset(Dataset):
    def __init__(self, file_path, tokenizer, max_length=256):
        self.data = []
        with open(file_path) as f:
            for line in f:
                item = json.loads(line)
                text = item["messages"][1]["content"]
                label = item["messages"][2]["content"]
                self.data.append({"text": text, "label": LABEL_MAP[label]})
        
        self.encodings = tokenizer([d["text"] for d in self.data], 
                                   truncation=True, padding=True, max_length=max_length)
        self.labels = [d["label"] for d in self.data]
    
    def __len__(self):
        return len(self.labels)
    
    def __getitem__(self, idx):
        return {
            "input_ids": torch.tensor(self.encodings["input_ids"][idx]),
            "attention_mask": torch.tensor(self.encodings["attention_mask"][idx]),
            "labels": torch.tensor(self.labels[idx])
        }

def compute_metrics(pred):
    labels = pred.label_ids
    preds = pred.predictions.argmax(-1)
    acc = accuracy_score(labels, preds)
    return {"accuracy": acc}

def train_model():
    tokenizer = AutoTokenizer.from_pretrained("distilbert-base-uncased")
    model = AutoModelForSequenceClassification.from_pretrained(
        "distilbert-base-uncased", 
        num_labels=len(LABEL_MAP)
    )
    
    train_dataset = TextDataset("train_data.jsonl", tokenizer)
    test_dataset = TextDataset("test_data.jsonl", tokenizer)
    
    training_args = TrainingArguments(
        output_dir="./results",
        num_train_epochs=3,
        per_device_train_batch_size=16,
        per_device_eval_batch_size=32,
        warmup_steps=100,
        weight_decay=0.01,
        logging_dir="./logs",
        logging_steps=50,
        eval_strategy="epoch",
        save_strategy="epoch",
        load_best_model_at_end=True,
    )
    
    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=train_dataset,
        eval_dataset=test_dataset,
        compute_metrics=compute_metrics,
    )
    
    print("Starting training...")
    trainer.train()
    
    print("\nEvaluating on test set...")
    results = trainer.evaluate()
    print(f"Test Accuracy: {results['eval_accuracy']:.4f}")
    
    model.save_pretrained("./finetuned_classifier")
    tokenizer.save_pretrained("./finetuned_classifier")
    print("\nModel saved to ./finetuned_classifier")
    
    return trainer, test_dataset

def detailed_evaluation(trainer, test_dataset):
    predictions = trainer.predict(test_dataset)
    preds = predictions.predictions.argmax(-1)
    labels = predictions.label_ids
    
    print("\n" + "="*60)
    print("CLASSIFICATION REPORT")
    print("="*60)
    print(classification_report(labels, preds, target_names=list(LABEL_MAP.keys())))

if __name__ == "__main__":
    trainer, test_dataset = train_model()
    detailed_evaluation(trainer, test_dataset)
