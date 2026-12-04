
import httpx
import pytest

from github_mcp_server.github_api import (
    validate_username,
    validate_pagination,
    get_user_profile,
    get_user_repositories,
    search_github_repositories,
    client,
    REQUEST_TIMEOUT,
    GitHubAuthenticationError,
    GitHubForbiddenError,
    GitHubRateLimitError,
    GitHubNotFoundError,
    GitHubServerError,
    GitHubAPIError,
    GitHubTimeoutError,
    GitHubRequestError
)


# --------------------------------
# Username validation tests
# --------------------------------

def test_valid_username():
    assert validate_username("octocat") == "octocat"


def test_username_with_spaces():
    assert validate_username(" octocat ") == "octocat"


@pytest.mark.parametrize(
    "username",
    [
        "user@123",
        "-varsha",
        "varsha--123",
        "varsha-"
    ]
)
def test_invalid_username_formats(username):
    with pytest.raises(ValueError):
        validate_username(username)


def test_empty_username():
    with pytest.raises(ValueError, match="Username cannot be empty"):
        validate_username("")


def test_whitespace_username():
    with pytest.raises(ValueError, match="Username cannot be empty"):
        validate_username("   ")


def test_username_too_long():
    with pytest.raises(ValueError, match="39 characters"):
        validate_username("a" * 40)


def test_username_invalid_type():
    with pytest.raises(ValueError, match="must be a string"):
        validate_username(None)


# --------------------------------
# Pagination validation tests
# --------------------------------

def test_valid_pagination():
    validate_pagination(10, 1)
    validate_pagination(100, 5)


@pytest.mark.parametrize("per_page", [0, 101, -1])
def test_invalid_per_page(per_page):
    with pytest.raises(ValueError):
        validate_pagination(per_page, 1)


@pytest.mark.parametrize("page", [0, -1])
def test_invalid_page(page):
    with pytest.raises(ValueError):
        validate_pagination(10, page)


@pytest.mark.parametrize(
    "per_page, page",
    [
        ("10", 1),
        (10, "1"),
        (True, 1),
        (10, False)
    ]
)
def test_non_integer_pagination(per_page, page):
    with pytest.raises(ValueError):
        validate_pagination(per_page, page)


# --------------------------------
# HTTP client configuration tests
# --------------------------------

def test_client_timeout_configuration():
    assert client.timeout.read == REQUEST_TIMEOUT


# --------------------------------
# GitHub profile tests
# --------------------------------

def test_get_user_profile(monkeypatch):

    def fake_get(url, **kwargs):
        request = httpx.Request("GET", url)

        return httpx.Response(
            200,
            request=request,
            json={"login": "octocat", "followers": 100}
        )

    monkeypatch.setattr(client, "get", fake_get)

    result = get_user_profile("octocat")

    assert result["login"] == "octocat"
    assert result["followers"] == 100


def test_profile_invalid_username(monkeypatch):

    def fake_get(url, **kwargs):
        pytest.fail("HTTP request should not happen")

    monkeypatch.setattr(client, "get", fake_get)

    with pytest.raises(ValueError):
        get_user_profile("invalid@username")


# --------------------------------
# GitHub HTTP error tests
# --------------------------------

@pytest.mark.parametrize(
    "status_code, expected_exception",
    [
        (401, GitHubAuthenticationError),
        (403, GitHubForbiddenError),
        (404, GitHubNotFoundError),
        (500, GitHubServerError),
        (418, GitHubAPIError)
    ]
)
def test_http_errors(monkeypatch, status_code, expected_exception):

    def fake_get(url, **kwargs):
        request = httpx.Request("GET", url)

        return httpx.Response(
            status_code,
            request=request
        )

    monkeypatch.setattr(client, "get", fake_get)

    with pytest.raises(expected_exception):
        get_user_profile("octocat")


def test_rate_limit_error(monkeypatch):

    def fake_get(url, **kwargs):
        request = httpx.Request("GET", url)

        return httpx.Response(
            403,
            request=request,
            headers={"x-ratelimit-remaining": "0"}
        )

    monkeypatch.setattr(client, "get", fake_get)

    with pytest.raises(GitHubRateLimitError):
        get_user_profile("octocat")


def test_timeout_error(monkeypatch):

    def fake_get(url, **kwargs):
        raise httpx.TimeoutException("Request timed out")

    monkeypatch.setattr(client, "get", fake_get)

    with pytest.raises(GitHubTimeoutError):
        get_user_profile("octocat")


def test_connection_error(monkeypatch):

    def fake_get(url, **kwargs):
        raise httpx.RequestError("Connection failed")

    monkeypatch.setattr(client, "get", fake_get)

    with pytest.raises(GitHubRequestError):
        get_user_profile("octocat")


# --------------------------------
# GitHub repository tests
# --------------------------------

