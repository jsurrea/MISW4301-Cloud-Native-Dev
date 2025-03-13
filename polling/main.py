import requests

def polling(request):

    data = request.get_json()
    webhook = data.get('webhook', None)
    objective = data.get('objective', None)

    response = logic(webhook, objective)

    return response
    


def logic(webhook, objective):

    switch_dict = {
        'GET': requests.get,
        'POST': requests.post,
        'PUT': requests.put,
        'DELETE': requests.delete,
        'PATCH': requests.patch
    }
    
    if not webhook or 'method' not in webhook or 'url' not in webhook or 'successCode' not in webhook:
        return "Webhook missing required fields", 400
    
    if not objective or 'method' not in objective or 'url' not in objective or 'waitCode' not in objective:
        return "Objective missing required fields", 400
    
    if not isinstance(webhook['method'], str) or not isinstance(webhook['url'], str) or not isinstance(webhook['successCode'], int) or webhook['method'] not in switch_dict:
        return "Webhook parameters are not valid", 400
    
    if not isinstance(objective['method'], str) or not isinstance(objective['url'], str) or not isinstance(objective['waitCode'], int) or objective['method'] not in switch_dict:
        return "Objective parameters are not valid", 400

    try:
        http_operation = switch_dict[objective['method']]
        response_polling = http_operation(url = objective['url'], headers = objective.get('headers', None))

        if response_polling.status_code == objective['waitCode']:
            return f"Wait code {response_polling.status_code} reached", 400
        
        response_polling_body = response_polling.json()

        webhook_body = {
            "code": response_polling.status_code,
            "data": response_polling_body
        }

        webhook_operation = switch_dict[webhook['method']]
        response_webhook = webhook_operation(url = webhook['url'], headers = webhook.get('headers', None), json = webhook_body)

        if response_webhook.status_code  != webhook['successCode']:
            return f"Webhook failed with status code {response_webhook.status_code}", 400
        
        return f"Webhook success with status code {response_webhook.status_code}", 200

    except Exception as e:
        return f"An error occurred: {str(e)}", 500
    


    

    
