import argparse
import sys
import torch
from langchain_community.llms import HuggingFacePipeline
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma
from langchain.chains import RetrievalQA
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM, pipeline

from langchain.prompts import PromptTemplate

# Configuration
DB_DIR = "chroma_db"
MODEL_ID = "google/flan-t5-base"

def main():
    parser = argparse.ArgumentParser(description="Ask questions to your documents.")
    parser.add_argument("--query", type=str, help="The question to ask.")
    args = parser.parse_args()

    query_text = args.query
    if not query_text:
        query_text = input("Enter your question: ")

    print(f"Initializing embeddings...")
    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-mpnet-base-v2",
        model_kwargs={'device': 'cpu'},
        encode_kwargs={'normalize_embeddings': True}
    )

    print(f"Loading Chroma database from {DB_DIR}...")
    vectorstore = Chroma(persist_directory=DB_DIR, embedding_function=embeddings)
    # k=15 might be a lot for flan-t5, let's stick to 10 for better context fitting
    vectorstore = Chroma(persist_directory=DB_DIR, embedding_function=embeddings)
    # k=4 because flan-t5 has a small context window (512 tokens).
    # 4 chunks of 1000 chars is ~1000 tokens, which is still high but more manageable.
    retriever = vectorstore.as_retriever(search_kwargs={"k": 4})

    print(f"Loading LLM {MODEL_ID}...")
    tokenizer = AutoTokenizer.from_pretrained(MODEL_ID)
    model = AutoModelForSeq2SeqLM.from_pretrained(MODEL_ID)

    pipe = pipeline(
        "text2text-generation",
        model=model,
        tokenizer=tokenizer,
        max_length=512,
        temperature=0.1,
    )
    
    local_llm = HuggingFacePipeline(pipeline=pipe)

    # Directive prompt for counting
    template = """Answer the question based ONLY on the context below. 
If the question asks for a count or number, carefully count the relevant entries in the text and provide the total.
If you cannot find the answer, say "I don't know".

Context:
{context}

Question: {question}
Answer:"""

    QA_PROMPT = PromptTemplate(template=template, input_variables=["context", "question"])

    print("Creating QA Chain...")
    qa_chain = RetrievalQA.from_chain_type(
        llm=local_llm,
        chain_type="stuff",
        retriever=retriever,
        return_source_documents=True,
        chain_type_kwargs={"prompt": QA_PROMPT}
    )

    print(f"\n[Note] RAG retrieves local chunks (top 4). Accurate total counts across thousands of records are best done with a database query.")
    print(f"Question: {query_text}")
    print("Thinking...")
    result = qa_chain.invoke({"query": query_text})

    print("\n=== Answer ===\n")
    print(result['result'].strip())
    print("\n" + "="*30 + "\n")
    
    # Optional: Print sources if needed
    # print("Sources used:")
    # for doc in result['source_documents']:
    #     print(f"- {doc.metadata.get('source', 'Unknown')}")

if __name__ == "__main__":
    main()
