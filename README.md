# 📊 Placement Analysis RAG Portal

An intelligent Retrieval Augmented Generation (RAG) system for analyzing historical student placement data. This Streamlit web application enables natural language queries across placement records from multiple departments (CSE, IT, EEE, ECE, MECH, CIVIL, MBA).

## Features

- 🔍 **Natural Language Search**: Query placement data using conversational questions
- 🎯 **Smart Filtering**: Automatically detects departments, companies, and years from queries
- 📈 **Advanced RAG Pipeline**: Uses vector similarity search with cross-encoder reranking
- 📊 **Interactive Results**: Clean table display with technical breakdown available
- ⚡ **Fast Retrieval**: ChromaDB vector database for efficient document search

## Technology Stack

- **Framework**: Streamlit
- **RAG**: LangChain + HuggingFace Embeddings
- **Vector DB**: ChromaDB
- **ML Models**: Sentence Transformers, Cross-Encoder reranking
- **Data Processing**: Pandas

## Local Development

### Prerequisites

- Python 3.8+
- 2GB+ RAM recommended (for ML models)

### Installation

1. Clone the repository:
```bash
git clone <your-repo-url>
cd placement_calc_analysis
```

2. Create and activate virtual environment:
```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# Linux/Mac
source .venv/bin/activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Run the application:
```bash
streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`

## Usage Examples

Try queries like:
- "How many students were placed in TCS from CSE?"
- "Show all placements in Infosys for 2021-22"
- "List ECE students placed in Microsoft"
- "What companies recruited from IT department?"

## Project Structure

```
placement_calc_analysis/
├── app.py                  # Main Streamlit application
├── query.py               # Enhanced RAG query engine
├── ingest.py              # Data ingestion script
├── documents/             # CSV placement data files
├── chroma_db/             # Vector database storage
├── requirements.txt       # Python dependencies
└── .streamlit/           # Streamlit configuration
    └── config.toml
```

## Deployment

See [DEPLOYMENT.md](DEPLOYMENT.md) for detailed instructions on deploying to:
- Streamlit Community Cloud
- Hugging Face Spaces
- Cloud platforms (AWS/GCP/Azure)

## Data

The application includes historical placement data for multiple departments spanning academic years 2018-2022. Data is stored in CSV format and indexed in a ChromaDB vector database for efficient retrieval.

## License

This project is for educational purposes.

## Support

For issues or questions, please open an issue on GitHub.
