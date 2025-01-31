# User Management

Esta carpeta contiene el microservicio de usuarios de la aplicación. Este microservicio es el encargado de crear, actualizar y consultar usuarios. Adicionalmente, este servicio permite generar tokens de validación para los usuarios registrados, los cuales pueden ser validados por otros microservicios mediante el endpoint de consulta de información de usuario. Este endpoint solicita el token, lo valida y retorna la información del usuario asociado. En una sección posterior se detallarán los endpoints y su funcionamiento.


## Índice

1. [Estructura](#estructura)
2. [Ejecución](#ejecución)
3. [Uso](#uso)
4. [Pruebas](#pruebas)
5. [Otras caracteristicas](#otras-Características)
6. [Autor](#autor)

## Estructura

```plaintext
├── .env.template # Plantilla del archivo de variables de entorno.
├── .env.test # Variables de entorno para las pruebas.
├── Dockerfile # Archivo con pasos para crear la imagen del contenedor.
├── Pipfile # Archivo con especificaciones de dependencias y versiones de Pipenv.
├── Pipfile.lock # Archivo de bloqueo de versiones de las dependencias y subdependencias.
├── README.md # Documentación del microservicio.
├── src # Código del microservicio.
│   ├── __init__.py # Archivo de inicialización del paquete.
│   ├── main.py # Archivo de inicio del microservicio.
│   ├── session.py # Archivo de configuración de variables de entorno y de sesión de base de datos.
│   ├── blueprints # Definición de rutas del microservicio.
│   |   ├── __init__.py # Inicialización del paquete.
│   |   └── users.py # Definición e implementación de los endpoints.
│   ├── commands # Definición de la lógica del microservicio.
│   |   ├── __init__.py # Inicialización del paquete.
│   |   ├── base_command.py # Comando base/padre de los demás comandos.
│   |   ├── create_user.py # Comando para crear usuarios.
│   |   ├── gen_token.py # Comando para generar tokens.
│   |   ├── reset_database.py # Comando para vaciar la base de datos.
│   |   ├── update_user.py # Comando para actualizar un usuario.
│   |   └── user_info.py # Comando para obtener la información del usuario.
│   ├── errors # Definición de los errores HTTP.
│   |   ├── __init__.py # Inicialización del paquete.
│   |   └── errors.py # Archivo con la definición de todos los errores utilizados.
│   └── models # Definición de las entidades/tablas de SQL.
│       ├── __init__.py # Inicialización del paquete.
│       ├── model.py # Definición de la entidad base.
│       └── user.py # Definición de la entidad de usuario.
└── tests # Pruebas unitarias del microservicio.
    ├── __init__.py # Archivo de inicialización del paquete.
    ├── conftest.py # Archivo de configuración de las pruebas.
    └── commands # Definición de las pruebas de los commandos.
        ├── __init__.py # Inicialización del paquete.
        ├── test_create_user.py # Pruebas del comando para crear usuarios.
        ├── test_gen_token.py # Pruebas del comando para generar tokens.
        ├── test_reset_database.py # Pruebas del comando para vaciar la base de datos.
        ├── test_update_user.py # Pruebas del comando para actualizar un usuario.
        └── test_user_info.py # Pruebas del comando para obtener la información del usuario.
```
## Ejecución

### Sin Docker

Antes de ejecutar el microservicio recuerde tener una instancia de base de datos en postgres destinada para el microservicio.

Para ejecutar el microservicio, entre al directorio de users, descargue pipenv y despues las dependencias.

```bash
cd users
pip install pipenv
pipenv shell
pipenv install
```

Posteriormente hay que configurar las variables de entorno en un archivo `.env.development`, que hay que crear dentro de la carpeta de `src` y con formato basado en `.env.template`. Las variables a configurar son las siguientes:


- DB_USER: Usuario de la base de datos Postgres
- DB_PASSWORD: Contraseña de la base de datos Postgres
- DB_HOST: Host de la base de datos Postgres
- DB_PORT: Puerto de la base de datos Postgres
- DB_NAME: Nombre de la base de datos Postgres
- USERS_PATH: Para este microservicio utilice http://localhost:3000

Finalmente, ejecute los siguientes comandos:

```bash
set FLASK_APP: ./src/main
flask run -h 0.0.0.0 -p 3000
```

### Con Docker

Para ejecutar desde docker, asegurese de tener docker instalado. 

Posteriormente, ponga las variables de entorno en el docker file:

- DB_USER: Usuario de la base de datos Postgres
- DB_PASSWORD: Contraseña de la base de datos Postgres
- DB_HOST: Host de la base de datos Postgres
- DB_PORT: Puerto de la base de datos Postgres
- DB_NAME: Nombre de la base de datos Postgres
- USERS_PATH: Para este microservicio utilice http://localhost:3000
- FLASK_APP: ./src/main

Despues, cree la imagen con el siguiente comando en el directorio `users`:

```bash
docker build -t users_image .
```

Finalmente, ejecute el contenedor con el siguiente comando:

```bash
docker run -p 3000:3000 users_image 
```



## Uso

### 1. Creación de usuarios

Crea un usuario con los datos brindados, el nombre del usuario debe ser único, así como el correo.

<table>
<tr>
<td> Método </td>
<td> POST </td>
</tr>
<tr>
<td> Ruta </td>
<td> <strong>/users</strong> </td>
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
<td>

```json
{
  "username": nombre de usuario,
  "password": contraseña del usuario,
  "email": correo electrónico del usuario,
  "dni": identificación,
  "fullName": nombre completo del usuario,
  "phoneNumber": número de teléfono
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
<td> 400 </td>
<td>En el caso que el campo username, password o email, no esté presente en la solicitud, o los valores enviados no correspondan a lo esperado.</td>
<td> N/A </td>
</tr>
<tr>
<td> 412 </td>
<td>En el caso que el usuario con el username o el correo ya exista.</td>
<td> N/A </td>
</tr>
<tr>
<td> 201 </td>
<td>En el caso que el usuario se haya creado con éxito.</td>
<td>

```json
{
  "id": id del usuario,
  "createdAt": fecha y hora de creación
del usuario en formato ISO
}
```
</td>
</tr>
</tbody>
</table>


### 2. Actualización de usuarios

Actualiza los datos de un usuario con los datos brindados, **solo los valores de fullName, phoneNumber, dni, status**. Todos los valores son opcionales, solo se modifican los que se reciben, los demás permanecen sin modificarse. Este endpoint será público por decisión de arquitectura.

<table>
<tr>
<td> Método </td>
<td> PATCH </td>
</tr>
<tr>
<td> Ruta </td>
<td> <strong>/users/{id}</strong> </td>
</tr>
<tr>
<td> Parámetros </td>
<td> id: identificador del usuario </td>
</tr>
<tr>
<td> Encabezados </td>
<td>N/A</td>
</tr>
<tr>
<td> Cuerpo </td>
<td>

```json
{
  "status": nuevo estado del usuario,
  "dni": identificación,
  "fullName": nombre completo del usuario,
  "phoneNumber": número de teléfono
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
<td> 400 </td>
<td>Si la petición no contiene al menos uno de los campos esperados.</td>
<td> N/A </td>
</tr>
<tr>
<td> 404 </td>
<td>En el caso que el usuario con id no exista.</td>
<td> N/A </td>
</tr>
<tr>
<td> 200 </td>
<td>En el caso que el usuario se haya actualizado con éxito.</td>
<td>

```json
{
  "msg": "el usuario ha sido actualizado"
}
```
</td>
</tr>
</tbody>
</table>


### 3. Generación de token

Genera un nuevo Token para el usuario correspondiente al username y contraseña.

<table>
<tr>
<td> Método </td>
<td> POST </td>
</tr>
<tr>
<td> Ruta </td>
<td> <strong>/users/auth</strong> </td>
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
<td>

```json
{
  "username": nombre de usuario,
  "password": contraseña del usuario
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
<td> 400 </td>
<td>En el caso que alguno de los campos no esté presente en la solicitud.</td>
<td> N/A </td>
</tr>
<tr>
<td> 404 </td>
<td>En el caso que el usuario con username y password no exista.</td>
<td> N/A </td>
</tr>
<tr>
<td> 200 </td>
<td>Si las credenciales son válidas.</td>
<td>

```json
{
  "id": id del usuario,
  "token": Token generado para la sesión del usuario,
  "expireAt": fecha y hora de vencimiento del token en formato ISO
}
```
</td>
</tr>
</tbody>
</table>


### 4. Consultar información del usuario

Retorna los datos del usuario al que pertenece el token.

<table>
<tr>
<td> Método </td>
<td> GET </td>
</tr>
<tr>
<td> Ruta </td>
<td> <strong>/users/me</strong> </td>
</tr>
<tr>
<td> Parámetros </td>
<td> N/A </td>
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
<td>El token no está en el encabezado de la solicitud.</td>
<td> N/A </td>
</tr>
<tr>
<td> 200 </td>
<td>En el caso que el token sea válido.</td>
<td>

```json
{
  "id": identificador del usuario,
  "username": nombre de usuario,
  "email": correo electrónico del usuario,
  "fullName": nombre completo del usuario,
  "dni": número de identificación del usuario,
  "phoneNumber": número de contacto telefónico del usuario,
  "status": Estado del usuario en el sistema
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
<td> <strong>/users/ping</strong> </td>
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
<td> <strong>/users/reset</strong> </td>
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

Para ejecutar las pruebas unitarias ejecute el siguiente comando en el directorio `users`:

```bash
pytest --cov-fail-under=70 --cov=src --cov-report=html
```
Esto mostrara la ejecución de las pruebas y si estas fueron exitosas. Adicionalmente, se generará una carpeta `htmlcov`. Abra el archivo `index.html` para revisar la cobertura.

## Otras Características

Para el correcto funcionamiento de este microservicio se requiere una instancia de base de datos en postgres y configurar las variables de entorno relacionadas a la base de datos en el docker file o en el ambiente de ejecución.

## Autor

[Daniel Escalante Perez](https://github.com/dani32002) - <d.escalante@uniandes.edu.co>