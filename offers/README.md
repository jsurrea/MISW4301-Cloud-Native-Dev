# Offer Management

Este proyecto es un microservicio de gestión de ofertas. La aplicación permite a los usuarios crear, editar, eliminar y ver ofertas. La aplicación también permite a los usuarios ver las ofertas de otros usuarios.

## Índice

1. [Estructura](#estructura)
2. [Ejecución](#ejecución)
3. [Uso](#uso)
4. [Pruebas](#pruebas)
5. [Otras caracteristicas](#Otras Características (opcional))
6. [Autor](#autor)

## Estructura

```plaintext
├── Dockerfile # Configuración del contenedor Docker para este microservicio
├── Pipfile # Dependencias gestionadas con pipenv
├── Pipfile.lock # Archivo de bloqueo de dependencias
├── README.md # Documentación del microservicio
├── src # Código fuente del microservicio
│   ├── __init__.py # Inicialización del módulo
│   ├── auth.py # Gestión de autenticación
│   ├── blueprints # Definición de las rutas y controladores de la API
│   │   ├── __init__.py
│   │   └── offers.py # Rutas relacionadas con ofertas
│   ├── commands # Lógica de negocio estructurada en comandos
│   │   ├── __init__.py
│   │   ├── base_command.py # Clase base para los comandos
│   │   ├── create_offer.py # Comando para crear una oferta
│   │   ├── delete_offer.py # Comando para eliminar una oferta
│   │   ├── get_offer.py # Comando para obtener una oferta específica
│   │   ├── get_offers.py # Comando para listar ofertas
│   │   └── reset_database.py # Comando para restablecer la base de datos
│   ├── errors # Manejo de errores personalizados
│   │   ├── __init__.py
│   │   └── errors.py
│   ├── main.py # Punto de entrada del microservicio
│   ├── models # Definición de modelos de base de datos
│   │   ├── __init__.py
│   │   ├── model.py # Modelo base para la base de datos
│   │   └── offer.py # Modelo de la entidad 'Offer'
│   └── session.py # Gestión de sesiones de base de datos`
├── tests # Pruebas unitarias
```

## Ejecución

Empiece configurando `pipenv` y activando el entorno virtual:

```bash
cd offers
pipenv shell
pipenv install
```

Seguidamente, configure las variables de entorno necesarias creando un archivo `.env.development` en el directorio raíz del proyecto. Puede usar como base el archivo `.env.template`. Las variables de entorno necesarias son:

- `DB_USER` es el usuario de la base de datos Postgres.
- `DB_PASSWORD` es la contraseña de la base de datos Postgres.
- `DB_HOST` es el host de la base de datos Postgres.
- `DB_PORT` es el puerto de la base de datos Postgres.
- `DB_NAME` es el nombre de la base de datos Postgres.
- `USERS_PATH` es la URL utilizada para acceder a los endpoints de usuarios.

Finalmente, ejecute el microservicio con el siguiente comando:

```bash
FLASK_APP=./src/main.py flask run -h 0.0.0.0 -p 3003
```

También puede ejecutar el microservicio en un contenedor Docker. Para ello, ejecute los siguientes comandos:

```bash
docker build . -t offers
docker run -p 3003:3003 offers
```

## Uso

### 1. Creación de oferta

Crea una oferta asociada al usuario al que pertenece el token.

- **Método:** `POST`
- **Ruta:** `/offers`
- **Encabezados:**
  - `Authorization: Bearer token`
- **Cuerpo:**

```json
{
  "postId": "id de la publicación",
  "description": "descripción del paquete a llevar",
  "size": "LARGE|MEDIUM|SMALL",
  "fragile": "booleano que indica si es un paquete delicado o no",
  "offer": "valor en dólares de la oferta para llevar el paquete"
}
```

- **Respuestas:**
  - `401`: El token no es válido o está vencido.
  - `403`: No hay token en la solicitud.
  - `400`: En el caso que alguno de los campos no esté presente en la solicitud, o no tengan el formato esperado.
  - `412`: En el caso que los valores no estén entre lo esperado, por ejemplo el tamaño del paquete no sea válido, o la oferta sea negativa.
  - `201`: En el caso que la oferta se haya creado con éxito.
  ```json
  {
  "id": "id de la oferta",
  "userId": "id del usuario que creo la oferta",
  "createdAt": "fecha y hora de creación del trayecto en formato ISO"
  }
  ```

### 2. Ver y filtrar ofertas

- **Método:** `GET`
- **Ruta:** `/offers?post={postId}&owner={id|me}`
- **Encabezados:**
  - `Authorization: Bearer token`
- **Respuestas:**
  - `401`: El token no es válido o está vencido..
  - `403`: No hay token en la solicitud.
  - `400`: En el caso que alguno de los campos de búsqueda no tenga el formato esperado..
  - `200`: Listado de ofertas que corresponden a la búsqueda.
  ```json
  [
    {
        "id": "id de la oferta",
        "postId": "id de la publicación",
        "description": "descripción del paquete a llevar",
        "size": "LARGE ó MEDIUM ó SMALL",
        "fragile" : "booleano que indica si es un paquete delicado o no",
        "offer": "valor en dólares de la oferta para llevar el paquete",
        "createdAt": "fecha de creación de la publicación en formato ISO",
        "userId": "id del usuario que creo la oferta"
    }
  ]
  ```

### 3. Consultar una oferta

- **Método:** `GET`
- **Ruta:** `/offers/{id}`
- **Encabezados:**
  - `Authorization: Bearer token`
- **Respuestas:**
  - `401`: El token no es válido o está vencido.
  - `403`: No hay token en la solicitud.
  - `400`: El id no es un valor string con formato uuid.
  - `404`: La oferta con ese id no existe.
  - `200`: Oferta que corresponde al identificador.
  ```json
  {
    "id": "id de la oferta",
    "postId": "id de la publicación",
    "description": "descripción del paquete a llevar",
    "size": "LARGE ó MEDIUM ó SMALL",
    "fragile" : "booleano que indica si es un paquete delicado o no",
    "offer": "valor en dólares de la oferta para llevar el paquete",
    "createdAt": "fecha de creación de la publicación en formato ISO",
    "userId": "id del usuario que creo la oferta",
  }
  ```
### 4. Eliminar oferta

- **Método:** `DELETE`
- **Ruta:** `/offers/{id}`
- **Encabezados:**
  - `Authorization: Bearer token`
- **Respuestas:**
  - `401`: El token no es válido o está vencido.
  - `403`: No hay token en la solicitud.
  - `400`: El id no es un valor string con formato uuid.
  - `404`: La oferta con ese id no existe.
  - `200`: La oferta fue eliminada.
  ```json
  {
    "msg": "la oferta fue eliminada"
  }
  ```

### 5. Consulta de salud del servicio

- **Método:** `GET`
- **Ruta:** `/offers/ping`
- **Respuestas:**
  - `200`: Servicio activo (`pong`).

### 6. Restablecer base de datos

- **Método:** `POST`
- **Ruta:** `/offers/reset`
- **Respuestas:**
  - `200`: Todos los datos fueron eliminados.
  ```json
  {
    "msg": "Todos los datos fueron eliminados"
  }
  ```

## Pruebas

Ejecute las pruebas unitarias de la siguiente manera:

```bash
pytest --cov-fail-under=70 --cov=src --cov-report=html
```

Esto generará un informe de cobertura en HTML en el directorio `htmlcov`. Abra el archivo `index.html` en su navegador para ver el informe de cobertura.

## Otras Características

Este microservicio requiere una instancia activa del microsservicio de usuarios para funcionar correctamente. Asegúrese de que el microservicio de usuarios esté en ejecución antes de iniciar este microservicio y configure las variables de entorno adecuadas.

## Autor

[Daniel Villar González](https://github.com/danielvillarg) - <d.villarg@uniandes.edu.co>
