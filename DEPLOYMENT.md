# Deployment Guide

This is a Streamlit application and should be deployed to a platform that supports Python web applications, not Vercel.

## Recommended Deployment Options

### Option 1: Streamlit Community Cloud (Recommended - Free)

1. Go to [share.streamlit.io](https://share.streamlit.io)
2. Click "New app"
3. Connect your GitHub account
4. Select repository: `gurramramakrishna23/data-entry-cleaning-dashboard`
5. Main file path: `dashboard/app.py`
6. Click "Deploy"

**Note:** This is the easiest and most reliable option for Streamlit apps.

### Option 2: Render.com (Free tier available)

1. Go to [render.com](https://render.com)
2. Create a new "Web Service"
3. Connect your GitHub repository
4. Build Command: Leave empty (will use requirements.txt)
5. Start Command: `streamlit run dashboard/app.py --server.port=$PORT --server.address=0.0.0.0`
6. Click "Deploy Web Service"

**Note:** The `Procfile` and `runtime.txt` files are included for Render/Heroku deployment.

### Option 3: Railway.app (Free tier available)

1. Go to [railway.app](https://railway.app)
2. Create a new project
3. Deploy from GitHub repository
4. Railway will automatically detect the Python project
5. Set start command: `streamlit run dashboard/app.py --server.port=$PORT --server.address=0.0.0.0`

## Important Notes

- **Do not deploy to Vercel** - it doesn't support Streamlit/Python applications
- The `requirements.txt` file has been fixed (UTF-8 encoding issue resolved)
- Demo data files in `data/raw/` should be present for the demo dataset to work
- SQLite databases created during runtime may not persist on free cloud platforms

## Local Testing

Before deploying, test locally:

```bash
# Install dependencies
pip install -r requirements.txt

# Run the app
streamlit run dashboard/app.py
```

The app will be available at `http://localhost:8501` (or `:8502` as configured).