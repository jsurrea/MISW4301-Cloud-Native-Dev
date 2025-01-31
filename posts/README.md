# Post Management

Este proyecto es un microservicio de gestión de publicaciones. La aplicación permite a los usuarios crear, editar, eliminar y ver publicaciones. La aplicación también permite a los usuarios ver las publicaciones de otros usuarios.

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
│   │   └── posts.py # Rutas relacionadas con publicaciones
│   ├── commands # Lógica de negocio estructurada en comandos
│   │   ├── __init__.py
│   │   ├── base_command.py # Clase base para los comandos
│   │   ├── create_post.py # Comando para crear una publicación
│   │   ├── delete_post.py # Comando para eliminar una publicación
│   │   ├── get_post.py # Comando para obtener una publicación específica
│   │   ├── get_posts.py # Comando para listar publicaciones
│   │   └── reset_database.py # Comando para restablecer la base de datos
│   ├── errors # Manejo de errores personalizados
│   │   ├── __init__.py
│   │   └── errors.py
│   ├── main.py # Punto de entrada del microservicio
│   ├── models # Definición de modelos de base de datos
│   │   ├── __init__.py
│   │   ├── model.py # Modelo base para la base de datos
│   │   └── post.py # Modelo de la entidad 'Post'
│   └── session.py # Gestión de sesiones de base de datos`
├── tests # Pruebas unitarias
```

## Ejecución

Empiece configurando `pipenv` y activando el entorno virtual:

```bash
cd posts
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
FLASK_APP=./src/main.py flask run -h 0.0.0.0 -p 3001
```

También puede ejecutar el microservicio en un contenedor Docker. Para ello, ejecute los siguientes comandos:

```bash
docker build . -t posts
docker run -p 3001:3001 posts
```

## Uso

### 1. Creación de publicación

Crea una publicación asociada al usuario al que pertenece el token.

- **Método:** `POST`
- **Ruta:** `/posts`
- **Encabezados:**
  - `Authorization: Bearer token`
- **Cuerpo:**

```json
{
  "routeId": "id del trayecto",
  "expireAt": "fecha y hora máxima en que se recibirán ofertas en formato ISO"
}
```

- **Respuestas:**
  - `401`: El token no es válido o está vencido.
  - `403`: No hay token en la solicitud.
  - `400`: Alguno de los campos está ausente o con formato incorrecto.
  - `412`: La fecha de expiración no es válida.
  ```json
  {
    "msg": "La fecha expiración no es válida"
  }
  ```
  - `201`: Publicación creada con éxito.
  ```json
  {
    "id": "id de la publicación",
    "userId": "id del usuario que creó la publicación",
    "createdAt": "fecha y hora de creación de la publicación en formato ISO"
  }
  ```

### 2. Ver y filtrar publicaciones

- **Método:** `GET`
- **Ruta:** `/posts?expire={true|false}&route={routeId}&owner={id|me}`
- **Encabezados:**
  - `Authorization: Bearer token`
- **Respuestas:**
  - `401`: Token inválido o vencido.
  - `403`: Falta token en la solicitud.
  - `400`: Alguno de los campos de búsqueda tiene formato incorrecto.
  - `200`: Listado de publicaciones filtradas.
  ```json
  [
    {
      "id": "id de la publicación",
      "routeId": "id del trayecto",
      "userId": "id del usuario owner de la publicación",
      "expireAt": "fecha y hora máxima en formato ISO",
      "createdAt": "fecha y hora de creación en formato ISO"
    }
  ]
  ```

### 3. Consultar una publicación

- **Método:** `GET`
- **Ruta:** `/posts/{id}`
- **Encabezados:**
  - `Authorization: Bearer token`
- **Respuestas:**
  - `401`: Token inválido o vencido.
  - `403`: No hay token en la solicitud.
  - `400`: ID con formato incorrecto.
  - `404`: Publicación no encontrada.
  - `200`: Publicación consultada.

### 4. Eliminar publicación

- **Método:** `DELETE`
- **Ruta:** `/posts/{id}`
- **Encabezados:**
  - `Authorization: Bearer token`
- **Respuestas:**
  - `401`: Token inválido o vencido.
  - `403`: No hay token en la solicitud.
  - `400`: ID con formato incorrecto.
  - `404`: Publicación no encontrada.
  - `200`: Publicación eliminada.
  ```json
  {
    "msg": "la publicación fue eliminada"
  }
  ```

### 5. Consulta de salud del servicio

- **Método:** `GET`
- **Ruta:** `/posts/ping`
- **Respuestas:**
  - `200`: Servicio activo (`pong`).

### 6. Restablecer base de datos

- **Método:** `POST`
- **Ruta:** `/posts/reset`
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

[Juan Sebastian Urrea Lopez](https://github.com/jsurrea) - <js.urrea@uniandes.edu.co>
