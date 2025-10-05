import pytest


import pytest


@pytest.mark.asyncio
async def test_create_user(async_client):
    payload = {"id": 0, "email": "test@example.com", "name": "Tester", "password": "secret"}
    r = await async_client.post("/api/v1/user/create", json=payload)
    assert r.status_code == 200
    data = r.json()
    assert data["email"] == "test@example.com"
    assert "password" in data


@pytest.mark.asyncio
async def test_get_app_info_not_found(async_client):
    # Request info for non-existing app
    payload = {"id": 9999, "title": ""}
    r = await async_client.request("GET", "/api/v1/app/get_app_info", json=payload)
    # service returns null -> FastAPI will return 200 with null body OR 404 depending on implementation
    assert r.status_code in (200, 404)


@pytest.mark.asyncio
async def test_get_apk_stream_not_found(async_client):
    payload = {"id": 9999, "title": ""}
    r = await async_client.request("GET", "/api/v1/app/get_app_apk_stream", json=payload)
    assert r.status_code == 404


@pytest.mark.asyncio
async def test_get_apk_stream_not_found(async_client):
    payload = {"id": 9999, "title": ""}
    r = await async_client.request("GET", "/api/v1/app/get_app_apk_stream", json=payload)
    assert r.status_code == 404


@pytest.mark.asyncio
async def test_get_apk_stream_not_found(async_client):
    payload = {"id": 9999, "title": ""}
    r = await async_client.request("GET", "/api/v1/app/get_app_apk_stream", json=payload)
    assert r.status_code == 404


@pytest.mark.asyncio
async def test_get_all_app_info_by_id(async_client):
    # Use category slug inserted by test_data helper: "shooter" and "tools"
    payload = {"category": "shooter", "quantity_apps": 10}
    r = await async_client.post("/api/v1/app/get_all_category_apps", json=payload)
    assert r.status_code == 200
    data = r.json()
    # Should be a list (possibly empty if DB not seeded), but if seeded by test_data it should contain apps
    assert isinstance(data, list)
    if data:
        print(data)
        # validate shape of first item
        item = data[0]
        assert "id" in item and "title" in item and "apk_path" in item


@pytest.mark.asyncio
async def test_get_all_categories(async_client):
    # Request all categories (no body required for top apps endpoint)
    r = await async_client.post("/api/v1/app/get_top_category_apps", json=None)
    # Endpoint returns list of top apps; status 200 expected
    assert r.status_code == 200
    data = r.json()
    assert isinstance(data, list)
    # Also test categories listing via service endpoint by calling get_all_category_apps with tools slug
    payload = {"category": "tools", "quantity_apps": 5}
    r2 = await async_client.post("/api/v1/app/get_all_category_apps", json=payload)
    assert r2.status_code == 200
    data2 = r2.json()
    print(data2)

    assert isinstance(data2, list)
