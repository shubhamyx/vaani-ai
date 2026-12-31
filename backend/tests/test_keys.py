import pytest

from app.ws_auth import AuthError, authenticate


async def test_keys_require_login(client):
    assert (await client.get("/api/keys")).status_code == 401


async def test_create_use_and_revoke_api_key(client, signup_user):
    await signup_user()

    r = await client.post("/api/keys", json={"name": "ci"})
    assert r.status_code == 201
    created = r.json()
    full_key = created["key"]
    assert full_key.startswith("vk_live_")

    # The list never shows the full key again, only its prefix.
    listed = (await client.get("/api/keys")).json()
    assert len(listed) == 1
    assert "key" not in listed[0]
    assert listed[0]["prefix"] == full_key[:16]

    # The key works for a WebSocket call...
    caller = await authenticate(full_key, None)
    assert caller.api_key_id is not None

    # ...until it's revoked.
    assert (await client.delete(f"/api/keys/{created['id']}")).status_code == 204
    with pytest.raises(AuthError):
        await authenticate(full_key, None)


async def test_unknown_key_is_rejected():
    with pytest.raises(AuthError):
        await authenticate("vk_live_this-key-does-not-exist", None)