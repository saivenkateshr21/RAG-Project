import os
from langchain_community.document_loaders import DirectoryLoader, TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma

# Configuration
DOCUMENTS_DIR = "documents"
DB_DIR = "chroma_db"

def main():
    print(f"Loading documents from {DOCUMENTS_DIR}...")
    # Load documents
    # glob="**/*.txt" loads all .txt files recursively
    loader = DirectoryLoader(DOCUMENTS_DIR, glob="**/*.txt", loader_cls=TextLoader)
    documents = loader.load()
    
    if not documents:
        print("No documents found. Please add .txt files to the 'documents' directory.")
        return

    print(f"Loaded {len(documents)} documents.")

    # Split documents by line to preserve CSV record integrity
    from langchain.text_splitter import CharacterTextSplitter
    text_splitter = CharacterTextSplitter(
        separator="\n",
        chunk_size=1000,
        chunk_overlap=100,
    )
    chunks = text_splitter.split_documents(documents)
    print(f"Split into {len(chunks)} chunks.")

    # Embeddings
    print("Initializing embeddings model...")
    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-mpnet-base-v2",
        model_kwargs={'device': 'cpu'},
        encode_kwargs={'normalize_embeddings': True}
    )

    # Vector Store
    print(f"Creating/Updating Chroma database in {DB_DIR}...")
    # Delete existing DB if it exists to avoid dimension conflicts
    import shutil
    if os.path.exists(DB_DIR):
        print(f"Removing old database at {DB_DIR}...")
        shutil.rmtree(DB_DIR)

    vectorstore = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=DB_DIR
    )
    
    print("Ingestion complete!")

if __name__ == "__main__":
    main()
