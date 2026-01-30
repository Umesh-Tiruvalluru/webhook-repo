# GitHub Webhook Activity Feed - Developer Assessment Task

## Overview

This is a **webhook receiver application** built with Flask and MongoDB that captures GitHub repository events (Push, Pull Request, Merge) and displays them in a real-time activity feed UI.

The application demonstrates integration with GitHub webhooks, event processing, MongoDB storage, and dynamic UI updates with polling.

---

## Problem Statement

The task requires building two repositories:

1. **action-repo**: A GitHub repository that triggers webhooks on specific actions (Push, Pull Request, Merge)
2. **webhook-repo** (this repository): A Flask-based webhook endpoint that:
   - Receives GitHub webhook payloads
   - Extracts and transforms event data
   - Stores events in MongoDB
   - Serves a UI that displays GitHub activity in real-time

### Expected UI Output Format

**For PUSH action:**
```
Format: {author} pushed to {to_branch} on {timestamp}
Sample: "Travis" pushed to "staging" on 1st April 2021 - 9:30 PM UTC
```

**For PULL_REQUEST action:**
```
Format: {author} submitted a pull request from {from_branch} to {to_branch} on {timestamp}
Sample: "Travis" submitted a pull request from "staging" to "master" on 1st April 2021 - 9:00 AM UTC
```

**For MERGE action:**
```
Format: {author} merged branch {from_branch} to {to_branch} on {timestamp}
Sample: "Travis" merged branch "dev" to "master" on 2nd April 2021 - 12:00 PM UTC
```

---

## Project Structure

```
techstax/
├── app/
│   ├── __init__.py           # Flask app factory with /events endpoint
│   ├── extensions.py         # MongoDB PyMongo initialization
│   └── routes/
│       ├── __init__.py
│       └── webhook.py        # Webhook receiver endpoint
├── templates/
│   └── index.html           # UI template
├── static/
│   └── app.js               # Client-side event polling and rendering
├── run.py                   # Application entry point
├── requirements.txt         # Python dependencies
└── README.md               # This file
```

---

## MongoDB Schema

Events are stored in the `github_events` collection with the following schema:

```json
{
  "_id": "ObjectId",
  "request_id": "string (commit hash or PR ID)",
  "author": "string (GitHub username)",
  "action": "string (PUSH | PULL_REQUEST | MERGE)",
  "from_branch": "string (source branch)",
  "to_branch": "string (destination branch)",
  "timestamp": "string (ISO8601 UTC format)"
}
```

### Example Document

```json
{
  "_id": { "$oid": "697c9983e8e9ba3749e3f953" },
  "request_id": "d1cdc244afb57fac3a188532f30338934e030c95",
  "author": "Umesh-Tiruvalluru",
  "action": "PUSH",
  "from_branch": "main",
  "to_branch": "main",
  "timestamp": "2026-01-30T17:14:01Z"
}
```

---

## Implementation Details

### 1. Webhook Receiver Endpoint

**Endpoint:** `POST /webhook/reciever`

The webhook receiver parses GitHub webhook payloads and extracts:
- **For Push events**: Commit hash as `request_id`, pusher as `author`
- **For Pull Request events**: PR ID as `request_id`, PR creator as `author`
- **For Merge events**: Sets `action` to `MERGE` and uses `merged_at` timestamp

### 2. Event Storage

Events are stored in MongoDB using PyMongo with automatic ObjectId generation.

### 3. Events API

**Endpoint:** `GET /events`

Returns all GitHub events from MongoDB, sorted by timestamp (newest first), as JSON.

### 4. Frontend UI

- **Location**: `http://localhost:5000/`
- **Polling**: Fetches events from `/events` every 15 seconds
- **Rendering**: Displays events in human-readable format based on action type

---

## Setup Instructions

### Prerequisites

- Python 3.8+
- MongoDB (running on `localhost:27017`)
- Git
- GitHub webhook configuration

### Installation

1. **Clone the repository:**
   ```bash
   git clone <webhook-repo-url>
   cd techstax
   ```