def test_get_user_repositories(monkeypatch):

    def fake_get(url, **kwargs):
        request = httpx.Request("GET", url)

        return httpx.Response(
            200,
            request=request,
            json=[
                {"name": "repo1"},
                {"name": "repo2"}
            ]
        )

    monkeypatch.setattr(client, "get", fake_get)

    result = get_user_repositories("octocat")

    assert len(result) == 2
    assert result[0]["name"] == "repo1"
    assert result[1]["name"] == "repo2"


def test_repository_query_parameters(monkeypatch):

    def fake_get(url, **kwargs):
        assert kwargs["params"] == {
            "per_page": 10,
            "page": 1,
            "sort": "updated"
        }

        request = httpx.Request("GET", url)

        return httpx.Response(
            200,
            request=request,
            json=[]
        )

    monkeypatch.setattr(client, "get", fake_get)

    result = get_user_repositories("octocat")

    assert result == []


def test_repository_custom_pagination(monkeypatch):

    def fake_get(url, **kwargs):
        assert kwargs["params"] == {
            "per_page": 25,
            "page": 2,
            "sort": "updated"
        }

        request = httpx.Request("GET", url)

        return httpx.Response(
            200,
            request=request,
            json=[{"name": "repo11"}]
        )

    monkeypatch.setattr(client, "get", fake_get)

    result = get_user_repositories(
        "octocat",
        per_page=25,
        page=2
    )

    assert result[0]["name"] == "repo11"


def test_repository_invalid_username(monkeypatch):

    def fake_get(url, **kwargs):
        pytest.fail("HTTP request should not happen")

    monkeypatch.setattr(client, "get", fake_get)

    with pytest.raises(ValueError):
        get_user_repositories("invalid@username")


def test_repository_invalid_pagination(monkeypatch):

    def fake_get(url, **kwargs):
        pytest.fail("HTTP request should not happen")

    monkeypatch.setattr(client, "get", fake_get)

    with pytest.raises(ValueError):
        get_user_repositories("octocat", per_page=101)


# --------------------------------
# GitHub repository search tests
# --------------------------------

def test_search_repositories(monkeypatch):

    def fake_get(url, **kwargs):
        assert url.endswith("/search/repositories")

        assert kwargs["params"] == {
            "q": "machine learning language:Python stars:>=100",
            "per_page": 10,
            "page": 1,
            "sort": "stars",
            "order": "desc"
        }

        request = httpx.Request("GET", url)

        return httpx.Response(
            200,
            request=request,
            json={
                "total_count": 1,
                "items": [
                    {
                        "full_name": "user/ml-project",
                        "stargazers_count": 150
                    }
                ]
            }
        )

    monkeypatch.setattr(client, "get", fake_get)

    result = search_github_repositories(
        query="machine learning",
        language="Python",
        min_stars=100
    )

    assert result["total_count"] == 1
    assert result["items"][0]["full_name"] == "user/ml-project"


def test_search_without_optional_filters(monkeypatch):

    def fake_get(url, **kwargs):
        assert kwargs["params"]["q"] == "artificial intelligence"

        request = httpx.Request("GET", url)

        return httpx.Response(
            200,
            request=request,
            json={"total_count": 0, "items": []}
        )

    monkeypatch.setattr(client, "get", fake_get)

    result = search_github_repositories("artificial intelligence")

    assert result["items"] == []


def test_search_empty_query():
    with pytest.raises(ValueError, match="cannot be empty"):
        search_github_repositories("   ")


def test_search_invalid_query_type():
    with pytest.raises(ValueError, match="must be a string"):
        search_github_repositories(None)


def test_search_query_too_long():
    with pytest.raises(ValueError, match="256 characters"):
        search_github_repositories("a" * 257)


def test_search_invalid_language():
    with pytest.raises(ValueError, match="Invalid language"):
        search_github_repositories("AI", language="Python!")


def test_search_empty_language():
    with pytest.raises(ValueError, match="Language cannot be empty"):
        search_github_repositories("AI", language="   ")


def test_search_invalid_language_type():
    with pytest.raises(ValueError, match="Language must be a string"):
        search_github_repositories("AI", language=123)


def test_search_negative_stars():
    with pytest.raises(ValueError, match="cannot be negative"):
        search_github_repositories("AI", min_stars=-1)


@pytest.mark.parametrize("min_stars", ["100", True, 10.5])
def test_search_invalid_stars_type(min_stars):
    with pytest.raises(ValueError, match="must be an integer"):
        search_github_repositories("AI", min_stars=min_stars)


def test_search_invalid_pagination():
    with pytest.raises(ValueError):
        search_github_repositories("AI", per_page=101)


def test_search_custom_pagination(monkeypatch):

    def fake_get(url, **kwargs):
        assert kwargs["params"] == {
            "q": "AI language:Python stars:>=50",
            "per_page": 25,
            "page": 3,
            "sort": "stars",
            "order": "desc"
        }

        request = httpx.Request("GET", url)

        return httpx.Response(
            200,
            request=request,
            json={"total_count": 0, "items": []}
        )

    monkeypatch.setattr(client, "get", fake_get)

    result = search_github_repositories(
        "AI",
        language="Python",
        min_stars=50,
        per_page=25,
        page=3
    )

    assert result["total_count"] == 0
