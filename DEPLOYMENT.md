# Deployment Guide

This guide covers deploying the Placement Analysis RAG application to various hosting platforms.

## Option 1: Streamlit Community Cloud (Recommended)

Streamlit Community Cloud offers the easiest deployment path with GitHub integration.

### Prerequisites

- GitHub account
- Git installed locally
- Application code in a GitHub repository

### Step-by-Step Instructions

#### 1. Prepare Your Repository

First, ensure your code is in a Git repository:

```bash
# Initialize git if not already done
git init

# Add all files
git add .

# Commit changes
git commit -m "Initial commit for deployment"

# Create a new repository on GitHub, then:
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git
git branch -M main
git push -u origin main
```

#### 2. Deploy to Streamlit Community Cloud

1. Go to [share.streamlit.io](https://share.streamlit.io)
2. Sign in with your GitHub account
3. Click "New app"
4. Fill in the deployment form:
   - **Repository**: Select your GitHub repository
   - **Branch**: `main` (or your default branch)
   - **Main file path**: `app.py`
5. Click "Deploy"

#### 3. Wait for Deployment

The deployment process will:
- Install all dependencies from `requirements.txt`
- Load your ChromaDB database
- Initialize ML models
- Start the Streamlit server

**Note**: Initial deployment may take 5-10 minutes due to large ML model downloads.

### Important Considerations

⚠️ **Memory Limitations**:
- Free tier has 1GB RAM limit
- Your app uses PyTorch, transformers, and sentence-transformers which are memory-intensive
- If deployment fails with memory errors, you may need to:
  - Use smaller models
  - Upgrade to a paid tier
  - Consider alternative hosting (see below)

⚠️ **Repository Visibility**:
- Free tier requires a public repository
- Private repositories require a Streamlit Teams subscription

### Monitoring Your App

After deployment:
1. Access your app at: `https://YOUR_APP_NAME.streamlit.app`
2. Monitor logs in the Streamlit Cloud dashboard
3. Watch for memory/CPU warnings

---

## Option 2: Hugging Face Spaces

Hugging Face Spaces offers better support for ML models and more generous resource limits.

### Prerequisites

- Hugging Face account
- Git installed locally

### Step-by-Step Instructions

1. **Create a New Space**:
   - Go to [huggingface.co/spaces](https://huggingface.co/spaces)
   - Click "Create new Space"
   - Choose "Streamlit" as the SDK
   - Name your space and set visibility

2. **Clone the Space Repository**:
   ```bash
   git clone https://huggingface.co/spaces/YOUR_USERNAME/YOUR_SPACE_NAME
   cd YOUR_SPACE_NAME
   ```

3. **Copy Your Application Files**:
   ```bash
   # Copy all necessary files
   cp -r ../placement_calc_analysis/* .
   ```

4. **Create a README.md** (required by HF Spaces):
   Add this header to your README.md:
   ```yaml
   ---
   title: Placement Analysis RAG
   emoji: 📊
   colorFrom: blue
   colorTo: indigo
   sdk: streamlit
   sdk_version: "1.32.0"
   app_file: app.py
   pinned: false
   ---
   ```

5. **Push to Hugging Face**:
   ```bash
   git add .
   git commit -m "Deploy to Hugging Face Spaces"
   git push
   ```

6. **Access Your App**:
   Your app will be available at: `https://huggingface.co/spaces/YOUR_USERNAME/YOUR_SPACE_NAME`

---

## Option 3: Cloud Platforms (AWS/GCP/Azure)

For production deployments with full control and scalability.

### General Approach

1. **Provision a VM/Container**:
   - AWS EC2, GCP Compute Engine, or Azure VM
   - Recommended: 2+ vCPUs, 4GB+ RAM

2. **Install Dependencies**:
   ```bash
   sudo apt update
   sudo apt install python3 python3-pip
   pip install -r requirements.txt
   ```

3. **Run with Process Manager**:
   ```bash
   # Using systemd or supervisor
   streamlit run app.py --server.port 8501 --server.address 0.0.0.0
   ```

4. **Set Up Reverse Proxy** (optional):
   Use nginx to serve your app with HTTPS

5. **Configure Firewall**:
   Allow inbound traffic on port 8501 or your chosen port

---

## Troubleshooting

### Common Issues

#### Memory Errors on Streamlit Cloud

**Symptom**: App crashes with "Killed" message or out of memory errors

**Solutions**:
1. Use smaller embedding models (e.g., `all-MiniLM-L6-v2` instead of larger models)
2. Reduce the `k` value for retrieval (fewer documents)
3. Consider upgrading to paid tier or alternative hosting

#### Model Download Timeouts

**Symptom**: Deployment times out during model download

**Solutions**:
1. Cache models in your repository (not recommended for large models)
2. Use Hugging Face Spaces which better handles model downloads
3. Increase timeout settings if using custom deployment

#### ChromaDB Not Found

**Symptom**: "ChromaDB directory not found" error

**Solutions**:
1. Ensure `chroma_db/` directory is committed to Git
2. Add `.gitkeep` file in `chroma_db/` to ensure directory is tracked
3. Re-run `ingest.py` to rebuild the database

#### Missing Dependencies

**Symptom**: Import errors for specific packages

**Solutions**:
1. Verify all dependencies are in `requirements.txt`
2. Pin versions to avoid compatibility issues
3. Check Python version compatibility (use Python 3.8+)

---

## Performance Optimization

### For Production Deployments

1. **Enable Caching**:
   - Already implemented in the code with `st.session_state`
   - Models are loaded once per session

2. **Reduce Model Size**:
   - Use quantized models if available
   - Consider using CPU-optimized models

3. **Database Optimization**:
   - Ensure ChromaDB is properly indexed
   - Consider using persistent database on disk

4. **Resource Monitoring**:
   - Set up monitoring for CPU/memory usage
   - Configure auto-scaling if using cloud platforms

---

## Security Considerations

1. **Secrets Management**:
   - Use `.streamlit/secrets.toml` for API keys (not committed to Git)
   - Use environment variables for cloud deployments

2. **Data Privacy**:
   - Ensure placement data complies with privacy regulations
   - Consider adding authentication if data is sensitive

3. **Rate Limiting**:
   - Implement rate limiting to prevent abuse
   - Streamlit Cloud has built-in rate limiting

---

## Next Steps

After successful deployment:

1. ✅ Test the deployed app with sample queries
2. ✅ Monitor resource usage and performance
3. ✅ Share the URL with stakeholders
4. ✅ Set up continuous deployment (optional)
5. ✅ Configure custom domain (if needed)

For questions or issues, refer to:
- [Streamlit Documentation](https://docs.streamlit.io)
- [Hugging Face Spaces Documentation](https://huggingface.co/docs/hub/spaces)
- Your cloud platform's documentation
