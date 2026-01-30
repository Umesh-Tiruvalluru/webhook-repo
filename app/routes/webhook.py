from flask import Blueprint, request
from app.extensions import mongo
from datetime import datetime

webhook = Blueprint("Webhook", __name__, url_prefix="/webhook")


def extract_webhook_data(payload):
    """Extract relevant data from GitHub webhook payload and
    return a dict that matches the required MongoDB schema:

    {
      "request_id": str,
      "author": str,
      "action": "PUSH"|"PULL_REQUEST"|"MERGE",
      "from_branch": str,
      "to_branch": str,
      "timestamp": ISO8601 UTC string
    }
    """

    # Defaults
    now = datetime.utcnow().replace(microsecond=0).isoformat() + "Z"
    request_id = ""
    author = "Unknown"
    action = "UNKNOWN"
    from_branch = ""
    to_branch = ""
    timestamp = now

    # Pull Request event
    if "pull_request" in payload:
        pr = payload["pull_request"]
        request_id = str(pr.get("id", ""))
        author = pr.get("user", {}).get("login") or payload.get("sender", {}).get("login", "Unknown")
        from_branch = pr.get("head", {}).get("ref", "")
        to_branch = pr.get("base", {}).get("ref", "")

        # If PR was merged, record as MERGE and prefer merged_at timestamp
        if pr.get("merged"):
            action = "MERGE"
            timestamp = pr.get("merged_at") or pr.get("updated_at") or now
        else:
            action = "PULL_REQUEST"
            timestamp = pr.get("updated_at") or now

    # Push event (has `ref` and `after`)
    elif payload.get("ref"):
        request_id = payload.get("after", "")
        action = "PUSH"
        ref = payload.get("ref", "")
        branch = ref.split("/")[-1] if ref else ""
        from_branch = branch
        to_branch = branch
        author = payload.get("pusher", {}).get("name") or payload.get("sender", {}).get("login", "Unknown")
        timestamp = payload.get("head_commit", {}).get("timestamp") or now

    else:
        # Other/unknown events: fill best-effort fields
        request_id = str(payload.get("id", ""))
        action = payload.get("action", "UNKNOWN").upper()
        author = payload.get("sender", {}).get("login", "Unknown")
        timestamp = payload.get("created_at") or now

    return {
        "request_id": str(request_id),
        "author": author,
        "action": action,
        "from_branch": from_branch,
        "to_branch": to_branch,
        "timestamp": timestamp,
    }


@webhook.route("/reciever", methods=["POST"])
def reciever():
    if request.headers.get("Content-Type") == "application/json":
        try:
            payload = request.json
            
            # Extract webhook data
            webhook_data = extract_webhook_data(payload)
            
            # Store in MongoDB
            result = mongo.db.github_events.insert_one(webhook_data)
            
            print(f"Webhook received and stored with ID: {result.inserted_id}")
            print(f"Data: {webhook_data}")
            
            return {"status": "success", "id": str(result.inserted_id)}, 201
        except Exception as e:
            print(f"Error processing webhook: {str(e)}")
            return {"status": "error", "message": str(e)}, 400
    
    return {"status": "error", "message": "Invalid Content-Type"}, 400
