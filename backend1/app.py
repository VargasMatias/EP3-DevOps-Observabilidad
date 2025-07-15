from flask import Flask, jsonify
import requests

app = Flask(__name__)

JSONPLACEHOLDER_API_URL = "https://jsonplaceholder.typicode.com"

@app.route('/posts')
def get_posts():
    try:
        response = requests.get(f"{JSONPLACEHOLDER_API_URL}/posts")
        response.raise_for_status()
        return jsonify(response.json())
    except requests.exceptions.RequestException as e:
        return jsonify({"error": f"Failed to fetch posts: {e}"}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001)