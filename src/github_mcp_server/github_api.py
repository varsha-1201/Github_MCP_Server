
import re
import httpx

BASE_URL = "https://api.github.com"
REQUEST_TIMEOUT = 15.0

# Reusable HTTP client
client = httpx.Client(timeout=REQUEST_TIMEOUT)


# --------------------------------
# Custom exceptions
# --------------------------------

class GitHubAPIError(ValueError):
    """Base exception for GitHub API errors."""


class GitHubAuthenticationError(GitHubAPIError):
    """Authentication is required or invalid."""


class GitHubForbiddenError(GitHubAPIError):
    """Access to the requested resource is forbidden."""


class GitHubRateLimitError(GitHubForbiddenError):
    """GitHub API rate limit has been exceeded."""


class GitHubNotFoundError(GitHubAPIError):
    """The requested GitHub resource does not exist."""


class GitHubServerError(GitHubAPIError):
    """GitHub server encountered an error."""


class GitHubTimeoutError(GitHubAPIError):
    """The request timed out."""


class GitHubRequestError(GitHubAPIError):
    """A network or request error occurred."""


# --------------------------------
# Username validation
# --------------------------------

def validate_username(username: str):
    """Validate and normalize a GitHub username."""

    if not isinstance(username, str):
        raise ValueError("Username must be a string.")

    username = username.strip()

    if not username:
        raise ValueError("Username cannot be empty.")

    if len(username) > 39:
        raise ValueError("Username cannot exceed 39 characters.")

    if not re.fullmatch(
        r"[a-zA-Z0-9]+(?:-[a-zA-Z0-9]+)*",
        username
    ):
        raise ValueError("Invalid GitHub username format.")

    return username


# --------------------------------
# Pagination validation
# --------------------------------

def validate_pagination(per_page: int, page: int):
    """Validate repository pagination parameters."""

    if isinstance(per_page, bool) or not isinstance(per_page, int):
        raise ValueError("per_page must be an integer.")

    if not 1 <= per_page <= 100:
        raise ValueError("per_page must be between 1 and 100.")

    if isinstance(page, bool) or not isinstance(page, int):
        raise ValueError("page must be an integer.")

    if page < 1:
        raise ValueError("page must be at least 1.")


# --------------------------------
# Reusable HTTP request function
# --------------------------------

def make_github_request(url, params=None):
    """Send a GitHub API request and handle common errors."""

    try:
        response = client.get(url, params=params)
        response.raise_for_status()

        return response.json()

    except httpx.HTTPStatusError as error:

        status_code = error.response.status_code

        if status_code == 401:
            raise GitHubAuthenticationError(
                "GitHub authentication is required."
            ) from error

        if status_code == 403:
            remaining = error.response.headers.get(
                "x-ratelimit-remaining"
            )

            if remaining == "0":
                raise GitHubRateLimitError(
                    "GitHub API rate limit exceeded. Try again later."
                ) from error

            raise GitHubForbiddenError(
                "Access to this GitHub resource is forbidden."
            ) from error

        if status_code == 404:
            raise GitHubNotFoundError(
                "GitHub resource not found."
            ) from error

        if 500 <= status_code <= 599:
            raise GitHubServerError(
                f"GitHub server error: {status_code}"
            ) from error

        raise GitHubAPIError(
            f"GitHub API returned an error: {status_code}"
        ) from error

    except httpx.TimeoutException as error:
        raise GitHubTimeoutError(
            "GitHub request timed out. Try again later."
        ) from error

    except httpx.RequestError as error:
        raise GitHubRequestError(
            "Unable to connect to GitHub. Check your internet connection."
        ) from error


# --------------------------------
# GitHub user profile
# --------------------------------

def get_user_profile(username):
    """Fetch a GitHub user's public profile."""

    username = validate_username(username)
    url = f"{BASE_URL}/users/{username}"

    return make_github_request(url)


# --------------------------------
# GitHub user repositories
# --------------------------------

def get_user_repositories(username, per_page=10, page=1):
    """Fetch a page of a GitHub user's public repositories."""

    username = validate_username(username)
    validate_pagination(per_page, page)

    url = f"{BASE_URL}/users/{username}/repos"

    params = {
        "per_page": per_page,
        "page": page,
        "sort": "updated"
    }

    return make_github_request(url, params)


# --------------------------------
# Client cleanup
# --------------------------------

def close_github_client():
    """Close the reusable HTTP client."""

    client.close()


# --------------------------------
# GitHub repository search
# --------------------------------

def search_github_repositories(
    query: str,
    language: str | None = None,
    min_stars: int = 0,
    per_page: int = 10,
    page: int = 1
):
    """Search GitHub repositories with optional filters."""

    # Validate search query
    if not isinstance(query, str):
        raise ValueError("Search query must be a string.")

    query = query.strip()

    if not query:
        raise ValueError("Search query cannot be empty.")

    if len(query) > 256:
        raise ValueError("Search query cannot exceed 256 characters.")

    # Validate programming language
    if language is not None:

        if not isinstance(language, str):
            raise ValueError("Language must be a string.")

        language = language.strip()

        if not language:
            raise ValueError("Language cannot be empty.")

        if not re.fullmatch(r"[a-zA-Z0-9+#.-]+", language):
            raise ValueError("Invalid language format.")

    # Validate minimum stars
    if isinstance(min_stars, bool) or not isinstance(min_stars, int):
        raise ValueError("min_stars must be an integer.")

    if min_stars < 0:
        raise ValueError("min_stars cannot be negative.")

    # Validate pagination
    validate_pagination(per_page, page)

    # Build GitHub search query
    search_query = query

    if language:
        search_query += f" language:{language}"

    if min_stars > 0:
        search_query += f" stars:>={min_stars}"

    url = f"{BASE_URL}/search/repositories"

    params = {
        "q": search_query,
        "per_page": per_page,
        "page": page,
        "sort": "stars",
        "order": "desc"
    }

    return make_github_request(url, params)
