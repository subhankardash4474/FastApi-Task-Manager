def test_create_task(client, auth_header):
    response = client.post("/tasks", json={
        "title": "Test Task",
        "description": "A test task",
        "status": "Pending"
    }, headers=auth_header)
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Test Task"
    assert data["status"] == "Pending"
    assert "id" in data


def test_create_task_invalid_status(client, auth_header):
    response = client.post("/tasks", json={
        "title": "Bad Task",
        "status": "InvalidStatus"
    }, headers=auth_header)
    assert response.status_code == 422


def test_get_all_tasks_empty(client, auth_header):
    response = client.get("/tasks", headers=auth_header)
    assert response.status_code == 200
    data = response.json()
    assert data["items"] == []
    assert data["total"] == 0


def test_get_all_tasks_with_data(client, auth_header):
    client.post("/tasks", json={"title": "Task 1", "status": "Pending"}, headers=auth_header)
    client.post("/tasks", json={"title": "Task 2", "status": "Completed"}, headers=auth_header)

    response = client.get("/tasks", headers=auth_header)
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 2
    assert len(data["items"]) == 2


def test_filter_tasks_by_status(client, auth_header):
    client.post("/tasks", json={"title": "Pending Task", "status": "Pending"}, headers=auth_header)
    client.post("/tasks", json={"title": "Done Task", "status": "Completed"}, headers=auth_header)

    response = client.get("/tasks?status=Pending", headers=auth_header)
    data = response.json()
    assert data["total"] == 1
    assert data["items"][0]["status"] == "Pending"


def test_pagination(client, auth_header):
    for i in range(15):
        client.post("/tasks", json={"title": f"Task {i}", "status": "Pending"}, headers=auth_header)

    response = client.get("/tasks?page=1&limit=5", headers=auth_header)
    data = response.json()
    assert data["total"] == 15
    assert len(data["items"]) == 5
    assert data["page"] == 1
    assert data["pages"] == 3

    response2 = client.get("/tasks?page=3&limit=5", headers=auth_header)
    data2 = response2.json()
    assert len(data2["items"]) == 5
    assert data2["page"] == 3


def test_get_task_by_id(client, auth_header):
    create_resp = client.post("/tasks", json={
        "title": "Find Me",
        "status": "Pending"
    }, headers=auth_header)
    task_id = create_resp.json()["id"]

    response = client.get(f"/tasks/{task_id}", headers=auth_header)
    assert response.status_code == 200
    assert response.json()["title"] == "Find Me"


def test_get_task_not_found(client, auth_header):
    response = client.get("/tasks/9999", headers=auth_header)
    assert response.status_code == 404


def test_update_task(client, auth_header):
    create_resp = client.post("/tasks", json={
        "title": "Original",
        "status": "Pending"
    }, headers=auth_header)
    task_id = create_resp.json()["id"]

    response = client.put(f"/tasks/{task_id}", json={
        "status": "Completed"
    }, headers=auth_header)
    assert response.status_code == 200
    assert response.json()["status"] == "Completed"
    assert response.json()["title"] == "Original"


def test_update_task_not_found(client, auth_header):
    response = client.put("/tasks/9999", json={"title": "Nope"}, headers=auth_header)
    assert response.status_code == 404


def test_delete_task(client, auth_header):
    create_resp = client.post("/tasks", json={
        "title": "Delete Me",
        "status": "Pending"
    }, headers=auth_header)
    task_id = create_resp.json()["id"]

    response = client.delete(f"/tasks/{task_id}", headers=auth_header)
    assert response.status_code == 200
    assert "deleted successfully" in response.json()["message"]

    get_resp = client.get(f"/tasks/{task_id}", headers=auth_header)
    assert get_resp.status_code == 404


def test_delete_task_not_found(client, auth_header):
    response = client.delete("/tasks/9999", headers=auth_header)
    assert response.status_code == 404
