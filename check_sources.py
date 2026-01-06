from query import EnhancedRAGQuery
from collections import Counter

def check_sources():
    rag = EnhancedRAGQuery()
    rag.initialize_models()
    rag.load_vectorstore()
    
    coll = rag.vectorstore._collection
    res = coll.get()
    
    sources = [m.get('source') for m in res['metadatas']]
    count = Counter(sources)
    print("\nSource File Distribution:")
    for src, cnt in count.items():
        print(f"  {src}: {cnt} chunks")
        
    # Check for specific year presence in content
    years = ["2018-19", "2019-20", "2020-21", "2021-22", "2022-23", "2023-24", "2024-25"]
    year_counts = Counter()
    for doc in res['documents']:
        for yr in years:
            if yr in doc:
                year_counts[yr] += 1
    
    print("\nYear Presence in Chunks:")
    for yr, cnt in year_counts.items():
        print(f"  {yr}: {cnt} chunks")

if __name__ == "__main__":
    check_sources()
