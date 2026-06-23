#!/usr/bin/env python3
"""
GitHub Repo Statistics Tool

A tool to fetch and display comprehensive statistics for a GitHub user.
"""

import sys
import argparse
from datetime import datetime
from typing import Optional

from config import Config
from github_stats import GitHubStats
from utils import (
    display_user_info,
    display_repo_stats,
    display_contribution_stats,
    display_top_repos,
    display_starred_repos,
    print_footer,
    print_header
)


def parse_arguments():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description="Fetch and display GitHub repository statistics for a user.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py octocat              # Get stats for octocat
  python main.py octocat --top 15    # Show top 15 repositories
  python main.py --username octocat --no-starred  # Skip starred repos
  python main.py --list              # List all available users (from .env)
        """
    )
    
    parser.add_argument(
        "username",
        nargs="?",
        help="GitHub username to analyze"
    )
    
    parser.add_argument(
        "--username", "-u",
        dest="username_opt",
        help="GitHub username (alternative to positional argument)"
    )
    
    parser.add_argument(
        "--top", "-t",
        type=int,
        default=10,
        help="Number of top repositories to display (default: 10)"
    )
    
    parser.add_argument(
        "--no-starred",
        action="store_true",
        help="Skip displaying starred repositories"
    )
    
    parser.add_argument(
        "--no-repos",
        action="store_true",
        help="Skip displaying repository details"
    )
    
    parser.add_argument(
        "--list",
        action="store_true",
        help="List the username from .env file"
    )
    
    parser.add_argument(
        "--token",
        help="GitHub personal access token (overrides .env)"
    )
    
    return parser.parse_args()


def get_username(args) -> Optional[str]:
    """Get the username from arguments or environment."""
    username = args.username or args.username_opt
    
    if not username and Config.GITHUB_USERNAME:
        username = Config.GITHUB_USERNAME
    
    return username


def main():
    """Main execution function."""
    args = parse_arguments()
    
    # Handle --list option
    if args.list:
        print("GitHub username from .env:")
        if Config.GITHUB_USERNAME:
            print(f"  {Config.GITHUB_USERNAME}")
        else:
            print("  No username set in .env file.")
        return
    
    # Override token if provided
    if args.token:
        Config.GITHUB_TOKEN = args.token
    
    # Get username
    username = get_username(args)
    if not username:
        print("Error: GitHub username is required. Provide it as an argument or set GITHUB_USERNAME in .env")
        print("Usage: python main.py <username>")
        sys.exit(1)
    
    print_header(f"🔍 Fetching GitHub Statistics for @{username}...")
    print(f"⏳ This may take a moment...\n")
    
    try:
        # Initialize stats collector
        stats = GitHubStats(username)
        
        # Fetch data
        user_info = stats.get_user_info()
        repos = stats.get_all_repositories()
        starred_repos = stats.get_starred_repos()
        total_stars, total_forks, total_watchers, total_open_issues = stats.get_contributions()
        language_stats = stats.get_language_stats()
        top_repos = stats.get_top_repos_by_stars(args.top)
        
        # Display results
        print("\n" + "=" * 60)
        display_user_info(user_info)
        
        if not args.no_repos:
            display_repo_stats(repos, language_stats)
        
        display_contribution_stats(total_stars, total_forks, total_watchers, total_open_issues)
        display_top_repos(top_repos)
        
        if not args.no_starred:
            display_starred_repos(starred_repos)
        
        print_footer()
        
    except Exception as e:
        print(f"\n{Fore.RED}❌ Error: {e}{Style.RESET_ALL}")
        print(f"\n{Fore.YELLOW}💡 Tips:{Style.RESET_ALL}")
        print("  - Make sure the username exists on GitHub")
        print("  - Set GITHUB_TOKEN in .env for higher rate limits (5000 vs 60 requests/hour)")
        print("  - Check your internet connection")
        sys.exit(1)


if __name__ == "__main__":
    main()
