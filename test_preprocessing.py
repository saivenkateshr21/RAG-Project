from query import EnhancedRAGQuery

def test_queries():
    rag = EnhancedRAGQuery()
    queries = [
        "How many students in TCS for CSE?",
        "Show me all students placed in Wipro in 2021",
        "How many placed in TCS Digital in IT department?",
        "Students in Accenture from MBA last year",
        "How many people were recruited by Amazon in 2022?"
    ]
    
    for q in queries:
        info = rag.query_preprocessing(q)
        print(f"Query: {q}")
        print(f"  Companies: {info['companies']}")
        print(f"  Depts:     {info['departments']}")
        print(f"  Years:     {info['years']}")
        print("-" * 30)

if __name__ == "__main__":
    test_queries()
