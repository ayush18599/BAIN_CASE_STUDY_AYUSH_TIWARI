"""Test the fine-tuned classifier with real examples"""
import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification

ID_TO_LABEL = {0: "strategy", 1: "risk", 2: "financial", 3: "market", 4: "esg", 5: "general"}

class ClassifierInference:
    def __init__(self, model_path="./finetuned_classifier"):
        self.tokenizer = AutoTokenizer.from_pretrained(model_path)
        self.model = AutoModelForSequenceClassification.from_pretrained(model_path)
        self.model.eval()
    
    def predict(self, text):
        inputs = self.tokenizer(text, return_tensors="pt", truncation=True, max_length=256)
        with torch.no_grad():
            outputs = self.model(**inputs)
            probs = torch.softmax(outputs.logits, dim=-1)
            pred_id = torch.argmax(probs, dim=-1).item()
            confidence = probs[0][pred_id].item()
        
        return ID_TO_LABEL[pred_id], confidence, probs[0].tolist()

def test_examples():
    classifier = ClassifierInference()
    
    test_cases = [
        "Our strategic priorities focus on expanding into Asian markets and digital transformation initiatives.",
        "The company faces significant regulatory risks and market volatility in emerging economies.",
        "Revenue increased by 15% year-over-year, with operating profit margins improving to 22%.",
        "Climate change poses material risks to our investment portfolio and requires immediate action.",
        "Competition in the insurance sector has intensified with new digital-first entrants.",
        "The board approved a dividend of $0.50 per share, reflecting strong capital generation."
    ]
    
    print("="*80)
    print("FINE-TUNED CLASSIFIER TEST RESULTS")
    print("="*80)
    
    for i, text in enumerate(test_cases, 1):
        label, confidence, probs = classifier.predict(text)
        print(f"\n[Test {i}]")
        print(f"Text: {text[:80]}...")
        print(f"Predicted: {label.upper()} (confidence: {confidence:.2%})")
        
        # Show top 3 predictions
        sorted_probs = sorted(enumerate(probs), key=lambda x: x[1], reverse=True)[:3]
        print("Top predictions:")
        for idx, prob in sorted_probs:
            print(f"  - {ID_TO_LABEL[idx]}: {prob:.2%}")

if __name__ == "__main__":
    test_examples()
