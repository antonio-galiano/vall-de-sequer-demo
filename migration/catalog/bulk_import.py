import json
import mimetypes
import os
import sys
import time
import urllib.request
import uuid

API_VERSION = "2025-01"


def require_env(name):
    value = os.environ.get(name)
    if not value:
        raise SystemExit(f"missing environment variable {name}")
    return value


def admin_graphql(store, token, query, variables=None):
    url = f"https://{store}/admin/api/{API_VERSION}/graphql.json"
    payload = json.dumps({"query": query, "variables": variables or {}}).encode("utf-8")
    request = urllib.request.Request(url, data=payload, method="POST")
    request.add_header("Content-Type", "application/json")
    request.add_header("X-Shopify-Access-Token", token)
    with urllib.request.urlopen(request) as response:
        body = json.loads(response.read().decode("utf-8"))
    if body.get("errors"):
        raise SystemExit(json.dumps(body["errors"], indent=2))
    return body["data"]


STAGED_UPLOAD = """
mutation stagedUpload($input: [StagedUploadInput!]!) {
  stagedUploadsCreate(input: $input) {
    stagedTargets { url resourceUrl parameters { name value } }
    userErrors { field message }
  }
}
"""

RUN_BULK = """
mutation runBulk($mutation: String!, $path: String!) {
  bulkOperationRunMutation(mutation: $mutation, stagedUploadPath: $path) {
    bulkOperation { id status }
    userErrors { field message }
  }
}
"""

POLL = """
query {
  currentBulkOperation(type: MUTATION) {
    id status errorCode objectCount createdAt completedAt url
  }
}
"""


def create_staged_target(store, token, filename):
    data = admin_graphql(store, token, STAGED_UPLOAD, {
        "input": [{
            "filename": filename,
            "mimeType": mimetypes.guess_type(filename)[0] or "text/jsonl",
            "httpMethod": "POST",
            "resource": "BULK_MUTATION_VARIABLES",
        }],
    })
    result = data["stagedUploadsCreate"]
    if result["userErrors"]:
        raise SystemExit(json.dumps(result["userErrors"], indent=2))
    return result["stagedTargets"][0]


def upload_file(target, path):
    boundary = uuid.uuid4().hex
    parts = []
    for parameter in target["parameters"]:
        parts.append(f"--{boundary}".encode())
        parts.append(f'Content-Disposition: form-data; name="{parameter["name"]}"'.encode())
        parts.append(b"")
        parts.append(parameter["value"].encode())
    with open(path, "rb") as handle:
        file_bytes = handle.read()
    parts.append(f"--{boundary}".encode())
    parts.append(b'Content-Disposition: form-data; name="file"; filename="variables.jsonl"')
    parts.append(b"Content-Type: text/jsonl")
    parts.append(b"")
    parts.append(file_bytes)
    parts.append(f"--{boundary}--".encode())
    payload = b"\r\n".join(parts)
    request = urllib.request.Request(target["url"], data=payload, method="POST")
    request.add_header("Content-Type", f"multipart/form-data; boundary={boundary}")
    urllib.request.urlopen(request).read()


def read_mutation(graphql_path):
    with open(graphql_path, encoding="utf-8") as handle:
        return handle.read()


def main():
    if len(sys.argv) < 2:
        raise SystemExit("usage: bulk_import.py <products.jsonl>")
    jsonl_path = sys.argv[1]
    graphql_path = os.path.join(os.path.dirname(__file__), "product_set.graphql")

    store = require_env("SHOPIFY_STORE")
    token = require_env("SHOPIFY_ADMIN_TOKEN")

    target = create_staged_target(store, token, os.path.basename(jsonl_path))
    upload_file(target, jsonl_path)
    staged_path = next(p["value"] for p in target["parameters"] if p["name"] == "key")

    data = admin_graphql(store, token, RUN_BULK, {
        "mutation": read_mutation(graphql_path),
        "path": staged_path,
    })
    run = data["bulkOperationRunMutation"]
    if run["userErrors"]:
        raise SystemExit(json.dumps(run["userErrors"], indent=2))
    print(f"bulk operation {run['bulkOperation']['id']} started", file=sys.stderr)

    while True:
        status = admin_graphql(store, token, POLL)["currentBulkOperation"]
        print(f"status {status['status']} objects {status['objectCount']}", file=sys.stderr)
        if status["status"] in ("COMPLETED", "FAILED", "CANCELED"):
            print(json.dumps(status, indent=2))
            break
        time.sleep(5)


if __name__ == "__main__":
    main()
