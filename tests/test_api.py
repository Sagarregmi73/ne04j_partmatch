import pytest
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def test_root_endpoint():
    """Test root endpoint"""
    response = client.get("/")
    assert response.status_code == 200
    assert "message" in response.json()
    assert "version" in response.json()


def test_health_check():
    """Test health check endpoint"""
    # This test will fail without proper database configuration
    # In production, you would mock the database connection
    pass


def test_create_part():
    """Test creating a part"""
    part_data = {
        "partnumber": "TEST001",
        "material": "Steel",
        "diameter": "10mm",
        "thread": "M10",
        "grade": "8.8",
        "hardness": "HRC35",
        "note1": "Test part"
    }
    # This test requires database connection
    # response = client.post("/part/", json=part_data)
    # assert response.status_code == 200
    pass


def test_get_replacements():
    """Test getting replacements for a part"""
    # This test requires database with data
    pass


def test_upload_excel_invalid_file():
    """Test uploading non-Excel file"""
    response = client.post(
        "/upload_excel",
        files={"file": ("test.txt", b"not an excel file", "text/plain")}
    )
    assert response.status_code == 400
    assert "Excel file" in response.json()["detail"]
