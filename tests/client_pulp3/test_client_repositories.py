"""
Test Pulp3Client repository operations.
Generated-by: Claude Code
"""

import pytest
import httpx


@pytest.mark.anyio
async def test_create_repository_success(respx_mock, pulp3_client):
    """Test successful repository creation."""
    respx_mock.post(
        "https://pulp.example.com/api/pulp/test-domain/api/v3/repositories/rpm/rpm/"
    ).mock(
        return_value=httpx.Response(
            201,
            json={
                "pulp_href": "/pulp/api/v3/repositories/rpm/rpm/123/",
                "name": "test-repo",
                "description": "Test repository",
            },
        )
    )

    async with pulp3_client() as client:
        repo = await client.create_repository(
            name="test-repo", description="Test repository"
        )

        assert repo["name"] == "test-repo"
        assert repo["description"] == "Test repository"
        assert repo["pulp_href"] == "/pulp/api/v3/repositories/rpm/rpm/123/"


@pytest.mark.anyio
async def test_create_repository_with_kwargs(respx_mock, pulp3_client):
    """Test repository creation with additional kwargs."""
    respx_mock.post(
        "https://pulp.example.com/api/pulp/test-domain/api/v3/repositories/rpm/rpm/"
    ).mock(
        return_value=httpx.Response(
            201,
            json={
                "pulp_href": "/pulp/api/v3/repositories/rpm/rpm/456/",
                "name": "test-repo-2",
                "retain_repo_versions": 3,
            },
        )
    )

    async with pulp3_client() as client:
        repo = await client.create_repository(
            name="test-repo-2", retain_repo_versions=3
        )

        assert repo["name"] == "test-repo-2"
        assert repo["retain_repo_versions"] == 3


@pytest.mark.anyio
async def test_create_publication(respx_mock, pulp3_client):
    """Test creating a publication for a repository."""
    respx_mock.post(
        "https://pulp.example.com/api/pulp/test-domain/api/v3/publications/rpm/rpm/"
    ).mock(
        return_value=httpx.Response(
            202,
            json={
                "task": "/pulp/api/v3/tasks/789/",
                "repository": "/pulp/api/v3/repositories/rpm/rpm/123/",
            },
        )
    )

    async with pulp3_client() as client:
        task_href = await client.create_publication(
            repository_href="/pulp/api/v3/repositories/rpm/rpm/123/"
        )

        assert isinstance(task_href, str)
        assert task_href == "/pulp/api/v3/tasks/789/"


@pytest.mark.anyio
async def test_list_repositories_all(respx_mock, pulp3_client):
    """Test listing all repositories with no filter."""
    respx_mock.get(
        "https://pulp.example.com/api/pulp/test-domain/api/v3/repositories/rpm/rpm/"
    ).mock(
        return_value=httpx.Response(
            200,
            json={
                "count": 2,
                "results": [
                    {"pulp_href": "/api/.../rpm/rpm/1/", "name": "repo-one"},
                    {"pulp_href": "/api/.../rpm/rpm/2/", "name": "repo-two"},
                ],
            },
        )
    )

    async with pulp3_client() as client:
        repos = await client.list_repositories()

    assert len(repos) == 2
    assert repos[0]["name"] == "repo-one"
    assert repos[1]["name"] == "repo-two"


@pytest.mark.anyio
async def test_list_repositories_with_label_filter(respx_mock, pulp3_client):
    """Test that pulp_label_select is sent as the query parameter with the correct value."""
    route = respx_mock.get(
        "https://pulp.example.com/api/pulp/test-domain/api/v3/repositories/rpm/rpm/"
    ).mock(
        return_value=httpx.Response(
            200,
            json={
                "count": 1,
                "results": [
                    {
                        "pulp_href": "/api/.../rpm/rpm/abc/",
                        "name": "rhsm-pulp-sync-abc",
                        "pulp_labels": {"tmp_rhsm_pulp": "true"},
                    }
                ],
            },
        )
    )

    async with pulp3_client() as client:
        repos = await client.list_repositories(label_in="tmp_rhsm_pulp=true")

    assert len(repos) == 1
    assert repos[0]["pulp_labels"] == {"tmp_rhsm_pulp": "true"}
    assert (
        route.calls.last.request.url.params["pulp_label_select"] == "tmp_rhsm_pulp=true"
    )


