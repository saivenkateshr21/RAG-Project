import argparse
import re
from typing import List, Dict, Any
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma
from sentence_transformers import CrossEncoder
import numpy as np

# Configuration
DB_DIR = "chroma_db"

class EnhancedRAGQuery:
    def __init__(self):
        self.embeddings = None
        self.vectorstore = None
        self.reranker = None
        
    def initialize_models(self):
        """Initialize embedding model and optional reranker"""
        print("Initializing embeddings model...")
        # Consider using a better embedding model
        self.embeddings = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-mpnet-base-v2",  # Better than MiniLM
            model_kwargs={'device': 'cpu'},
            encode_kwargs={'normalize_embeddings': True}
        )
        
        # Optional: Initialize a reranker for better precision
        try:
            print("Initializing reranker...")
            self.reranker = CrossEncoder('cross-encoder/ms-marco-MiniLM-L-6-v2')
        except:
            print("Reranker not available, using basic similarity search")
            self.reranker = None
            
    def load_vectorstore(self):
        """Load the Chroma vector database"""
        print(f"Loading Chroma database from {DB_DIR}...")
        self.vectorstore = Chroma(
            persist_directory=DB_DIR, 
            embedding_function=self.embeddings
        )
    
    def query_preprocessing(self, query: str) -> Dict[str, Any]:
        """Preprocess and analyze the query with entity extraction"""
        query_lower = query.strip().lower()
        
        # Robust year extraction (2018-19, 2018-2019, 2018)
        years_found = re.findall(r'\b(20\d{2}-\d{2,4}|20\d{2})\b', query_lower)
        
        # Word tokenization that preserves hyphens for years if needed, 
        # but let's stick to standard and handle years separately
        words = re.findall(r'\b\w+\b', query_lower)
        
        stop_words = {
            "how", "many", "much", "what", "when", "where", "who", "why",
            "the", "a", "an", "in", "on", "at", "for", "to", "of", "and",
            "or", "but", "is", "are", "was", "were", "be", "been", "being",
            "have", "has", "had", "do", "does", "did", "will", "would",
            "can", "could", "should", "might", "may", "must", "got", "selected",
            "placed", "department", "year", "students", "total", "placements",
            "results", "selections", "list", "show", "from", "branch", "count",
            "number", "find", "get", "give", "me", "all", "records", "people",
            "recruited", "hired", "search", "data", "info", "information",
            "placement", "last", "next", "this", "previous", "current", "by",
            "student", "recruits", "companies", "company", "employer"
        }
        
        # Department mapping for aliases (expanded for precision)
        dept_mapping = {
            'it': 'it', 'information': 'it',
            'cse': 'cse', 'cs': 'cse', 'computer': 'cse',
            'eee': 'eee', 'electrical': 'eee',
            'ece': 'ece', 'electronics': 'ece',
            'mech': 'mech', 'mechanical': 'mech',
            'civil': 'civil',
            'mba': 'mba', 'management': 'mba'
        }
        
        found_depts = []
        for word in words:
            if word in dept_mapping:
                found_depts.append(dept_mapping[word])
        found_depts = list(set(found_depts))
        
        # Extract company/other key terms (refined to avoid year fragments)
        dept_keywords = set(dept_mapping.keys())
        company_terms = []
        for w in words:
            if w in stop_words or w in dept_keywords:
                continue
            # Skip if word is a year or part of a detected year range
            if any(w in y for y in years_found):
                continue
            if w.isdigit():
                continue
            if len(w) > 2:
                company_terms.append(w)
        
        # Detect question type
        question_type = "general"
        if any(word in query_lower for word in ["how many", "count", "number of", "total"]):
            question_type = "count"
        
        info = {
            "original": query,
            "key_terms": found_depts + company_terms + years_found,
            "departments": found_depts,
            "companies": company_terms,
            "years": years_found,
            "question_type": question_type
        }
        print(f"DEBUG: Query Analysis: Departments={found_depts}, Companies={company_terms}, Years={years_found}")
        return info
    
    def retrieve_documents(self, query: str, k: int = 100) -> List[Dict]:
        """Retrieve documents using hybrid (Vector + Keyword) strategy for high recall"""
        print(f"Searching for: {query}")
        query_info = self.query_preprocessing(query)
        
        # Strategy 1: Basic similarity search
        basic_results = self.vectorstore.similarity_search(query, k=k)
        
        # Strategy 2: Search with score threshold
        results_with_score = self.vectorstore.similarity_search_with_score(query, k=k*2)
        threshold = 1.0 
        filtered_results = [doc for doc, score in results_with_score if score <= threshold]
        
        # Strategy 3: Keyword-based high-recall (Crucial for specific years/depts)
        keyword_results = []
        if query_info["departments"] or query_info["years"]:
            all_data = self.vectorstore.get()
            all_chunks = all_data["documents"]
            all_metadatas = all_data["metadatas"]
            
            from langchain_core.documents import Document
            for i, content in enumerate(all_chunks):
                content_lower = content.lower()
                # Check for department and year in the chunk content
                dept_match = not query_info["departments"] or any(d in content_lower for d in query_info["departments"])
                year_match = not query_info["years"] or any(y in content_lower for y in query_info["years"])
                
                if dept_match and year_match:
                    keyword_results.append(Document(page_content=content, metadata=all_metadatas[i]))
                
                if len(keyword_results) > 200: 
                    break
        
        # Combine results from different strategies
        all_docs = list(basic_results) + list(filtered_results) + list(keyword_results)
        
        # Remove duplicates while preserving Document objects if possible
        seen_content = set()
        unique_docs = []
        for doc in all_docs:
            if doc.page_content not in seen_content:
                seen_content.add(doc.page_content)
                unique_docs.append({
                    "content": doc.page_content,
                    "metadata": doc.metadata
                })
        
        if keyword_results:
            print(f"DEBUG: Keyword search added {len(keyword_results)} high-recall matches.")
        
        print(f"DEBUG: Retrieved {len(unique_docs)} unique chunks across all strategies.")
        return unique_docs[:k*2]
    
    def rerank_documents(self, query: str, documents: List[Dict]) -> List[Dict]:
        """Rerank documents using cross-encoder if available"""
        if not self.reranker or len(documents) <= 1:
            return documents
        
        # Prepare pairs for reranking
        pairs = [(query, doc["content"]) for doc in documents]
        
        # Get scores from reranker
        scores = self.reranker.predict(pairs)
        
        # Add scores to documents
        for doc, score in zip(documents, scores):
            doc["rerank_score"] = float(score)
        
        # Sort by rerank score
        documents.sort(key=lambda x: x.get("rerank_score", 0), reverse=True)
        
        return documents

    def extract_relevant_lines(self, documents: List[Dict], query_info: Dict) -> List[Dict]:
        """Extract and filter lines using strict entity matching constraints"""
        unique_lines = set()
        relevant_lines = []
        
        print(f"REPORT: Processing {len(documents)} matching chunks...")
        for doc in documents:
            lines = doc["content"].split('\n')
            for line in lines:
                line = line.strip()
                if not line or line in unique_lines:
                    continue
                
                # Validation check: The line must satisfy the query intent
                if self.is_line_valid(line, query_info):
                    # print(f"MATCH: {line}") # Match found
                    unique_lines.add(line)
                    relevant_lines.append({
                        "line": line,
                        "score": 1.0, 
                        "source": doc.get("metadata", {}).get("source", "unknown")
                    })
                # else:
                #    if "2019-20" in line and "cse" in line.lower():
                #        print(f"REJECTED: {line}")
        
        print(f"REPORT: Found {len(relevant_lines)} relevant lines after filtering.")
        return relevant_lines

    def is_line_valid(self, line: str, query_info: Dict) -> bool:
        """Strictly validates if a CSV record matches the query entities"""
        line_lower = line.lower()
        if "rollno" in line_lower or "employer" in line_lower or "branch" in line_lower:
            return False

        line_parts = [p.strip() for p in re.split(r'[,\t]| {2,}', line_lower)]
        
        # 1. Department Constraint:
        if query_info["departments"]:
            dept_matched = False
            for d in query_info["departments"]:
                # Check if department exists in the line (loweracased)
                # We use word boundary to avoid "it" matching "vittal" or "it" inside other words
                if re.search(rf'\b{re.escape(d)}\b', line_lower):
                    dept_matched = True
                    break
            if not dept_matched:
                return False
        
        # 2. Company Constraint:
        if query_info["companies"]:
            if not any(comp in line_lower for comp in query_info["companies"]):
                return False
        
        # 3. Year Constraint:
        if query_info["years"]:
            year_match = False
            for year in query_info["years"]:
                # Check for exact matches in fields or substring
                if year in line_parts or any(year in p for p in line_parts):
                    year_match = True
                    break
            if not year_match:
                return False
                
        return True
    
    def format_answer(self, lines: List[Dict], query_info: Dict) -> str:
        """Format the answer based on question type"""
        if not lines:
            return "No relevant information found in the documents."
        
        # Extract just the line text
        line_texts = [item["line"] for item in lines]
        
        if query_info["question_type"] == "count":
            return f"Total matching records found in retrieved context: {len(line_texts)}"
        
        # For other question types, return the most relevant lines
        result_lines = []
        for i, item in enumerate(lines[:10]):  # Limit to top 10 most relevant lines
            result_lines.append(f"{i+1}. {item['line']}")
            if i >= 4:  # Show source for top 5
                break
        
        return "\n".join(result_lines)
    
    def query(self, query_text: str) -> str:
        """Main query method"""
        # Preprocess query
        query_info = self.query_preprocessing(query_text)
        
        # Retrieve documents
        documents = self.retrieve_documents(query_info["original"], k=8)
        
        if not documents:
            return "No relevant documents found."
        
        # Rerank documents if available
        documents = self.rerank_documents(query_info["original"], documents)
        
        # Extract relevant lines
        relevant_lines = self.extract_relevant_lines(documents, query_info)
        
        # Format answer
        answer = self.format_answer(relevant_lines, query_info)
        
        # Print detailed results
        self.print_detailed_results(documents, relevant_lines, query_info)
        
        return answer
    
    def print_detailed_results(self, documents: List[Dict], lines: List[Dict], query_info: Dict):
        """Print detailed search results"""
        print("\n" + "="*60)
        print("SEARCH RESULTS SUMMARY")
        print("="*60)
        
        print(f"\nQuery Analysis:")
        print(f"  Original query: {query_info['original']}")
        print(f"  Key terms: {', '.join(query_info['key_terms'])}")
        print(f"  Question type: {query_info['question_type']}")
        
        print(f"\nRetrieved Documents: {len(documents)}")
        for i, doc in enumerate(documents[:3]):  # Show top 3
            preview = doc['content'][:150] + "..." if len(doc['content']) > 150 else doc['content']
            print(f"  {i+1}. {preview}")
        
        print(f"\nRelevant Lines Found: {len(lines)}")
        for i, line_info in enumerate(lines[:5]):  # Show top 5
            print(f"  {i+1}. [Score: {line_info['score']:.2f}] {line_info['line']}")
        
        print("\n" + "="*60)
        print("ANSWER")
        print("="*60)

def main():
    parser = argparse.ArgumentParser(description="Query the RAG system.")
    parser.add_argument("--query", type=str, help="The query string used to search the documents.")
    parser.add_argument("--k", type=int, default=8, help="Number of documents to retrieve (default: 8)")
    parser.add_argument("--threshold", type=float, default=0.7, help="Similarity score threshold (default: 0.7)")
    args = parser.parse_args()

    query_text = args.query
    if not query_text:
        query_text = input("Enter your query: ")

    # Initialize enhanced RAG system
    rag = EnhancedRAGQuery()
    
    # Setup models and vectorstore
    rag.initialize_models()
    rag.load_vectorstore()
    
    # Execute query
    answer = rag.query(query_text)
    
    # Print final answer
    print(answer)
    print("\n" + "="*60)

if __name__ == "__main__":
    main()