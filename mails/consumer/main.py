import os
import json
import requests

resend_api_key = os.getenv('RESEND_API_KEY')

def process_email_task(request):    
    # Decodificar datos
    try:
        email_data = request.get_json()
    except:
        return ('Formato JSON inválido', 400, {'Content-Type': 'text/plain'})
    
    # Validar campos
    required_fields = {"to", "from", "subject", "body"}
    if not required_fields.issubset(email_data):
        error = json.dumps({"error": "Datos incompletos"})
        return (error, 400, {'Content-Type': 'application/json'})

    # Construir payload para Resend
    payload = {
        "from": email_data["from"],
        "to": email_data["to"],
        "subject": email_data["subject"],
        "html": email_data["body"]
    }
    
    # Enviar correo
    try:
        response = requests.post(
            "https://api.resend.com/emails",
            headers={
                "Authorization": f"Bearer {resend_api_key}",
                "Content-Type": "application/json"
            },
            json=payload
        )
        response.raise_for_status()  # Lanza error para códigos 4xx/5xx
    except Exception as e:
        # Cloud Tasks reintentará automáticamente
        raise RuntimeError(f"Error Resend: {str(e)}") from e

    # Respuesta exitosa
    success_response = json.dumps({"message": "Correo enviado"})
    return (success_response, 200, {'Content-Type': 'application/json'})