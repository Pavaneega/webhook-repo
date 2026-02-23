from flask import Flask, request, jsonify, render_template
from pymongo import MongoClient
from datetime import datetime
import os
import traceback

app = Flask(__name__)

# MongoDB Connection
client = MongoClient(os.environ.get("MONGO_URI", "mongodb://localhost:27017/"))
db = client.get_database("github")
collection = db.get_collection("events")


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/webhook", methods=["POST"])
def webhook():
    # Basic validation + robust error handling and logging
    if not request.is_json:
        app.logger.warning("Received non-JSON webhook request")
        return jsonify({"error": "Expected application/json"}), 400

    data = request.get_json()
    event = request.headers.get("X-GitHub-Event")

    if not event:
        app.logger.warning("Missing X-GitHub-Event header")
        return jsonify({"error": "Missing X-GitHub-Event header"}), 400

    try:
        if event == "push":
            commit_hash = data.get("after")
            pusher = data.get("pusher", {}).get("name")
            ref = data.get("ref", "")

            if not commit_hash or not pusher:
                app.logger.warning("Push event missing required fields: %s", data)
                return jsonify({"error": "Malformed push payload"}), 400

            doc = {
                "_id": commit_hash,
                "author": pusher,
                "action": "PUSH",
                "from_branch": None,
                "to_branch": ref.split("/")[-1] if ref else None,
                "timestamp": datetime.utcnow().strftime("%d %B %Y - %I:%M %p UTC")
            }

            collection.update_one({"_id": doc["_id"]}, {"$set": doc}, upsert=True)
            app.logger.info("Stored push event: %s", doc["_id"])

        elif event == "pull_request":
            action_type = data.get("action")
            pr = data.get("pull_request", {})

            if action_type == "opened":
                number = data.get("number")
                if number is None or not pr:
                    app.logger.warning("Pull request opened payload missing fields: %s", data)
                    return jsonify({"error": "Malformed pull_request payload"}), 400

                doc = {
                    "_id": str(number),
                    "author": pr.get("user", {}).get("login"),
                    "action": "PULL_REQUEST",
                    "from_branch": pr.get("head", {}).get("ref"),
                    "to_branch": pr.get("base", {}).get("ref"),
                    "timestamp": datetime.utcnow().strftime("%d %B %Y - %I:%M %p UTC")
                }

                collection.update_one({"_id": doc["_id"]}, {"$set": doc}, upsert=True)
                app.logger.info("Stored pull_request opened: %s", doc["_id"])

            elif action_type == "closed" and pr.get("merged"):
                number = data.get("number")
                doc = {
                    "_id": f"{number}_merge",
                    "author": pr.get("user", {}).get("login"),
                    "action": "MERGE",
                    "from_branch": pr.get("head", {}).get("ref"),
                    "to_branch": pr.get("base", {}).get("ref"),
                    "timestamp": datetime.utcnow().strftime("%d %B %Y - %I:%M %p UTC")
                }

                collection.update_one({"_id": doc["_id"]}, {"$set": doc}, upsert=True)
                app.logger.info("Stored merged pull request: %s", doc["_id"])

        else:
            app.logger.info("Unhandled event type: %s", event)

        return jsonify({"status": "success"})

    except Exception:
        tb = traceback.format_exc()
        app.logger.error("Error processing webhook: %s", tb)
        return jsonify({"error": "internal server error"}), 500


@app.route("/events", methods=["GET"])
def get_events():
    events = list(collection.find())
    for e in events:
        e["_id"] = str(e["_id"])
    return jsonify(events)


if __name__ == "__main__":
    app.run(port=5000, debug=True)