def test_health_check(client):
    response = client.get("/health-check")
    assert response.status_code == 200
    assert response.json()["Status"] == "OK"


def test_system_info(client):
    response = client.get("/sysinfo")
    assert response.status_code == 200
    data = response.json()
    assert "apiVersion" in data
    assert "apiAuthor" in data
    assert "apiTechStack" in data
    assert "logging" in data
    assert "database" in data
