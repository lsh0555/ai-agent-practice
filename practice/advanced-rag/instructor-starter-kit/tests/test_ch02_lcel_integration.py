
"""Chapter 02 LCEL integration tests."""

import json

import pytest
from fastapi.testclient import TestClient
from langchain_core.messages import AIMessage
from langchain_core.runnables import RunnableLambda

import api.index as poc

from chains.rag_chain import (
    build_rag_chain,
    validate_sources,
)
from tests.offline_helpers import (
    TOKEN,
    offline,
    upstream,
)


EVIDENCE = [
    {
        "id": "FALL-01",
        "source": "synthetic.pdf",
        "page": 1,
        "content": "Synthetic quantity: 8",
        "similarity": 0.9,
    }
]

HEADERS = {
    "Authorization": "Bearer " + TOKEN
}


@pytest.fixture(autouse=True)
def clean_environment(monkeypatch):
    monkeypatch.setenv("RAG_DB_BACKEND", "rest")

    for key in (
        "RAG_DATA_MODE",
        "ONLINE_INGEST_MODE",
        "RETRIEVAL_RPC",
    ):
        monkeypatch.delenv(key, raising=False)


def live_query(question="safety equipment"):
    return TestClient(poc.app).post(
        "/api/query",
        json={
            "question": question,
            "live": True,
        },
        headers=HEADERS,
    )


# 1. Normal response and citation preservation
def test_normal_answer(upstream):
    response = live_query()

    assert response.status_code == 200

    data = response.json()

    assert data["mode"] == "LIVE"
    assert data["answer"]
    assert data["abstained"] is False
    assert data["citation_ids"]

    candidates = {
        item["id"]
        for item in data["sources"]
    }

    assert set(data["citation_ids"]) <= candidates

    assert all(
        item["source"] and item["page"] > 0
        for item in data["sources"]
    )

    assert data["usage"]["llm_calls"] == 1
    assert len(upstream.chat_req) == 1


# 2. Reject an unknown citation
def test_unknown_source_rejected():
    payload = {
        "answer": "8 [\ucd9c\ucc98: UNKNOWN]",
        "sources": ["UNKNOWN"],
        "abstained": False,
    }

    model = RunnableLambda(
        lambda _: AIMessage(
            content=json.dumps(
                payload,
                ensure_ascii=False,
            )
        )
    )

    chain = build_rag_chain(model)

    result = chain.invoke({
        "system": "Use evidence only.",
        "payload": {
            "role": "prevention",
            "question": "Quantity?",
            "evidence": EVIDENCE,
        },
    })

    with pytest.raises(
        ValueError,
        match="unknown evidence ID",
    ):
        validate_sources(
            result["parsed"],
            EVIDENCE,
        )


# 3. Empty evidence must not call the model
def test_empty_evidence_no_model(
    monkeypatch,
    upstream,
):
    monkeypatch.setattr(
        poc,
        "retrieve",
        lambda state: {
            "evidence": [],
            "usage": {
                "embedding_calls": 0,
                "llm_calls": 0,
            },
        },
    )

    response = live_query()

    assert response.status_code == 200

    data = response.json()

    assert data["abstained"] is True
    assert data["sources"] == []
    assert data["citation_ids"] == []
    assert data["usage"]["llm_calls"] == 0
    assert len(upstream.chat_req) == 0


# 4. Personal account/schema mismatch
def test_account_schema_mismatch(
    monkeypatch,
    upstream,
):
    monkeypatch.setenv(
        "RAG_DB_BACKEND",
        "personal",
    )

    monkeypatch.setenv(
        "DB_USER",
        "ax2_test_user",
    )

    monkeypatch.setenv(
        "DB_SCHEMA",
        "ax2_other",
    )

    response = live_query()

    assert response.status_code == 503
    assert len(upstream.emb_req) == 0
    assert len(upstream.chat_req) == 0


# 5. LIVE request limit
def test_live_request_limit(
    monkeypatch,
    upstream,
):
    monkeypatch.setenv(
        "LIVE_MAX_REQUESTS",
        "1",
    )

    first = live_query()

    assert first.status_code == 200

    second = live_query()

    assert second.status_code == 429
    assert len(upstream.emb_req) == 1
    assert len(upstream.chat_req) == 1


# 6. Model failure must not retry
def test_model_failure_no_retry(upstream):
    upstream.chat = 500

    response = live_query()

    assert response.status_code == 503
    assert len(upstream.chat_req) == 1
    assert upstream.created["chat"]["max_retries"] == 0
    assert "X-Trace-Id" in response.headers
