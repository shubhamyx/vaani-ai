from conftest import PASSWORD, make_client


async def post_with_cookie(path: str, name: str, value: str):
    """Send one request carrying a specific cookie, from a separate 'device'."""
    async with make_client() as other:
        return await other.post(path, headers={"Cookie": f"{name}={value}"})


async def test_signup_sets_httponly_cookies_and_no_token_in_body(client, signup_user):
    email = "owner@acme-logistics.in"
    r = await client.post(
        "/api/auth/signup",
        json={"company_name": "Acme", "email": email, "password": PASSWORD},
    )
    assert r.status_code == 201
    assert r.json() == {"ok": True}  # no token in the JSON

    cookies = r.headers.get_list("set-cookie")
    assert {c.split("=", 1)[0] for c in cookies} == {"access_token", "refresh_token"}
    assert all("httponly" in c.lower() for c in cookies)

    me = await client.get("/api/auth/me")
    assert me.status_code == 200
    assert me.json()["email"] == email


async def test_duplicate_email_is_rejected(client, signup_user):
    email = await signup_user()
    r = await client.post(
        "/api/auth/signup",
        json={"company_name": "Other", "email": email.upper(), "password": PASSWORD},
    )
    assert r.status_code == 409


async def test_wrong_password_and_missing_login(client, signup_user):
    email = await signup_user()
    async with make_client() as fresh:
        assert (await fresh.get("/api/auth/me")).status_code == 401
        r = await fresh.post("/api/auth/login", json={"email": email, "password": "nope-nope-1"})
        assert r.status_code == 401
        r = await fresh.post("/api/auth/login", json={"email": email, "password": PASSWORD})
        assert r.status_code == 200
        assert (await fresh.get("/api/auth/me")).status_code == 200


async def test_refresh_rotates_and_detects_reuse(client, signup_user):
    await signup_user()
    old = client.cookies.get("refresh_token")

    r = await client.post("/api/auth/refresh")
    assert r.status_code == 200
    new = client.cookies.get("refresh_token")
    assert new and new != old  # a brand-new token every time

    # Someone replays the old (already used) token: rejected...
    assert (await post_with_cookie("/api/auth/refresh", "refresh_token", old)).status_code == 401
    # ...and the whole login chain is revoked, so even the newest token is dead.
    assert (await client.post("/api/auth/refresh")).status_code == 401


async def test_logout_revokes_the_session(client, signup_user):
    await signup_user()
    refresh = client.cookies.get("refresh_token")

    assert (await client.post("/api/auth/logout")).status_code == 204
    assert (await client.get("/api/auth/me")).status_code == 401  # cookies cleared
    # A copy of the refresh token taken before logout no longer works.
    assert (await post_with_cookie("/api/auth/refresh", "refresh_token", refresh)).status_code == 401


async def test_login_brute_force_is_rate_limited(client, signup_user):
    email = await signup_user()
    codes = []
    for _ in range(6):
        r = await client.post("/api/auth/login", json={"email": email, "password": "wrong-pass-1"})
        codes.append(r.status_code)
    assert codes == [401, 401, 401, 401, 401, 429]
    assert int(r.headers["retry-after"]) > 0