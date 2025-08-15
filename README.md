# Zerodha Pulse News Scraper

A Flask-based web scraper that fetches and serves news articles from Zerodha Pulse.

## Features

- 🔄 Automatic news fetching every 10 minutes
- 📰 Clean article parsing with titles and descriptions
- 🌐 REST API endpoints
- 💾 JSON data persistence
- ☁️ Ready for cloud deployment

## Quick Start

1. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the application**
   ```bash
   python backend_server.py
   ```

3. **Access the API**
   - Health check: `http://localhost:8000/health`
   - Get news: `http://localhost:8000/news`

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|--------------|
| `/` | GET | Welcome message |
| `/news` | GET | Get all news articles |
| `/health` | GET | Health status with article count |

## Data Structure

Each article contains:
- `title` - Article headline
- `description` - Article summary
- `url` - Link to full article
- `timestamp` - Publication time
- `source` - News source
- `parsed_at` - Processing timestamp

## Files

- `backend_server.py` - Main Flask application
- `content_processor.py` - News parsing logic
- `requirements.txt` - Python dependencies
- `pulse_news_data.json` - Cached news data (auto-generated)
