def test_requires_token(client):
    assert client.get("/employees").status_code == 401


def test_employee_cannot_list_employees(client, login):
    assert client.get("/employees", headers=login("arjun")).status_code == 403


def test_hr_documents_hidden_from_employee(client, login):
    body = {"message": "What are the confidential salary bands?"}
    employee = client.post("/chat", json=body, headers=login("arjun")).json()
    hr = client.post("/chat", json=body, headers=login("hruser")).json()
    assert "salary_bands.txt" not in employee["sources"]
    assert "salary_bands.txt" in hr["sources"]


def test_chat_creates_ticket(client, login):
    headers = login("arjun")
    reply = client.post("/chat", json={"message": "My laptop is not working"}, headers=headers).json()
    assert reply["agent"] == "support"
    assert len(client.get("/tickets", headers=headers).json()) == 1


def test_leave_balance(client, login):
    reply = client.post("/chat", json={"message": "How many leaves do I have?"}, headers=login("arjun")).json()
    assert "14" in reply["answer"]


def test_employee_crud(client, login):
    headers = login("admin", "Admin@123")
    body = {"name": "Test", "email": "t@example.com", "department": "QA", "designation": "Tester", "salary": 1}
    created = client.post("/employees", json=body, headers=headers)
    assert created.status_code == 201
    assert client.post("/employees", json=body, headers=headers).status_code == 409
    url = f"/employees/{created.json()['id']}"
    assert client.put(url, json={**body, "salary": 2}, headers=headers).json()["salary"] == 2
    assert client.delete(url, headers=headers).status_code == 204


def test_upload_and_delete_document(client, login):
    headers = login("admin", "Admin@123")
    files = {"file": ("parking.txt", b"Parking is available in the basement.", "text/plain")}
    created = client.post("/documents", files=files, headers=headers)
    assert created.status_code == 201
    reply = client.post("/chat", json={"message": "Where is parking?"}, headers=headers).json()
    assert "basement" in reply["answer"]
    assert client.delete(f"/documents/{created.json()['id']}", headers=headers).status_code == 204
