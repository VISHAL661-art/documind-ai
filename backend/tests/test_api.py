import io
import pytest


def test_health_endpoint(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "DocuMind" in data["app_name"]
    assert "indexed_documents" in data


def test_upload_invalid_extension(client):
    files = {"file": ("test.txt", io.BytesIO(b"Hello world"), "text/plain")}
    response = client.post("/api/documents/upload", files=files)
    assert response.status_code == 400
    assert "Invalid file extension" in response.json()["detail"]


def test_upload_and_delete_pdf_flow(client, sample_pdf_bytes):
    # 1. Upload sample PDF
    files = {"file": ("integration_test.pdf", io.BytesIO(sample_pdf_bytes), "application/pdf")}
    upload_res = client.post("/api/documents/upload", files=files)
    assert upload_res.status_code == 200
    upload_data = upload_res.json()
    assert upload_data["status"] == "success"
    doc_id = upload_data["document"]["doc_id"]
    assert upload_data["document"]["page_count"] == 3

    # 2. Upload duplicate PDF (should detect existing without failure)
    files_dup = {"file": ("integration_test.pdf", io.BytesIO(sample_pdf_bytes), "application/pdf")}
    dup_res = client.post("/api/documents/upload", files=files_dup)
    assert dup_res.status_code == 200
    assert dup_res.json()["already_indexed"] is True

    # 3. List documents
    list_res = client.get("/api/documents")
    assert list_res.status_code == 200
    doc_ids = [d["doc_id"] for d in list_res.json()["documents"]]
    assert doc_id in doc_ids

    # 4. Ask a question via /api/chat/query
    chat_payload = {
        "query": "What is the security policy regarding untrusted content?",
        "doc_id": doc_id,
        "top_k": 3,
        "similarity_threshold": 0.20,
    }
    chat_res = client.post("/api/chat/query", json=chat_payload)
    assert chat_res.status_code == 200
    chat_data = chat_res.json()
    assert len(chat_data["citations"]) > 0
    assert chat_data["citations"][0]["page_number"] in [1, 2, 3]

    # 5. Clear chat
    clear_res = client.post("/api/chat/clear")
    assert clear_res.status_code == 200

    # 6. Delete document
    del_res = client.delete(f"/api/documents/{doc_id}")
    assert del_res.status_code == 200
    assert del_res.json()["status"] == "success"

    # 7. Confirm document deleted
    list_res_after = client.get("/api/documents")
    doc_ids_after = [d["doc_id"] for d in list_res_after.json()["documents"]]
    assert doc_id not in doc_ids_after