@pytest.mark.anyio
async def test_list_repositories_empty(respx_mock, pulp3_client):
    """Test that an empty result set returns an empty list."""
    respx_mock.get(
        "https://pulp.example.com/api/pulp/test-domain/api/v3/repositories/rpm/rpm/"
    ).mock(return_value=httpx.Response(200, json={"count": 0, "results": []}))

    async with pulp3_client() as client:
        repos = await client.list_repositories(label_in="tmp_rhsm_pulp=true")

    assert repos == []


@pytest.mark.anyio
async def test_delete_repository_by_id(respx_mock, pulp3_client):
    """Test successful repository deletion using a plain repository ID."""
    respx_mock.delete(
        "https://pulp.example.com/api/pulp/test-domain/api/v3/repositories/rpm/rpm/abc123/"
    ).mock(
        return_value=httpx.Response(
            202,
            json={"task": "/pulp/api/v3/tasks/delete-task-abc/"},
        )
    )

    async with pulp3_client() as client:
        task_href = await client.delete_repository(repository_href_or_id="abc123")

    assert task_href == "/pulp/api/v3/tasks/delete-task-abc/"


@pytest.mark.anyio
async def test_delete_repository_by_href(respx_mock, pulp3_client):
    """Test successful repository deletion using a full repository href."""
    respx_mock.delete(
        "https://pulp.example.com/api/pulp/test-domain/api/v3/repositories/rpm/rpm/abc123/"
    ).mock(
        return_value=httpx.Response(
            202,
            json={"task": "/pulp/api/v3/tasks/delete-task-xyz/"},
        )
    )

    async with pulp3_client() as client:
        task_href = await client.delete_repository(
            repository_href_or_id="/api/pulp/test-domain/api/v3/repositories/rpm/rpm/abc123/"
        )

    assert task_href == "/pulp/api/v3/tasks/delete-task-xyz/"


@pytest.mark.anyio
async def test_delete_repository_with_pulp_api_href(respx_mock, pulp3_client):
    """Test deletion with a /pulp/api/v3/... style href (as returned by create_repository)."""
    respx_mock.delete(
        "https://pulp.example.com/api/pulp/test-domain/api/v3/repositories/rpm/rpm/abc123/"
    ).mock(
        return_value=httpx.Response(
            202,
            json={"task": "/pulp/api/v3/tasks/xyz/"},
        )
    )

    async with pulp3_client() as client:
        task_href = await client.delete_repository(
            repository_href_or_id="/pulp/api/v3/repositories/rpm/rpm/abc123/"
        )

    assert task_href == "/pulp/api/v3/tasks/xyz/"


@pytest.mark.anyio
async def test_delete_repository_not_found(respx_mock, pulp3_client):
    """Test that deleting a non-existent repository returns None (404 is not an error)."""
    respx_mock.delete(
        "https://pulp.example.com/api/pulp/test-domain/api/v3/repositories/rpm/rpm/missing/"
    ).mock(return_value=httpx.Response(404))

    async with pulp3_client() as client:
        result = await client.delete_repository(repository_href_or_id="missing")

    assert result is None


@pytest.mark.anyio
async def test_delete_repository_server_error(respx_mock, pulp3_client):
    """Test that a server error on delete raises rather than returning None."""
    respx_mock.delete(
        "https://pulp.example.com/api/pulp/test-domain/api/v3/repositories/rpm/rpm/abc123/"
    ).mock(return_value=httpx.Response(500))

    with pytest.raises(httpx.HTTPStatusError):
        async with pulp3_client() as client:
            await client.delete_repository(repository_href_or_id="abc123")
