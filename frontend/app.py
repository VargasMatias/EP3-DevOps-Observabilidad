from flask import Flask, render_template_string, request
import requests
import os

app = Flask(__name__)

# URLs de los servicios de backend usando los nombres DNS de Kubernetes Service.
# Estos nombres se resuelven automáticamente por Kubernetes dentro del clúster
# si los servicios están en el mismo namespace.
BACKEND1_SERVICE_NAME = "backend1-service"
BACKEND1_PORT = "5001"
BACKEND2_SERVICE_NAME = "backend2-service"
BACKEND2_PORT = "5002"

# Construimos las URLs para los backends. Se usan os.getenv para flexibilidad,
# con los nombres de servicio de Kubernetes como valores por defecto.
BACKEND1_URL = f"http://{os.getenv('BACKEND1_SERVICE_NAME', BACKEND1_SERVICE_NAME)}:{os.getenv('BACKEND1_PORT', BACKEND1_PORT)}"
BACKEND2_URL = f"http://{os.getenv('BACKEND2_SERVICE_NAME', BACKEND2_SERVICE_NAME)}:{os.getenv('BACKEND2_PORT', BACKEND2_PORT)}"

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Microservices Demo - Data Viewer</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 40px; background-color: #f4f4f4; color: #333; }
        .container { max-width: 900px; margin: auto; background: white; padding: 30px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }
        h1 { color: #0056b3; text-align: center; margin-bottom: 30px; }
        .button-container { display: flex; justify-content: space-around; margin-bottom: 30px; }
        button { background-color: #007bff; color: white; padding: 12px 25px; border: none; border-radius: 5px; cursor: pointer; font-size: 16px; transition: background-color 0.3s ease; }
        button:hover { background-color: #0056b3; }
        .data-section { background-color: #e9ecef; border: 1px solid #dee2e6; padding: 20px; border-radius: 5px; min-height: 150px; overflow-y: auto; margin-top: 20px; }
        h2 { color: #007bff; margin-top: 20px; text-align: center; }
        pre { white-space: pre-wrap; word-wrap: break-word; }
    </style>
</head>
<body>
    <div class="container">
        <h1>Welcome to the Microservices Data Viewer!</h1>
        <div class="button-container">
            <form method="post" action="/show_posts">
                <button type="submit">Show Posts</button>
            </form>
            <form method="post" action="/show_users">
                <button type="submit">Show Users</button>
            </form>
        </div>

        {% if posts_data %}
            <h2>Latest Posts:</h2>
            <div class="data-section">
                <pre>{{ posts_data | tojson(indent=2) }}</pre>
            </div>
        {% endif %}

        {% if users_data %}
            <h2>Users:</h2>
            <div class="data-section">
                <pre>{{ users_data | tojson(indent=2) }}</pre>
            </div>
        {% endif %}

        {% if error_message %}
            <h2 style="color: red;">Error:</h2>
            <div class="data-section" style="background-color: #ffe0e0; border-color: #f5c6cb;">
                <p>{{ error_message }}</p>
            </div>
        {% endif %}
    </div>
</body>
</html>
"""

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/show_posts', methods=['POST'])
def show_posts():
    posts_data = None
    error_message = None
    try:
        response = requests.get(BACKEND1_URL + '/posts')
        response.raise_for_status() # Lanza una excepción para errores HTTP
        posts_data = response.json()
    except requests.exceptions.RequestException as e:
        error_message = f"Failed to fetch posts from Backend 1 ({BACKEND1_URL}): {e}"
    return render_template_string(HTML_TEMPLATE, posts_data=posts_data, error_message=error_message)

@app.route('/show_users', methods=['POST'])
def show_users():
    users_data = None
    error_message = None
    try:
        response = requests.get(BACKEND2_URL + '/users')
        response.raise_for_status() # Lanza una excepción para errores HTTP
        users_data = response.json()
    except requests.exceptions.RequestException as e:
        error_message = f"Failed to fetch users from Backend 2 ({BACKEND2_URL}): {e}"
    return render_template_string(HTML_TEMPLATE, users_data=users_data, error_message=error_message)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)