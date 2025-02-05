# Route Management

Este proyecto es un microservicio de gestión de trayectos o rutas. Este microservicio permite a los usuarios registrar y consultar trayectos para su posterior uso en las publicaciones, gestionadas por otro microservicio. También permite a los usuarios filtrar las rutas según el identificador de vuelo de estas o su identificador primario.

## Índice

1. [Estructura](#estructura)
2. [Ejecución](#ejecución)
3. [Uso](#uso)
4. [Pruebas](#pruebas)
5. [Otras caracteristicas](#otras-características)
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
│   ├── blueprints # Definición de las rutas y controladores del API
│   │   ├── __init__.py
│   │   └── routes.py # Definición de rutas del API
│   ├── commands # Lógica de negocio estructurada en comandos
│   │   ├── __init__.py
│   │   ├── base_command.py # Clase base para los comandos
│   │   ├── create_route.py # Comando para crear una ruta
│   │   ├── delete_route.py # Comando para eliminar una ruta
│   │   ├── filter_routes.py # Comando para filtrar y consultar rutas
│   │   ├── get_route.py # Comando para obtener una ruta específica
│   │   └── reset_database.py # Comando para restablecer la base de datos
│   ├── errors # Manejo de errores personalizados
│   │   ├── __init__.py
│   │   └── errors.py
│   ├── main.py # Punto de entrada del microservicio
│   ├── models # Definición de modelos de base de datos
│   │   ├── __init__.py
│   │   ├── model.py # Modelo base para la base de datos
│   │   └── route.py # Modelo de la entidad 'Route'
│   ├── session.py # Gestión de sesiones de base de datos
└── tests # Pruebas unitarias
    ├── conftest.py # Configuración global para las pruebas
    ├── __init__.py
    ├── commands # Pruebas unitarias para los comandos
    │   ├── __init__.py
    │   ├── test_create_route.py # Pruebas para el comando create_route
    │   ├── test_delete_route.py # Pruebas para el comando delete_route
    │   ├── test_filter_routes.py # Pruebas para el comando filter_routes
    │   ├── test_get_route.py # Pruebas para el comando get_route
    │   └── test_reset_database.py # Pruebas para resetear la base de datos
```

## Ejecución

### Sin Docker

Previo a la ejecución, se debe contar con una instancia de la base de datos creada en Postgres.
Inicialmente, realice la configuración de un entorno virtual:

```bash
cd routes
pip install pipenv
pipenv shell
pipenv install
```

A continuación, configure las variables de entorno en un archivo `.env.development`, ubicado sobre el directorio raíz del microservicio y con formato basado en `.env.template`. Las variables de entorno son las siguientes:

Seguidamente, configure las variables de entorno necesarias creando un archivo `.env.development` en el directorio raíz del proyecto. Puede usar como base el archivo `.env.template`. Las variables de entorno necesarias son:

- `DB_USER` es el usuario de la base de datos Postgres.
- `DB_PASSWORD` es la contraseña de la base de datos Postgres.
- `DB_HOST` es el host de la base de datos Postgres.
- `DB_PORT` es el puerto de la base de datos Postgres.
- `DB_NAME` es el nombre de la base de datos Postgres.
- `USERS_PATH` es la URL utilizada para acceder a los endpoints de usuarios.

Finalmente, ejecute los siguientes comandos:

```bash
set FLASK_APP: ./src/main
flask run -h 0.0.0.0 -p 3002
```

### Con Docker

También es posible ejecutar el microservicio por medio de Docker. Como prerrequisito, se requiere tener Docker instalado y corriendo (por ejemplo, mediante Docker Desktop en Windows). Ejecutar los siguientes comandos para construir la imagen y lanzar el contenedor:

```bash
docker build . -t routes_image
docker run -p 3002:3002 routes_image
```

## Uso

### 1. Creación de trayecto

Crea un trayecto con los datos brindados, solo un usuario autorizado puede realizar esta operación.

<table>
<tr>
<td> Método </td>
<td> POST </td>
</tr>
<tr>
<td> Ruta </td>
<td> <strong>/routes</strong> </td>
</tr>
<tr>
<td> Parámetros </td>
<td> N/A </td>
</tr>
<tr>
<td> Encabezados </td>
<td>```Authorization: Bearer token```</td>
</tr>
<tr>
<td> Cuerpo </td>
<td>

```json
{
  "flightId": código del vuelo,
  "sourceAirportCode": código del aeropuerto de origen,
  "sourceCountry": nombre del país de origen,
  "destinyAirportCode": código del aeropuerto de destino,
  "destinyCountry": nombre del país de destino,
  "bagCost": costo de envío de maleta,
  "plannedStartDate": fecha y hora de inicio del trayecto,
  "plannedEndDate": fecha y hora de finalización del trayecto
}
```
</td>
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
<td> 401 </td>
<td>El token no es válido o está vencido.	</td>
<td> N/A </td>
</tr>
<tr>
<td> 403 </td>
<td>No hay token en la solicitud</td>
<td> N/A </td>
</tr>
<tr>
<td> 400 </td>
<td>En el caso que alguno de los campos no esté presente en la solicitud.</td>
<td> N/A </td>
</tr>
<tr>
<td> 412 </td>
<td>En el caso que el flightId ya existe.</td>
<td> N/A </td>
</tr>
<tr>
<td> 412 </td>
<td>En el caso que la fecha de inicio y fin del trayecto no sean válidas; fechas en el pasado o no consecutivas.</td>
<td>

```json
{
    "msg": "Las fechas del trayecto no son válidas"
}
```
</td>
</tr>
<tr>
<td> 201 </td>
<td>En el caso que el trayecto se haya creado con éxito.</td>
<td>

```json
{
  "id": id del trayecto,
  "createdAt": fecha y hora de creación del trayecto en formato ISO
}
```
</td>
</tr>
</tbody>
</table>


### 2. Ver y filtrar trayectos

Retorna todos los trayectos o aquellos que corresponden a los parámetros de búsqueda. Solo un usuario autorizado puede realizar esta operación.

<table>
<tr>
<td> Método </td>
<td> GET </td>
</tr>
<tr>
<td> Ruta </td>
<td> <strong>/routes?flight={flightId}</strong> </td>
</tr>
<tr>
<td> Parámetros </td>
<td> flightId: id del vuelo, este campo es opcional </td>
</tr>
<tr>
<td> Encabezados </td>
<td>```Authorization: Bearer token```</td>
</tr>
<tr>
<td> Cuerpo </td>
<td>N/A</td>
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
<td> 401 </td>
<td>El token no es válido o está vencido.	</td>
<td> N/A </td>
</tr>
<tr>
<td> 403 </td>
<td>No hay token en la solicitud</td>
<td> N/A </td>
</tr>
<tr>
<td> 400 </td>
<td>En el caso que alguno de los campos de búsqueda no tenga el formato esperado.</td>
<td> N/A </td>
</tr>
<tr>
<td> 200 </td>
<td>Listado de Trayectos</td>
<td>

```json
[
  {
    "id": id del trayecto
    "flightId": código del vuelo,
    "sourceAirportCode": código del aeropuerto de origen,
    "sourceCountry": nombre del país de origen,
    "destinyAirportCode": código del aeropuerto de destino,
    "destinyCountry": nombre del país de destino,
    "bagCost": costo de envío de maleta,
    "plannedStartDate": fecha y hora de inicio del trayecto,
    "plannedEndDate": fecha y hora de finalización del trayecto,
    "createdAt": fecha y hora de creación del trayecto en formato ISO
  }
]
```
</td>
</tr>
</tbody>
</table>


### 3. Consultar un trayecto

Retorna un trayecto, solo un usuario autorizado puede realizar esta operación.

<table>
<tr>
<td> Método </td>
<td> GET </td>
</tr>
<tr>
<td> Ruta </td>
<td> <strong>/routes/{id}</strong> </td>
</tr>
<tr>
<td> Parámetros </td>
<td> id: identificador del trayecto </td>
</tr>
<tr>
<td> Encabezados </td>
<td>```Authorization: Bearer token```</td>
</tr>
<tr>
<td> Cuerpo </td>
<td>N/A</td>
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
<td> 401 </td>
<td>El token no es válido o está vencido.	</td>
<td> N/A </td>
</tr>
<tr>
<td> 403 </td>
<td>No hay token en la solicitud</td>
<td> N/A </td>
</tr>
<tr>
<td> 400 </td>
<td>El id no es un valor string con formato uuid.	</td>
<td> N/A </td>
</tr>
<tr>
<td> 404 </td>
<td>El trayecto con ese id no existe.	</td>
<td> N/A </td>
</tr>
<tr>
<td> 200 </td>
<td>Trayecto que corresponde al identificador.</td>
<td>

```json
  {
    "id": id del trayecto,
    "flightId": código del vuelo,
    "sourceAirportCode": código del aeropuerto de origen,
    "sourceCountry": nombre del país de origen,
    "destinyAirportCode": código del aeropuerto de destino,
    "destinyCountry": nombre del país de destino,
    "bagCost": costo de envío de maleta,
    "plannedStartDate": fecha y hora de inicio del trayecto,
    "plannedEndDate": fecha y hora de finalización del trayecto,
    "createdAt": fecha y hora de creación del trayecto en formato ISO
  }
```
</td>
</tr>
</tbody>
</table>


### 4. Eliminar trayecto

Elimina el trayecto, solo un usuario autorizado puede realizar esta operación.

<table>
<tr>
<td> Método </td>
<td> DELETE </td>
</tr>
<tr>
<td> Ruta </td>
<td> <strong>/routes/{id}</strong> </td>
</tr>
<tr>
<td> Parámetros </td>
<td> id: identificador del trayecto </td>
</tr>
<tr>
<td> Encabezados </td>
<td>

```Authorization: Bearer token```
</td>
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
<td> 401 </td>
<td>El token no es válido o está vencido.</td>
<td> N/A </td>
</tr>
<tr>
<td> 403 </td>
<td>No hay token en la solicitud</td>
<td> N/A </td>
</tr>
<tr>
<td> 400 </td>
<td>El id no es un valor string con formato uuid.</td>
<td> N/A </td>
</tr>
<tr>
<td> 404 </td>
<td>El trayecto con ese id no existe.</td>
<td> N/A </td>
</tr>
<tr>
<td> 200 </td>
<td>El trayecto fue eliminado.</td>
<td>

```json
  {
    "msg": "el trayecto fue eliminado"
  }
```
</td>
</tr>
</tbody>
</table>


### 5. Consulta de salud del servicio

Usado para verificar el estado del servicio.

<table>
<tr>
<td> Método </td>
<td> GET </td>
</tr>
<tr>
<td> Ruta </td>
<td> <strong>/routes/ping</strong> </td>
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

### 6. Restablecer base de datos

Usado para limpiar la base de datos del servicio.

<table>
<tr>
<td> Método </td>
<td> POST </td>
</tr>
<tr>
<td> Ruta </td>
<td> <strong>/routes/reset</strong> </td>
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
<td> Todos los datos fueron eliminados.</td>
<td>

```
{"msg": "Todos los datos fueron eliminados"}
```
</td>
</tr>
</tbody>
</table>


## Pruebas

Ejecute las pruebas unitarias ubicándose en el directorio `routes`:

```bash
pytest --cov-fail-under=70 --cov=src --cov-report=html
```
Esto mostrará el resultado de la ejecución de las pruebas unitarias y generará una carpeta `htmlcov`. Abra el archivo `index.html` para revisar la cobertura detalladamente.

## Otras Características

Este microservicio requiere una instancia activa del microsservicio de usuarios para funcionar correctamente. Es necesario que el microservicio de usuarios se esté ejecutando sobre el puerto 3000 antes de iniciar este microservicio. Asegúrese de configurar las variables de entorno de manera adecuada.

## Autor

[Nicolás Rincón Sánchez](https://github.com/nrincon2302) - <n.rincon4@uniandes.edu.co>