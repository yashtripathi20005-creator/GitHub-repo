"""
Utility functions for formatting and displaying statistics.
"""

from datetime import datetime
from typing import Dict, List, Any
from tabulate import tabulate
from colorama import Fore, Style, init

# Initialize colorama
init(autoreset=True)


def format_number(num: int) -> str:
    """
    Format a number with commas.
    
    Args:
        num: Number to format
        
    Returns:
        Formatted string (e.g., "1,234")
    """
    return f"{num:,}"


def format_percentage(value: float, total: float) -> str:
    """
    Format a value as percentage of total.
    
    Args:
        value: The value
        total: The total
        
    Returns:
        Formatted percentage string
    """
    if total == 0:
        return "0.0%"
    return f"{(value / total * 100):.1f}%"


def print_header(text: str, char: str = "=", width: int = 60):
    """Print a formatted header."""
    print(f"\n{Fore.CYAN}{Style.BRIGHT}{text}")
    print(f"{Fore.CYAN}{char * width}{Style.RESET_ALL}")


def print_section(text: str):
    """Print a section title."""
    print(f"\n{Fore.YELLOW}{Style.BRIGHT}▶ {text}{Style.RESET_ALL}")


def print_key_value(key: str, value: str):
    """Print a key-value pair with formatting."""
    print(f"  {Fore.GREEN}{key}:{Style.RESET_ALL} {value}")


def display_user_info(user_info: Dict[str, Any]):
    """Display user profile information."""
    print_header(f"📊 GitHub Statistics for @{user_info['login']}")
    
    print_section("User Profile")
    print_key_value("Name", user_info.get("name", "N/A"))
    print_key_value("Bio", user_info.get("bio", "N/A"))
    print_key_value("Location", user_info.get("location", "N/A"))
    print_key_value("Company", user_info.get("company", "N/A"))
    print_key_value("Public Repos", format_number(user_info.get("public_repos", 0)))
    print_key_value("Followers", format_number(user_info.get("followers", 0)))
    print_key_value("Following", format_number(user_info.get("following", 0)))
    
    if user_info.get("created_at"):
        created = datetime.fromisoformat(user_info["created_at"].replace("Z", "+00:00"))
        years = (datetime.now().astimezone() - created).days // 365
        print_key_value("Account Age", f"{years} years (joined {created.strftime('%Y-%m-%d')})")


def display_repo_stats(repos: List[Dict], language_stats: Dict[str, int]):
    """Display repository statistics."""
    print_section("Repository Statistics")
    print_key_value("Total Repositories", format_number(len(repos)))
    
    if repos:
        # Most recent repo
        sorted_by_updated = sorted(repos, key=lambda x: x.get("updated_at", ""), reverse=True)
        if sorted_by_updated:
            latest = sorted_by_updated[0]
            print_key_value("Latest Update", f"{latest['name']} ({latest.get('updated_at', 'N/A')[:10]})")
        
        # Repo age stats from github_stats
        from github_stats import GitHubStats
        stats_obj = GitHubStats(repos[0]["owner"]["login"])
        age_stats = stats_obj.get_repo_age_stats()
        print_key_value("Avg Repo Age", f"{age_stats['average']:.1f} days")
        print_key_value("Oldest Repo", f"{age_stats['min']:.0f} days old")
        print_key_value("Newest Repo", f"{age_stats['max']:.0f} days old")
    
    # Language stats
    if language_stats:
        total_langs = sum(language_stats.values())
        print_section("Language Distribution")
        
        lang_table = []
        for lang, count in list(language_stats.items())[:10]:
            percentage = (count / total_langs) * 100
            lang_table.append([lang, format_number(count), f"{percentage:.1f}%"])
        
        print(tabulate(lang_table, headers=["Language", "Repos", "Percentage"], tablefmt="grid"))
        
        if len(language_stats) > 10:
            print(f"\n  ... and {len(language_stats) - 10} more languages")


def display_contribution_stats(total_stars: int, total_forks: int, 
                               total_watchers: int, total_open_issues: int):
    """Display contribution statistics."""
    print_section("Contribution Statistics")
    print_key_value("Total Stars Received", format_number(total_stars))
    print_key_value("Total Forks", format_number(total_forks))
    print_key_value("Total Watchers", format_number(total_watchers))
    print_key_value("Total Open Issues", format_number(total_open_issues))


def display_top_repos(top_repos: List[Dict]):
    """Display top repositories by stars."""
    print_section(f"⭐ Top {len(top_repos)} Repositories by Stars")
    
    if not top_repos:
        print("  No repositories found.")
        return
    
    repo_table = []
    for idx, repo in enumerate(top_repos, 1):
        stars = repo.get("stargazers_count", 0)
        forks = repo.get("forks_count", 0)
        language = repo.get("language", "N/A")
        repo_table.append([
            idx,
            repo["name"],
            format_number(stars),
            format_number(forks),
            language
        ])
    
    print(tabulate(repo_table, headers=["#", "Repository", "⭐ Stars", "🍴 Forks", "Language"], tablefmt="grid"))


def display_starred_repos(starred_repos: List[Dict]):
    """Display starred repositories."""
    print_section(f"⭐ Starred Repositories ({len(starred_repos)})")
    
    if not starred_repos:
        print("  No starred repositories.")
        return
    
    starred_table = []
    for repo in starred_repos[:20]:  # Show top 20
        stars = repo.get("stargazers_count", 0)
        language = repo.get("language", "N/A")
        description = repo.get("description", "")[:50]
        starred_table.append([
            repo["full_name"],
            format_number(stars),
            language,
            description
        ])
    
    print(tabulate(starred_table, headers=["Repository", "⭐ Stars", "Language", "Description"], tablefmt="grid"))
    
    if len(starred_repos) > 20:
        print(f"\n  ... and {len(starred_repos) - 20} more starred repositories")


def print_footer():
    """Print a footer with rate limit information."""
    from config import Config
    
    print("\n" + "=" * 60)
    print(f"{Fore.CYAN}📈 GitHub Stats Generated Successfully!{Style.RESET_ALL}")
    
    if Config.RATE_LIMIT_REMAINING is not None:
        print(f"{Fore.MAGENTA}Rate Limit Remaining: {Config.RATE_LIMIT_REMAINING} requests{Style.RESET_ALL}")
