from flask import Flask, jsonify, request
import requests
from bs4 import BeautifulSoup
import json
import os
from datetime import datetime, timedelta
from typing import List, Dict, Any
import logging
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger
import atexit
from content_processor import PulseContentProcessor

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)

# Global variables
latest_news_data = []
scheduler = BackgroundScheduler()
DATA_FILE = "pulse_news_data.json"

class PulseNewsFetcher:
    def __init__(self):
        self.url = "https://pulse.zerodha.com/"
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        self.content_processor = PulseContentProcessor()
    
    def fetch_news(self) -> List[Dict[str, Any]]:
        """Fetch and parse news from Zerodha Pulse"""
        try:
            response = requests.get(self.url, headers=self.headers, timeout=30)
            if response.status_code == 200:
                html_content = response.text
                # Parse content using Pulse-specific parser
                articles = self.content_processor.parse_pulse_news(html_content)
                return articles
            else:
                logger.error(f"Failed to fetch data: HTTP {response.status_code}")
                return []
        except Exception as e:
            logger.error(f"Error fetching news: {str(e)}")
            return []

# Initialize fetcher
fetcher = PulseNewsFetcher()

def fetch_and_save_news():
    """Scheduled task to fetch and save news data"""
    global latest_news_data
    
    logger.info("Fetching latest news from Zerodha Pulse...")
    
    # Fetch news
    news_articles = fetcher.fetch_news()
    
    if news_articles:
        # Update global data
        latest_news_data = news_articles
        
        # Save to file
        save_data = {
            'last_updated': datetime.now().isoformat(),
            'total_articles': len(news_articles),
            'articles': news_articles
        }
        
        try:
            with open(DATA_FILE, 'w') as f:
                json.dump(save_data, f, indent=2)
            logger.info(f"Saved {len(news_articles)} articles to {DATA_FILE}")
        except Exception as e:
            logger.error(f"Error saving data: {str(e)}")
    else:
        logger.warning("No news articles fetched")

def load_existing_data():
    """Load existing data on startup"""
    global latest_news_data
    
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, 'r') as f:
                data = json.load(f)
                latest_news_data = data.get('articles', [])
                logger.info(f"Loaded {len(latest_news_data)} existing articles")
        except Exception as e:
            logger.error(f"Error loading existing data: {str(e)}")
            latest_news_data = []
    else:
        latest_news_data = []

def initialize_app():
    """Initialize the application"""
    logger.info("Starting Zerodha Pulse News API...")
    
    # Load existing data
    load_existing_data()
    
    # Start scheduler
    scheduler.add_job(
        fetch_and_save_news,
        trigger=IntervalTrigger(minutes=10),
        id='fetch_news',
        name='Fetch Zerodha Pulse News',
        replace_existing=True
    )
    scheduler.start()
    
    # Fetch initial data
    fetch_and_save_news()
    
    logger.info("Application started successfully")

# Initialize on import
initialize_app()

# Shutdown scheduler when app exits
atexit.register(lambda: scheduler.shutdown())

@app.route("/")
def root():
    """Root endpoint with API information"""
    return jsonify({
        "message": "Zerodha Pulse News API",
        "version": "1.0.0",
        "endpoints": {
            "/news": "Get latest news",
            "/health": "Health check"
        }
    })

@app.route("/news")
def get_latest_news():
    """Get the latest news data"""
    try:
        if not latest_news_data:
            return jsonify({"error": "No news data available"}), 404
        
        # Prepare response
        response_data = {
            "status": "success",
            "last_updated": latest_news_data[0].get('fetched_at') if latest_news_data else None,
            "total_articles": len(latest_news_data),
            "articles": latest_news_data
        }
        
        return jsonify(response_data)
    
    except Exception as e:
        logger.error(f"Error serving news data: {str(e)}")
        return jsonify({"error": "Internal server error"}), 500

@app.route("/health")
def health_check():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "articles_count": len(latest_news_data)
    })

@app.errorhandler(404)
def not_found(error):
    return jsonify({"error": "Endpoint not found"}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({"error": "Internal server error"}), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000, debug=True)