2. **Create and activate a virtual environment:**
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Ensure MongoDB is running:**
   ```bash
   # MongoDB should be accessible at localhost:27017
   ```

5. **Run the application:**
   ```bash
   python run.py
   ```

The server will start on `http://localhost:5000/` with debug mode enabled.

---

## GitHub Webhook Configuration

### Setup on action-repo

1. Go to **Settings → Webhooks → Add webhook**
2. **Payload URL**: `https://your-domain/webhook/reciever` (or ngrok tunnel)
3. **Content type**: `application/json`
4. **Events**: Select
   - Push events
   - Pull request events
5. **Active**: Enable the webhook
6. Click **Add webhook**

### Testing Locally with ngrok

To test locally without exposing to the internet:

```bash
# Terminal 1: Start ngrok tunnel
ngrok http 5000

# Terminal 2: Use the provided ngrok URL in GitHub webhook settings
# e.g., https://abcd-1234-efgh.ngrok-free.dev/webhook/reciever
```

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Serves index.html (UI) |
| GET | `/events` | Returns all GitHub events as JSON |
| POST | `/webhook/reciever` | Receives GitHub webhook payloads |

---

## Testing

### Test Webhook Endpoint

```bash
# Test PUSH event
curl -X POST http://localhost:5000/webhook/reciever \
  -H "Content-Type: application/json" \
  -d '{
    "ref": "refs/heads/main",
    "after": "d1cdc244afb57fac3a188532f30338934e030c95",
    "pusher": {"name": "Umesh-Tiruvalluru"},
    "head_commit": {"timestamp": "2026-01-30T17:14:01Z"}
  }'

# Test PULL_REQUEST event
curl -X POST http://localhost:5000/webhook/reciever \
  -H "Content-Type: application/json" \
  -d '{
    "action": "opened",
    "pull_request": {
      "id": 123,
      "user": {"login": "Travis"},
      "head": {"ref": "feature-branch"},
      "base": {"ref": "main"},
      "updated_at": "2026-01-30T17:14:01Z",
      "merged": false
    }
  }'

# Test MERGE event
curl -X POST http://localhost:5000/webhook/reciever \
  -H "Content-Type: application/json" \
  -d '{
    "action": "closed",
    "pull_request": {
      "id": 123,
      "user": {"login": "Travis"},
      "head": {"ref": "feature-branch"},
      "base": {"ref": "main"},
      "updated_at": "2026-01-30T17:14:01Z",
      "merged_at": "2026-01-30T17:15:00Z",
      "merged": true
    }
  }'
```

### View Events via API

```bash
curl http://localhost:5000/events
```

### View UI in Browser

```
http://localhost:5000/
```

---

## Technologies Used

- **Backend**: Flask (Python web framework)
- **Database**: MongoDB with PyMongo
- **Frontend**: HTML, CSS, JavaScript (vanilla)
- **Integration**: GitHub Webhooks
- **Deployment**: ngrok (for local testing)

---git@github.com:Umesh-Tiruvalluru/webhook-repo.git

## Key Features

✅ Receives GitHub webhooks for Push, Pull Request, and Merge events  
✅ Parses and validates event payloads  
✅ Stores events in MongoDB with proper schema  
✅ Serves a dynamic UI that polls for updates every 15 seconds  
✅ Formats events in human-readable text  
✅ Handles edge cases (missing fields, different event types)  
✅ Returns proper HTTP status codes and error messages  

---

## File Descriptions

### `app/__init__.py`
Flask app factory that configures MongoDB, registers blueprints, and defines the `/events` endpoint.

### `app/routes/webhook.py`
Contains the webhook receiver endpoint that parses GitHub payloads and stores events in MongoDB.

### `app/extensions.py`
MongoDB PyMongo instance initialization.

### `templates/index.html`
HTML UI with styling for the activity feed.

### `static/app.js`
Client-side JavaScript that:
- Polls `/events` endpoint every 15 seconds
- Parses and formats event data
- Renders events as a list with human-readable descriptions

### `run.py`
Application entry point. Runs the Flask app in debug mode.

### `requirements.txt`
Python package dependencies:
- Flask
- Flask-PyMongo

