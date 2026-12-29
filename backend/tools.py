"""Read-only evidence for the synthetic orders API."""

REQUESTS = [
    {"request_id": "req-017", "version": "v2", "status": 403, "denied_scope": "orders:read"},
    {"request_id": "req-021", "version": "v1", "status": 403, "reason": "ip_not_allowed"},
]

DOCUMENTS = [
    {"id": "orders-v1", "version": "v1", "required_scopes": []},
    {"id": "orders-v2", "version": "v2", "required_scopes": ["orders:read"]},
]


def get_request(request_id: str) -> dict:
    for request in REQUESTS:
        if request["request_id"] == request_id:
            return request
    return {"error": "request_not_found"}

def search_docs(version: str) -> dict:
    for doc in DOCUMENTS:
        if doc["version"] == version:
            return doc
    return {"error": "document_not_found"}

TOOLS = {
    "get_request": get_request,
    "search_docs": search_docs,
}

TOOL_PARAMS = {
    "get_request": "request_id",
    "search_docs": "version",
}