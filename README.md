
# GitHub MCP Server
[![M8ven Score](https://m8ven.ai/badge/mcp/varsha-1201-github-mcp-server-6kjg63?v=28211f49b01ec73a75b2506123bcd18e)](https://m8ven.ai/mcp/varsha-1201-github-mcp-server-6kjg63?s=readme)

A Python-based Model Context Protocol (MCP) server that connects AI applications to the GitHub REST API through dedicated tools.

The server allows an MCP-compatible client to retrieve GitHub user profiles, list public repositories, and search repositories using keywords and filters.

## Features

### 1. Get GitHub User
- Retrieve public GitHub profile information.
- Validate GitHub usernames.
- Handle invalid usernames and API errors.

### 2. Get GitHub Repositories
- Retrieve a user's public repositories.
- Support pagination.
- Display repository name, URL, programming language, and stars.

### 3. Search GitHub Repositories
- Search repositories using keywords.
- Filter by programming language.
- Set a minimum star count.
- Support pagination.
- Sort results by stars in descending order.

## Tech Stack

- Python
- Model Context Protocol (MCP)
- GitHub REST API
- HTTPX
- Pytest
- UV

## Project Structure

```text
github-mcp-server/
│
├── src/
│   └── github_mcp_server/
│       ├── __init__.py
│       ├── github_api.py
│       └── server.py
│
├── tests/
│   └── test_github_api.py
│
├── pyproject.toml
├── uv.lock
├── .python-version
├── .gitignore
└── README.md
```

## Architecture

```text
MCP Client
    |
    v
MCP Server (server.py)
    |
    v
GitHub API Layer (github_api.py)
    |
    v
GitHub REST API
    |
    v
JSON Response
```

The MCP server exposes tools to the client, while the GitHub API module handles input validation, HTTP requests, and error handling.

## Installation

### Prerequisites

- Python 3.11 or later
- Git
- UV package manager

### 1. Clone the repository

```bash
git clone https://github.com/varsha-1201/Github_MCP_Server.git
cd Github_MCP_Server
```

### 2. Install dependencies

```bash
uv sync
```

## Running the Server

Launch the MCP development interface:

```bash
uv run mcp dev src/github_mcp_server/server.py --with-editable .
```

You can use MCP Inspector to interact with and test the available tools.

## Available MCP Tools

| Tool | Description |
|---|---|
| `get_github_user` | Retrieves a GitHub user's public profile |
| `get_github_repositories` | Retrieves public repositories with pagination |
| `search_github_repositories` | Searches repositories with optional filters |

## Example Repository Search

Example inputs:

```text
query: machine learning
language: Python
min_stars: 100
per_page: 10
page: 1
```

The server constructs a GitHub repository search query and sends it to the GitHub Search API.

## Running Tests

Run the test suite:

```bash
uv run pytest
```

The project currently has **50 passing tests** covering:

- Input validation
- Pagination
- HTTP client configuration
- Successful API responses
- HTTP error handling
- Rate-limit handling
- Timeout and connection errors
- Repository search filters

HTTP requests are mocked during unit testing to avoid depending on live GitHub API calls.

## Future Improvements

- Additional GitHub API tools
- Authentication support for higher API rate limits
- More repository and issue management capabilities
- Integration with additional MCP-compatible AI clients

## License

This project is open source. A license will be added before public release.
```
