import io
from contextlib import contextmanager
from types import SimpleNamespace
from unittest.mock import MagicMock

from fastapi.testclient import TestClient
from reportlab.pdfgen import canvas

import main

api = TestClient(main.app)


def pdf_bytes():
    buffer = io.BytesIO()
    document = canvas.Canvas(buffer)
    document.drawString(40, 700, "DocMind stores document passages and searches them to answer user questions.")
    document.save()
    return buffer.getvalue()


def test_health_and_invalid_upload():
    assert api.get("/health").json() == {"status": "ok"}
    assert api.post("/upload", files={"file": ("bad.txt", b"test")}).status_code == 400
    assert api.post("/upload", files={"file": ("bad.pdf", b"test")}).status_code == 400
    assert api.post("/upload", files={"file": ("large.pdf", b"x" * (main.MAX_PDF_BYTES + 1))}).status_code == 413


def test_upload_and_stream(monkeypatch):
    cursor = MagicMock()

    @contextmanager
    def database():
        yield cursor

    monkeypatch.setattr(main, "database", database)
    embedding = SimpleNamespace(tolist=lambda: [0.1] * 384)
    model = MagicMock()
    model.encode.return_value = [embedding]
    monkeypatch.setattr(main, "get_embedding_model", lambda: model)
    cursor.fetchone.side_effect = [None, (1,)]
    result = api.post("/upload", files={"file": ("sample.pdf", pdf_bytes(), "application/pdf")})
    assert result.status_code == 200, result.text
    assert result.json()["chunks_stored"] == 1
    session = result.json()["session_id"]

    cursor.fetchone.side_effect = [(session,)]
    result = api.post("/upload", files={"file": ("sample.pdf", pdf_bytes(), "application/pdf")})
    assert result.json()["duplicate"] is True

    model.encode.return_value = embedding
    cursor.fetchone.side_effect = [(1,)]
    cursor.fetchall.return_value = [("DocMind searches document passages.", 1)]
    claude = MagicMock()
    claude.messages.stream.return_value.__enter__.return_value.text_stream = iter(["Document ", "search."])
    monkeypatch.setattr(main, "get_client", lambda: claude)
    result = api.post("/ask", json={"session_id": session, "question": "What does DocMind do?"})
    assert result.status_code == 200
    assert 'data: {"text": "Document "}' in result.text
    assert "data: [DONE]" in result.text


def test_missing_document(monkeypatch):
    cursor = MagicMock()
    cursor.fetchone.return_value = None

    @contextmanager
    def database():
        yield cursor

    monkeypatch.setattr(main, "database", database)
    result = api.post("/ask", json={"session_id": "unknown", "question": "Test"})
    assert result.status_code == 404
