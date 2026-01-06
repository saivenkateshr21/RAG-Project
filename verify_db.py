from query import EnhancedRAGQuery
import os

def verify():
    rag = EnhancedRAGQuery()
    rag.initialize_models()
    rag.load_vectorstore()
    
    # Check total count
    coll = rag.vectorstore._collection
    count = coll.count()
    print(f"Total chunks in DB: {count}")
    
    # Sample some data
    res = coll.peek(5)
    print("\nSample Chunks:")
    for doc in res['documents']:
        print("-" * 20)
        print(doc[:200] + "...")
        
    # Search specifically for years
    for yr in ["2018-19", "2019-20", "2020-21"]:
        print(f"\nSearching for: {yr}")
        # Bypass RAG preprocessing for raw check
        results = rag.vectorstore.similarity_search_with_score(yr, k=10)
        print(f"Retrieved {len(results)} docs.")
        for i, (doc, score) in enumerate(results):
            print(f"  Result {i+1} [Score: {score:.4f}]: {doc.page_content[:100]}...")

if __name__ == "__main__":
    verify()
