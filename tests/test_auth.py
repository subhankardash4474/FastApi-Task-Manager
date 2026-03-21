def test_create_user(client):
    response = client.post("/create-user", json={
        "username": "newuser",
        "useremail": "newuser@example.com",
        "password": "password123"
    })
    assert response.status_code == 201
    assert response.json()["message"] == "User created successfully"


def test_create_duplicate_user(client):
    payload = {
        "username": "dupuser",
        "useremail": "dup@example.com",
        "password": "password123"
    }
    client.post("/create-user", json=payload)
    response = client.post("/create-user", json=payload)
    assert response.status_code == 409


def test_login_success(client):
    client.post("/create-user", json={
        "username": "loginuser",
        "useremail": "login@example.com",
        "password": "password123"
    })
    response = client.post("/access-token", data={
        "username": "loginuser",
        "password": "password123"
    })
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


def test_login_wrong_password(client):
    client.post("/create-user", json={
        "username": "wrongpwuser",
        "useremail": "wrongpw@example.com",
        "password": "password123"
    })
    response = client.post("/access-token", data={
        "username": "wrongpwuser",
        "password": "wrongpassword"
    })
    assert response.status_code == 401


def test_login_nonexistent_user(client):
    response = client.post("/access-token", data={
        "username": "ghost",
        "password": "password123"
    })
    assert response.status_code == 401


def test_protected_route_without_token(client):
    response = client.get("/tasks")
    assert response.status_code == 401


def test_protected_route_with_invalid_token(client):
    response = client.get("/tasks", headers={"Authorization": "Bearer invalidtoken"})
    assert response.status_code == 401
