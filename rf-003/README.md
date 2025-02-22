# Post Creation

Esta carpeta contiene el microservicio RF-003 de la aplicación. Este microservicio se encarga de realizar la creación de publicaciones asignándolas a un usuario autenticado. Este requerimiento se logra pasando la información de un trayecto y la fecha de expiración de la publicación. Internamente, se gestiona la búsqueda del trayecto con el MS manejador de Trayectos y su creación en caso de no existir en la base de datos. Luego, verifica que se cumplan las restricciones de la fecha de expiración y que no exista otra publicación asociada al trayecto en cuestión. Si todo esto se cumple, la publicación se persiste; de lo contrario, se revierten todas las transacciones que se hayan completado hasta el punto de fallo, dejando las bases de datos sin ningún trayecto o publicación creados y/o asociados. La consulta recibe un token de autorización con el cual se verifica el usuario. En una sección posterior se detallarán los endpoints y su funcionamiento.


## Índice

1. [Estructura](#estructura)
2. [Ejecución](#ejecución)
3. [Uso](#uso)
4. [Pruebas](#pruebas)
5. [Otras caracteristicas](#otras-Características)
6. [Autor](#autor)

## Estructura

```plaintext
├── .env.development # Variables de entorno para desarrollo
├── .env.test # Variables de entorno para pruebas
├── Dockerfile # Configuración del contenedor Docker para este microservicio
├── Pipfile # Dependencias gestionadas con pipenv
├── Pipfile.lock # Archivo de bloqueo de dependencias
├── src # Código fuente del microservicio
│   ├── __init__.py # Inicialización del módulo
│   ├── blueprints # Definición del controlador que interactúa con el API
│   │   ├── __init__.py
│   │   └── rf_003.py # Este archivo implementa la lógica del Saga Execution Coordinator (SEC)
│   ├── commands # Lógica de negocio estructurada en comandos
│   │   ├── __init__.py
│   │   ├── base_command.py # Clase base para los comandos
│   │   ├── post_operations.py # Comando para ejecutar transacciones y compensaciones sobre Publicaciones
│   │   ├── route_operations.py # Comando para ejecutar transacciones y compensaciones sobre Trayectos
│   │   ├── saga_logger.py # Implementa el Logger que almacena el historial de las transacciones exitosas
│   ├── errors # Manejo de errores personalizados
│   │   ├── __init__.py
│   │   └── errors.py
│   ├── main.py # Punto de entrada del microservicio
└── tests # Pruebas unitarias
    ├── conftest.py # Configuración global para las pruebas
    ├── __init__.py
    ├── test_main.py # Pruebas sobre el punto de entrada
    ├── commands # Pruebas unitarias para los comandos
    │   ├── __init__.py
    │   ├── test_post_operations.py # Pruebas para el comando post_operations
    │   ├── test_route_operations.py # Pruebas para el comando route_operations
    │   ├── test_saga_logger.py # Pruebas para la implementación del Saga Logger
```
## Ejecución

### Sin Docker

Inicialmente, realice la configuración de un entorno virtual:

```bash
cd rf-003
pip install pipenv
pipenv shell
pipenv install
```

A continuación, configure las variables de entorno en un archivo `.env.development`, ubicado sobre el directorio raíz del microservicio y con formato basado en `.env.template`. Las variables de entorno son las siguientes:

Seguidamente, configure las variables de entorno necesarias creando un archivo `.env.development` en el directorio raíz del proyecto. Puede usar como base el archivo `.env.template`. Las variables de entorno necesarias son:


- `USERS_PATH`: Ruta del servicio de usuarios.
- `POSTS_PATH`:  Ruta del servicio de publicaciones.
- `ROUTES_PATH`: Ruta del servicio de trayectos.

Finalmente, ejecute los siguientes comandos:

```bash
set FLASK_APP: ./src/main
flask run -h 0.0.0.0 -p 3010
```

### Con Docker

También es posible ejecutar el microservicio por medio de Docker. Como prerrequisito, se requiere tener Docker instalado y corriendo (por ejemplo, mediante Docker Desktop en Windows). Ubique en el Dockerfile las siguientes variables de entorno:

- USERS_PATH: Ruta del servicio de usuarios.
- POSTS_PATH:  Ruta del servicio de publicaciones.
- ROUTES_PATH: Ruta del servicio de trayectos.
- FLASK_APP: ./src/main

Ejecutar los siguientes comandos para construir la imagen y lanzar el contenedor:

```bash
docker build . -t rf003_image
docker run -p 3010:3010 rf003_image
```

## Uso

### **1. Creación de Publicaciones**

<table>
<tr>
<td> Método </td>
<td> POST </td>
</tr>
<tr>
<td> Ruta </td>
<td> <strong>/rf003/posts</strong> </td>
</tr>
<tr>
<td> Parámetros </td>
<td> N/A </td>
</tr>
<tr>
<td> Encabezados </td>
<td><code>Authorization: Bearer token</code></td>
</tr>
<tr>
<td> Cuerpo </td>
<td>

```json
{
    "flightId": identificador del vuelo,
    "expireAt": fecha y hora máxima en la que se recibirán ofertas sobre la publicación en formato ISO,
    "plannedStartDate": fecha y hora planeada de salida del origen en formato ISO,
    "plannedEndDate": fecha y hora planeada de llegada en formato ISO,
    "origin": {
       "airportCode": código del aeropuerto de origen,
       "country": nombre del país de origen
    },
    "destiny": {
       "airportCode": código del aeropuerto de origen,
       "country": nombre del país de origen
    },
    "bagCost": costo de envío de maleta en dólares
}
```
</td>
</tr>
</table>

#### **Respuestas**

<table>
<tr>
<td> Código </td> <td> Descripción </td> <td> Cuerpo </td>
</tr>
<tr>
<td> 400 </td>
<td> En el caso que alguno de los campos no esté presente en la solicitud, o no tenga el formato esperado. </td>
<td> N/A </td>
</tr>
<tr>
<td> 401 </td>
<td> El token no es válido o está vencido. </td>
<td> N/A </td>
</tr>
<tr>
<td> 403 </td>
<td> El token no está en la solicitud. </td>
<td> N/A </td>
</tr>
<tr>
<td> 412 </td>
<td> En el caso que la fecha de inicio y fin del trayecto no sean válidas; fechas en el pasado o no consecutivas.</td>
<td>

```json
{
    "msg": "Las fechas del trayecto no son válidas"
}
```
</td>
</tr>
<tr>
<td> 412 </td>
<td> En el caso que la fecha de expiración no sea en el futuro o no sea válida.</td>
<td>

```json
{
    "msg": "La fecha expiración no es válida"
}
```
</td>
</tr>
<tr>
<td> 412 </td>
<td> Si el usuario ya tiene otra publicación para el mismo trayecto.</td>
<td>

```json
{
    "msg": "El usuario ya tiene una publicación para la misma fecha"
}
```
</td>
</tr>
<tr>
<td> 201 </td>
<td> Si la creación de la publicación es exitosa.</td>
<td>

```json
{
    "data": {
       "id": id de la publicación,
       "userId": id del usuario que crea la publicación,
       "createdAt": fecha y hora de creación de la publicación en formato ISO,
       "expireAt": fecha y hora del último día en que se reciben ofertas sobre la publicación,
       "route": {
          "id": id del trayecto,
          "createdAt": fecha y hora de creación del trayecto en formato ISO,
       }
    },
    "msg": "Post created successfully"
}
```
</td>
</tr>
</table>

### 2. Consulta de salud del servicio

Usado para verificar el estado del servicio.

<table>
<tr>
<td> Método </td>
<td> GET </td>
</tr>
<tr>
<td> Ruta </td>
<td> <strong>/rf003/ping</strong> </td>
</tr>
<tr>
<td> Parámetros </td>
<td> N/A </td>
</tr>
<tr>
<td> Encabezados </td>
<td>N/A</td>
</tr>
<tr>
<td> Cuerpo </td>
<td> N/A </td>
</tr>
</table>

#### Respuestas

<table>
<tr>
<th> Código </th>
<th> Descripción </th>
<th> Cuerpo </th>
</tr>
<tbody>
<tr>
<td> 200 </td>
<td> Solo para confirmar que el servicio está arriba.</td>
<td>

```pong```
</td>
</tr>
</tbody>
</table>

## Pruebas

Ejecute las pruebas unitarias ubicándose en el directorio `rf-003`:

```bash
pytest --cov-fail-under=70 --cov=src --cov-report=html
```
Esto mostrará el resultado de la ejecución de las pruebas unitarias y generará una carpeta `htmlcov`. Abra el archivo `index.html` para revisar la cobertura detalladamente.

## Otras Características

Este microservicio requiere una instancia activa de los microsservicios de usuarios, publicaciones y trayectos para funcionar correctamente. Es necesario que estos microservicios se esté ejecutando sobre los puertos 3000, 3001 y 3002 respectivamente, antes de iniciar este microservicio. Asegúrese de configurar las variables de entorno de manera adecuada.

## Autor

[Nicolás Rincón Sánchez](https://github.com/nrincon2302) - <n.rincon4@uniandes.edu.co>