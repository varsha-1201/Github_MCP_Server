
from mcp.server import MCPServer

from github_mcp_server.github_api import (
    get_user_profile,
    get_user_repositories,
    search_github_repositories as api_search_github_repositories,
    validate_username,
    close_github_client
)


# Create MCP server
mcp = MCPServer("GitHub MCP Server")


# --------------------------------
# Tool 1: Get GitHub user profile
# --------------------------------

@mcp.tool()
def get_github_user(username: str) -> dict:
    """Get the public profile of a GitHub user."""

    try:
        username = validate_username(username)
        profile = get_user_profile(username)

        return {
            "success": True,
            "profile": profile
        }

    except ValueError as error:
        return {
            "success": False,
            "error": str(error)
        }


# --------------------------------
# Tool 2: Get GitHub repositories
# --------------------------------

@mcp.tool()
def get_github_repositories(
    username: str,
    per_page: int = 10,
    page: int = 1
) -> dict:
    """
    Get a page of a GitHub user's public repositories.

    per_page: Number of repositories to return (1-100).
    page: Page number, starting from 1.
    """

    try:
        username = validate_username(username)

        repositories = get_user_repositories(
            username,
            per_page=per_page,
            page=page
        )

        return {
            "success": True,
            "repositories": [
                {
                    "name": repo["name"],
                    "url": repo["html_url"],
                    "language": repo["language"],
                    "stars": repo["stargazers_count"]
                }
                for repo in repositories
            ]
        }

    except ValueError as error:
        return {
            "success": False,
            "error": str(error)
        }


# --------------------------------
# Tool 3: Search GitHub repositories
# --------------------------------

@mcp.tool()
def search_github_repositories(
    query: str,
    language: str | None = None,
    min_stars: int = 0,
    per_page: int = 10,
    page: int = 1
) -> dict:
    """
    Search GitHub repositories by keywords.

    Optional filters:
    - language: Programming language
    - min_stars: Minimum number of stars
    - per_page: Results per page (1-100)
    - page: Page number
    """

    try:
        results = api_search_github_repositories(
            query=query,
            language=language,
            min_stars=min_stars,
            per_page=per_page,
            page=page
        )

        return {
            "success": True,
            "total_count": results["total_count"],
            "repositories": [
                {
                    "name": repo["full_name"],
                    "description": repo["description"],
                    "url": repo["html_url"],
                    "language": repo["language"],
                    "stars": repo["stargazers_count"]
                }
                for repo in results["items"]
            ]
        }

    except ValueError as error:
        return {
            "success": False,
            "error": str(error)
        }


# --------------------------------
# Server startup and cleanup
# --------------------------------

if __name__ == "__main__":
    try:
        mcp.run()
    finally:
        close_github_client()
