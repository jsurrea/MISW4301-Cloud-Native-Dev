import os
import json
from flask import Flask, request, jsonify
from google.cloud import tasks_v2

app = Flask(__name__)

# URL de la Cloud Function consumidora
location_id = os.environ.get('LOCATION_ID', '')
project_id = os.environ.get('PROJECT_ID', '')
queue_id = os.environ.get('QUEUE_ID', '')
consumer_url = f"https://us-central1-{project_id}.cloudfunctions.net/consumidor-correo"

client = tasks_v2.CloudTasksClient()

@app.route('/mail/send-email', methods=['POST'])
def enqueue_email():
    # Validar campos
    data = request.get_json()
    required_fields = ["to", "from", "subject", "body"]
    if not all(field in data for field in required_fields):
        return jsonify({"error": "Faltan campos requeridos"}), 400

    # Configurar Cloud Tasks
    parent = client.queue_path(project_id, location_id, queue_id)

    # Crear tarea
    task = {
        'http_request': {
            'http_method': tasks_v2.HttpMethod.POST,
            'url': consumer_url,
            'headers': {'Content-Type': 'application/json'},
            'body': json.dumps(data).encode("utf-8") # Convertir a Bytes para Cloud Tasks
        }
    }

    # Encolar
    created_task = client.create_task(request={"parent": parent, "task": task})
    return jsonify({"message": "Tarea encolada", "task_id": created_task.name}), 200


@app.route('/mail/ping', methods=['GET'])
def ping():
    return jsonify({"message": "pong"}), 200


if __name__ == "__main__":
    app.run(host='0.0.0.0', port=4001, debug=True)
