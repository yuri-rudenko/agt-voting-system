"""
Vote Endpoint Tests
Integration tests for vote submission endpoints.
"""

from fastapi import status


def test_submit_vote_success(client):
    """Test successful vote submission"""
    response = client.post("/api/votes", json={"contestant_last_name": "Smith"})
    
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["success"] is True
    assert data["message"] == "Vote submitted successfully"
    assert data["contestant_last_name"] == "Smith"
    assert "timestamp" in data


def test_submit_vote_validation_error_empty_name(client):
    """Test vote submission with empty name"""
    response = client.post("/api/votes", json={"contestant_last_name": ""})
    
    # Pydantic schema validation will return 422 for missing/invalid required field
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


def test_submit_vote_validation_error_missing_field(client):
    """Test vote submission with missing field"""
    response = client.post("/api/votes", json={})
    
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


def test_submit_vote_name_normalization(client):
    """Test that names are normalized (trimmed, title case)"""
    response = client.post(
        "/api/votes",
        json={"contestant_last_name": "  smith  "}
    )
    
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["contestant_last_name"] == "Smith"


def test_submit_multiple_votes(client):
    """Test submitting multiple votes"""
    # Submit first vote
    response1 = client.post("/api/votes", json={"contestant_last_name": "Smith"})
    assert response1.status_code == status.HTTP_200_OK
    
    # Submit second vote
    response2 = client.post("/api/votes", json={"contestant_last_name": "Smith"})
    assert response2.status_code == status.HTTP_200_OK
    
    # Both should succeed
    assert response1.json()["success"] is True
    assert response2.json()["success"] is True

