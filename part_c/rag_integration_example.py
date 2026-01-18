from test_classifier import ClassifierInference

def enhance_rag_with_classification():
    
    classifier = ClassifierInference()
    
    # Example: Classify chunks during indexing
    sample_chunks = [
        "Our strategic focus is on digital transformation and market expansion in Asia.",
        "The company maintains a strong capital position with Solvency II ratio of 185%.",
        "Climate-related risks are integrated into our investment decision-making process."
    ]
    
    print("="*80)
    print("RAG INTEGRATION EXAMPLE: Enhanced Chunk Metadata")
    print("="*80)
    
    enhanced_chunks = []
    for i, chunk in enumerate(sample_chunks, 1):
        label, confidence, _ = classifier.predict(chunk)
        
        metadata = {
            "chunk_id": i,
            "category": label,
            "confidence": confidence,
            "text": chunk
        }
        enhanced_chunks.append(metadata)
        
        print(f"\nChunk {i}:")
        print(f"  Text: {chunk[:60]}...")
        print(f"  Category: {label}")
        print(f"  Confidence: {confidence:.2%}")
    
    print("\n" + "="*80)
    print("CATEGORY-FILTERED RETRIEVAL")
    print("="*80)
    
    query_category_map = {
        "What are the company's growth plans?": "strategy",
        "How is the financial performance?": "financial",
        "What ESG initiatives exist?": "esg"
    }
    
    for query, expected_category in query_category_map.items():
        print(f"\nQuery: {query}")
        print(f"Filter by category: {expected_category}")
        
        relevant_chunks = [c for c in enhanced_chunks if c["category"] == expected_category]
        print(f"Retrieved {len(relevant_chunks)} chunks in '{expected_category}' category")
        
        if relevant_chunks:
            print(f"  Top match: {relevant_chunks[0]['text'][:60]}...")

if __name__ == "__main__":
    enhance_rag_with_classification()
