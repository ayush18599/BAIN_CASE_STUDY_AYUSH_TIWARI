# Part C: Fine-tuning a Text Classification Model

## Overview
Fine-tuned a DistilBERT model to classify sections of Prudential annual reports into 6 categories: strategy, risk, financial, market, esg, and general.

## Dataset
- **Source**: Prudential PLC Annual Report 2022
- **Training samples**: ~2,700 labeled text chunks
- **Test samples**: ~680 labeled text chunks
- **Categories**: 6 (strategy, risk, financial, market, esg, general)

## Implementation

### 1. Dataset Creation
```bash
python create_dataset.py
```
Creates `train_data.jsonl` and `test_data.jsonl` with labeled chunks from the PDF.

### 2. Fine-tuning
```bash
pip install transformers torch scikit-learn
python finetune_classifier.py
```
- Model: DistilBERT (66M parameters)
- Training: 3 epochs, batch size 16
- Optimizer: AdamW with warmup
- Output: `./finetuned_classifier/`

### 3. Testing
```bash
python test_classifier.py
```
Tests the model on sample texts with confidence scores.

### 4. Evaluation
```bash
python compare_models.py
```
Compares fine-tuned model vs zero-shot baseline.

## Expected Results
- Fine-tuned accuracy: ~85-90%
- Baseline (zero-shot): ~60-70%
- Improvement: ~20-25 percentage points

## Integration with RAG
Use the classifier to:
1. Pre-classify chunks during indexing
2. Filter retrieval by category
3. Improve context relevance for queries

Example:
```python
from test_classifier import ClassifierInference

classifier = ClassifierInference()
label, confidence, _ = classifier.predict(chunk_text)

# Add to metadata during indexing
metadata = {"category": label, "confidence": confidence}
```

## Files
- `create_dataset.py` - Dataset preparation
- `finetune_classifier.py` - Training script
- `test_classifier.py` - Inference testing
- `compare_models.py` - Baseline comparison
- `train_data.jsonl` - Training data
- `test_data.jsonl` - Test data
- `finetuned_classifier/` - Saved model (created after training)
