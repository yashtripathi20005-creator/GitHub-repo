"""
GitHub API interaction and statistics collection.
"""

import time
import requests
from datetime import datetime
from typing import Dict, List, Optional, Tuple
from config import Config


class GitHubStats:
    """Class to fetch and analyze GitHub repository statistics for a user."""
    
    def __init__(self, username: str):
        """
        Initialize GitHubStats with a username.
        
        Args:
            username: GitHub username to analyze
        """
        self.username = username
        self.session = requests.Session()
        self.session.headers.update(Config.get_headers())
    
    def _make_request(self, endpoint: str, params: Optional[Dict] = None) -> Dict:
        """
        Make a request to the GitHub API with rate limit handling.
        
        Args:
            endpoint: API endpoint (e.g., '/users/octocat')
            params: Query parameters
            
        Returns:
            JSON response as dictionary
            
        Raises:
            Exception: If request fails or rate limit exceeded
        """
        url = f"{Config.GITHUB_API_URL}{endpoint}"
        
        try:
            response = self.session.get(url, params=params)
            Config.update_rate_limits(response)
            
            # Handle rate limiting
            if response.status_code == 403 and "rate limit" in response.text.lower():
                reset_time = Config.RATE_LIMIT_RESET
                if reset_time:
                    wait_time = reset_time - int(time.time()) + 5
                    if wait_time > 0:
                        print(f"Rate limit exceeded. Waiting {wait_time} seconds...")
                        time.sleep(wait_time)
                        return self._make_request(endpoint, params)
            
            response.raise_for_status()
            return response.json()
            
        except requests.exceptions.RequestException as e:
            raise Exception(f"API request failed: {e}")
    
    def get_user_info(self) -> Dict:
        """Fetch basic user information."""
        return self._make_request(f"/users/{self.username}")
    
    def get_repositories(self, page: int = 1, per_page: int = 100) -> List[Dict]:
        """
        Fetch repositories for the user.
        
        Args:
            page: Page number for pagination
            per_page: Number of results per page
            
        Returns:
            List of repository data
        """
        params = {
            "page": page,
            "per_page": per_page,
            "type": "all",
            "sort": "updated"
        }
        return self._make_request(f"/users/{self.username}/repos", params)
    
    def get_all_repositories(self) -> List[Dict]:
        """
        Fetch all repositories for the user (handles pagination).
        
        Returns:
            Complete list of repository data
        """
        all_repos = []
        page = 1
        
        while True:
            repos = self.get_repositories(page=page)
            if not repos:
                break
            all_repos.extend(repos)
            page += 1
            
            # Check if we have all repositories
            if len(repos) < 100:
                break
        
        return all_repos
    
    def get_starred_repos(self) -> List[Dict]:
        """Fetch repositories starred by the user."""
        return self._make_request(f"/users/{self.username}/starred")
    
    def get_contributions(self) -> Tuple[int, int, int, int]:
        """
        Get contribution statistics from repositories.
        
        Returns:
            Tuple of (total_stars, total_forks, total_watchers, total_open_issues)
        """
        repos = self.get_all_repositories()
        
        total_stars = 0
        total_forks = 0
        total_watchers = 0
        total_open_issues = 0
        
        for repo in repos:
            total_stars += repo.get("stargazers_count", 0)
            total_forks += repo.get("forks_count", 0)
            total_watchers += repo.get("watchers_count", 0)
            total_open_issues += repo.get("open_issues_count", 0)
        
        return total_stars, total_forks, total_watchers, total_open_issues
    
    def get_language_stats(self) -> Dict[str, int]:
        """
        Get language usage statistics across all repositories.
        
        Returns:
            Dictionary mapping language names to byte counts
        """
        repos = self.get_all_repositories()
        language_stats = {}
        
        for repo in repos:
            if repo.get("language"):
                lang = repo["language"]
                language_stats[lang] = language_stats.get(lang, 0) + 1
        
        return dict(sorted(language_stats.items(), key=lambda x: x[1], reverse=True))
    
    def get_repo_age_stats(self) -> Dict[str, float]:
        """
        Get statistics about repository ages.
        
        Returns:
            Dictionary with min, max, and average age in days
        """
        repos = self.get_all_repositories()
        ages = []
        
        for repo in repos:
            if repo.get("created_at"):
                created = datetime.fromisoformat(repo["created_at"].replace("Z", "+00:00"))
                age_days = (datetime.now().astimezone() - created).days
                ages.append(age_days)
        
        if not ages:
            return {"min": 0, "max": 0, "average": 0}
        
        return {
            "min": min(ages),
            "max": max(ages),
            "average": sum(ages) / len(ages)
        }
    
    def get_top_repos_by_stars(self, limit: int = 10) -> List[Dict]:
        """
        Get top repositories by star count.
        
        Args:
            limit: Number of repositories to return
            
        Returns:
            List of top repositories
        """
        repos = self.get_all_repositories()
        sorted_repos = sorted(repos, key=lambda x: x.get("stargazers_count", 0), reverse=True)
        return sorted_repos[:limit]
    
    def get_total_contributions(self) -> int:
        """
        Get total number of contributions (commits, issues, PRs).
        Note: This is a simplified version using repo counts as proxy.
        
        Returns:
            Total contributions count
        """
        # This is a simplified approach as GitHub API v3 doesn't provide
        # a direct total contributions endpoint without GraphQL
        repos = self.get_all_repositories()
        
        total_commits = 0
        for repo in repos:
            # Approximate commits by getting repo stats
            try:
                # Try to get the default branch commits
                default_branch = repo.get("default_branch", "main")
                commits_data = self._make_request(
                    f"/repos/{self.username}/{repo['name']}/commits",
                    {"per_page": 1}
                )
                # This is a rough approximation
                if commits_data:
                    total_commits += 1
            except Exception:
                pass
        
        return total_commits * 50  # Very rough estimate
