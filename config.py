"""
Configuration management for GitHub Stats.
"""

import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Config:
    """Configuration class for GitHub Stats."""
    
    # GitHub API settings
    GITHUB_API_URL = "https://api.github.com"
    GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")
    GITHUB_USERNAME = os.getenv("GITHUB_USERNAME", "")
    
    # Rate limiting
    RATE_LIMIT_REMAINING = None
    RATE_LIMIT_RESET = None
    
    @classmethod
    def get_headers(cls):
        """Get headers for GitHub API requests."""
        headers = {
            "Accept": "application/vnd.github.v3+json",
            "User-Agent": "GitHub-Repo-Stats-Bot"
        }
        if cls.GITHUB_TOKEN:
            headers["Authorization"] = f"token {cls.GITHUB_TOKEN}"
        return headers
    
    @classmethod
    def update_rate_limits(cls, response):
        """Update rate limit information from response headers."""
        if "X-RateLimit-Remaining" in response.headers:
            cls.RATE_LIMIT_REMAINING = int(response.headers["X-RateLimit-Remaining"])
        if "X-RateLimit-Reset" in response.headers:
            cls.RATE_LIMIT_RESET = int(response.headers["X-RateLimit-Reset"])
