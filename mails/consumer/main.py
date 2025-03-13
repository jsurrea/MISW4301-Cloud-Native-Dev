import os
import json
import requests

mailjet_api_key = os.getenv('MAILJET_API_KEY')
mailjet_secret_key = os.getenv('MAILJET_SECRET_KEY')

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

    payload = {
        "Messages": [
            {
                "From": {
                    "Email": email_data["from"],
                    "Name": "TRUE NATIVE DEVELOPMENT TEAM"
                },
                "To": [
                    {
                        "Email": email_data["to"]
                    }
                ],
                "Subject": email_data["subject"],
                "HTMLPart": email_data["body"]
            }
        ]
	}
    
    # Enviar correo
    try:
        response = requests.post(
            "https://api.mailjet.com/v3.1/send",
            auth=(mailjet_api_key, mailjet_secret_key),
            headers={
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