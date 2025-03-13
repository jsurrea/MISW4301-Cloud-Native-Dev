# Credit Cards Management

Este proyecto es un microservicio de gestión de tarjetas de crédito. La aplicación permite a los usuarios agregar, listar y actualizar el estado de sus tarjetas de crédito de manera segura. Además, incluye endpoints para la verificación del estado del servicio y la limpieza de la base de datos.

## Índice

1. [Estructura](#estructura)
2. [Ejecución](#ejecución)
3. [Uso](#uso)
4. [Pruebas](#pruebas)
5. [Otras características](#otras-características)
6. [Autor](#autor)

## Estructura

```plaintext
├── Dockerfile # Configuración del contenedor Docker para este microservicio
├── Pipfile # Dependencias gestionadas con pipenv
├── Pipfile.lock # Archivo de bloqueo de dependencias
├── README.md # Documentación del microservicio
└── src # Código fuente del microservicio
    ├── __init__.py # Inicialización del módulo
    ├── auth.py # Gestión de autenticación
    ├── blueprints # Definición de las rutas y controladores de la API
    │   ├── __init__.py
    │   └── credit_cards.py # Rutas relacionadas con tarjetas de crédito
    ├── commands # Lógica de negocio estructurada en comandos
    │   ├── __init__.py
    │   ├── create_credit_card.py # Comando para agregar una tarjeta de crédito
    │   ├── list_credit_cards.py # Comando para listar tarjetas de crédito
    │   ├── update_credit_card_status.py # Comando para actualizar el estado de una tarjeta
    │   └── reset_database.py # Comando para restablecer la base de datos
    ├── errors # Manejo de errores personalizados
    │   ├── __init__.py
    │   └── errors.py
    ├── main.py # Punto de entrada del microservicio
    ├── models # Definición de modelos de base de datos
    │   ├── __init__.py
    │   ├── model.py # Modelo base para la base de datos
    │   └── credit_card.py # Modelo de la entidad 'CreditCard'
    └── session.py # Gestión de sesiones de base de datos
```

## Ejecución

### Generar Service Account Key

Para ejecutar este microservicio, necesitas un archivo JSON con las credenciales de un _service account_ de Google Cloud. Utiliza el siguiente comando para generar un archivo JSON `service-account.json` con las credenciales necesarias:

```bash
gcloud iam service-accounts keys create service-account.json --iam-account=clouddevs-cards-producer@s202511-proyecto-grupo2.iam.gserviceaccount.com
```

### **Ejecutar localmente**

Empieza configurando `pipenv` y activando el entorno virtual:

```bash
cd credit-cards
pipenv shell
pipenv install
```

Configura las variables de entorno necesarias creando un archivo `.env.development` en el directorio raíz del proyecto. Puedes usar como base el archivo `.env.template`. Las variables de entorno necesarias son:

- `DB_USER`: Usuario de la base de datos Postgres.
- `DB_PASSWORD`: Contraseña de la base de datos Postgres.
- `DB_HOST`: Host de la base de datos Postgres.
- `DB_PORT`: Puerto de la base de datos Postgres.
- `DB_NAME`: Nombre de la base de datos Postgres.
- `SECRET_TOKEN`: Token secreto utilizado para validar solicitudes protegidas.
- `USERS_PATH`: URL del microservicio de usuarios.
- `TRUE_NATIVE_PATH`: URL del microservicio de verificación de tarjetas.
- `EMAIL_PATH`: URL del microservicio de envío de correos.

Finalmente, ejecuta el microservicio con el siguiente comando:

```bash
FLASK_APP=./src/main.py flask run -h 0.0.0.0 -p 3007
```

### **Ejecutar en Docker**

Para ejecutar el microservicio en un contenedor Docker, usa los siguientes comandos:

```bash
docker build . -t credit-cards
docker run -p 3007:3007 credit-cards
```

## Uso

### **1. Creación de tarjeta de crédito**

Crea una tarjeta de crédito asociada al usuario autenticado.

- **Método:** `POST`
- **Ruta:** `/credit-cards`
- **Encabezados:**
  - `Authorization: Bearer token`
- **Cuerpo:**
  ```json
  {
    "cardNumber": "4111111111111111",
    "cvv": "123",
    "expirationDate": "12/27",
    "cardHolderName": "Usuario de Prueba"
  }
  ```
- **Respuestas:**
  - `401`: Token inválido o vencido.
  - `403`: No hay token en la solicitud.
  - `400`: Alguno de los campos es inválido.
  - `409`: La tarjeta ya fue almacenada anteriormente.
  - `412`: La tarjeta está vencida.
  - `201`: Tarjeta creada con éxito.
    ```json
    {
      "id": "id de la tarjeta",
      "userId": "id del usuario que creó la tarjeta",
      "createdAt": "fecha y hora de creación en formato ISO"
    }
    ```

### **2. Listado de tarjetas de crédito**

Retorna todas las tarjetas asociadas al usuario autenticado.

- **Método:** `GET`
- **Ruta:** `/credit-cards`
- **Encabezados:**
  - `Authorization: Bearer token`
- **Respuestas:**
  - `401`: Token inválido o vencido.
  - `403`: No hay token en la solicitud.
  - `200`: Listado de tarjetas del usuario.
    ```json
    [
      {
        "id": "id de la tarjeta",
        "userId": "id del usuario",
        "lastFourDigits": "últimos 4 dígitos de la tarjeta",
        "issuer": "nombre del emisor de la tarjeta",
        "status": "POR_VERIFICAR | RECHAZADA | APROBADA",
        "createdAt": "fecha en formato ISO",
        "updatedAt": "última modificación en formato ISO"
      }
    ]
    ```

### **3. Actualización del estado de una tarjeta**

Actualiza el estado de una tarjeta de crédito.

- **Método:** `PATCH`
- **Ruta:** `/credit-cards/status`
- **Encabezados:**
  - `Authorization: Bearer SECRET_TOKEN`
- **Cuerpo:**
  ```json
  {
    "RUV": "registro único de verificación",
    "createdAt": "fecha de creación",
    "transactionIdentifier": "valor único definido por el cliente",
    "status": "APROBADA | RECHAZADA"
  }
  ```
- **Respuestas:**
  - `400`: Error en la solicitud.
  - `200`: Estado actualizado con éxito.
    ```json
    {
      "msg": "El estado de la tarjeta ha sido actualizado"
    }
    ```

### **4. Consulta de salud del servicio**

Usado para verificar si el servicio está activo.

- **Método:** `GET`
- **Ruta:** `/credit-cards/ping`
- **Respuestas:**
  - `200`: Servicio activo (`pong`).

### **5. Restablecer base de datos**

Limpia completamente la base de datos del servicio.

- **Método:** `POST`
- **Ruta:** `/credit-cards/reset`
- **Respuestas:**
  - `200`: Base de datos restablecida.
    ```json
    {
      "msg": "Todos los datos fueron eliminados"
    }
    ```

## Pruebas

Para ejecutar las pruebas unitarias, usa:

```bash
pytest --cov-fail-under=70 --cov=src --cov-report=html
```

Esto generará un informe de cobertura en HTML en el directorio `htmlcov`. Abre el archivo `index.html` en tu navegador para ver el reporte.

## Otras Características

- Este microservicio requiere autenticación mediante token para la mayoría de sus operaciones.
- La actualización del estado de las tarjetas se realiza mediante un **token secreto** (`SECRET_TOKEN`) definido en las variables de entorno.
- Asegúrate de que la base de datos esté en ejecución antes de iniciar el microservicio.

## Autor

[Juan Sebastian Urrea Lopez](https://github.com/jsurrea) - <js.urrea@uniandes.edu.co>
