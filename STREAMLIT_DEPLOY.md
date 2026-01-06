# Streamlit Cloud Deployment Guide

## Quick Start

This app is optimized for Streamlit Cloud's 1GB free tier with lightweight ML models.

### Deploy to Streamlit Cloud

1. **Push to GitHub**:
   ```bash
   git add .
   git commit -m "Optimized for Streamlit Cloud deployment"
   git push origin main
   ```

2. **Deploy on Streamlit Cloud**:
   - Go to [share.streamlit.io](https://share.streamlit.io)
   - Sign in with GitHub
   - Click "New app"
   - Select your repository
   - Set main file: `app.py`
   - Click "Deploy"

3. **Wait for deployment** (5-10 minutes for model downloads)

### Memory Optimizations Applied

- ✅ Lightweight embedding model (`all-MiniLM-L6-v2` - 80MB)
- ✅ Removed reranker (~400MB saved)
- ✅ CPU-only PyTorch
- ✅ Streamlit caching for model loading
- ✅ Optimized search defaults (k=5)

### Expected Memory Usage

- Models: ~250MB
- ChromaDB: ~7MB
- Python runtime: ~200MB
- Dependencies: ~300MB
- **Total: ~750MB** (well within 1GB limit)

### Testing Locally

```bash
# Install dependencies
pip install -r requirements.txt

# Run the app
streamlit run app.py
```

### Troubleshooting

**Memory errors on deployment?**
- Check Streamlit Cloud logs
- Verify ChromaDB files are committed
- Ensure requirements.txt has correct versions

**Slow first load?**
- Normal - models download on first run (~5-10 min)
- Subsequent loads will be much faster

### Repository Visibility

⚠️ **Free tier requires public repository**. For private repos, consider:
- Streamlit Teams (paid)
- Hugging Face Spaces (supports private repos on free tier)

---

For detailed deployment options and troubleshooting, see [DEPLOYMENT.md](DEPLOYMENT.md).
