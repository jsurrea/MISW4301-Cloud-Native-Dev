# Post Agreggation

Esta carpeta contiene el microservicio agregador RF-005 de la aplicación. Este microservicio se encarga de resolver consultas de publicaciones agregadas con el trayecto y sus ofertas ordenadas descendientemente por utilidad. Este requerimiento se logra unicamente pasando en la url el id de la publicación para consultar. La consulta recibe un token de autorización con el cual se verifica el usuario, y se revisa que la publicación sea de este. En una sección posterior se detallarán los endpoints y su funcionamiento.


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
│   ├── blueprints # Definición de rutas del microservicio.
│   |   ├── __init__.py # Inicialización del paquete.
│   |   └── rf_005.py # Definición e implementación de los endpoints.
│   ├── commands # Definición de la lógica del microservicio.
│   |   ├── __init__.py # Inicialización del paquete.
│   |   ├── base_command.py # Comando base/padre de los demás comandos.
│   |   ├── get_operation.py # Comando para hacer peticiones a otros microservicios.
│   |   └── post_info.py # Comando para obtener la información consolidada de la publicación.
│   └── errors # Definición de los errores HTTP.
│       ├── __init__.py # Inicialización del paquete.
│       └── errors.py # Archivo con la definición de todos los errores utilizados.
└── tests # Pruebas unitarias del microservicio.
    ├── __init__.py # Archivo de inicialización del paquete.
    ├── conftest.py # Archivo de configuración de las pruebas.
    └── commands # Definición de las pruebas de los commandos.
        ├── __init__.py # Inicialización del paquete.
        ├── test_get_operation.py # Pruebas del comando para comunicarse con otros microservicios.
        └── test_post_info.py # Pruebas del comando para obtener la información de la publicación.
```
## Ejecución

### Sin Docker

Para ejecutar el microservicio, entre al directorio `rf-005`, descargue pipenv y despues las dependencias.

```bash
cd rf-005
pip install pipenv
pipenv shell
pipenv install
```

Posteriormente hay que configurar las variables de entorno en un archivo `.env.development`, que hay que crear dentro de la carpeta de `src` y con formato basado en `.env.template`. Las variables a configurar son las siguientes:


- USERS_PATH: Ruta del servicio de usuarios.
- POSTS_PATH:  Ruta del servicio de publicaciones.
- ROUTES_PATH: Ruta del servicio de trayectos.
- OFFERS_PATH: Ruta del servicio de ofertas.
- SCORES_PATH: Ruta del servicio de utilidades.

Finalmente, ejecute los siguientes comandos:

```bash
set FLASK_APP: ./src/main
flask run -h 0.0.0.0 -p 3005
```

### Con Docker

Para ejecutar desde docker, asegurese de tener docker instalado. 

Posteriormente, ponga las variables de entorno en el docker file:

- USERS_PATH: Ruta del servicio de usuarios.
- POSTS_PATH:  Ruta del servicio de publicaciones.
- ROUTES_PATH: Ruta del servicio de trayectos.
- OFFERS_PATH: Ruta del servicio de ofertas.
- SCORES_PATH: Ruta del servicio de utilidades.
- FLASK_APP: ./src/main

Despues, cree la imagen con el siguiente comando en el directorio `rf-005`:

```bash
docker build -t rf005_image .
```

Finalmente, ejecute el contenedor con el siguiente comando:

```bash
docker run -p 3005:3005 rf005_image 
```



## Uso

### **1. Consulta de Publicación**

<table>
<tr>
<td> Método </td>
<td> GET </td>
</tr>
<tr>
<td> Ruta </td>
<td> <strong>/rf005/posts/{id}</strong> </td>
</tr>
<tr>
<td> Parámetros </td>
<td> id: identificador de la publicación a consultar </td>
</tr>
<tr>
<td> Encabezados </td>
<td><code>Authorization: Bearer token</code></td>
</tr>
<tr>
<td> Cuerpo </td><td>N/A</td>
</tr>
</table>

#### **Respuestas**

<table>
<tr>
<td> Código </td> <td> Descripción </td> <td> Cuerpo </td>
</tr>
<tr>
<td> 401 </td> <td> El token no es válido o está vencido.</td> <td> N/A </td> 
</tr>
<tr>
<td> 404 </td> <td> La publicación no existe.</td> <td> N/A </td>
</tr>
<tr>
<td> 403 </td> <td> El usuario no tiene permiso para ver el contenido de esta publicación.</td> <td> N/A </td> 
</tr>
<tr>
</tr>
<tr>
<td> 200 </td>

<td> Objeto con todos los datos de una publicación.</td>
<td>

```json
{
    "data": {
        "id": identificador de la publicación,
        "expireAt": fecha y hora máxima en que se reciben ofertas en formato ISO,
        "route": {
            "id": identificador del trayecto,
            "flightId": identificador del vuelo,
            "origin": {
                "airportCode": código del aeropuerto de origen,
                "country": nombre del país de origen
            },
            "destiny": {
                "airportCode": código del aeropuerto de destino,
                "country": nombre del país de destino
            },
            "bagCost": costo de envío de maleta
        },
        "plannedStartDate": fecha y hora en que se planea el inicio del viaje en formato ISO,
        "plannedEndDate": fecha y hora en que se planea la finalización del viaje en formato ISO,
        "createdAt": fecha y hora de creación de la publicación en formato ISO,
        "offers": [
            {
                "id": identificador de la oferta,
                "userId": identificador del usuario que hizo la oferta,
                "description": descripción del paquete a llevar,
                "size": LARGE ó MEDIUM ó SMALL,
                "fragile": booleano que indica si es un paquete delicado o no,
                "offer": valor en dólares de la oferta para llevar el paquete,
                "score": utilidad que deja llevar este paquete en la maleta,
                "createdAt": fecha y hora de creación de la oferta en formato ISO
            }
        ]
    }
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
<td> <strong>/rf005/ping</strong> </td>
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

Para ejecutar las pruebas unitarias ejecute el siguiente comando en el directorio `rf-005`:

```bash
pytest --cov-fail-under=70 --cov=src --cov-report=html
```
Esto mostrara la ejecución de las pruebas y si estas fueron exitosas. Adicionalmente, se generará una carpeta `htmlcov`. Abra el archivo `index.html` para revisar la cobertura.

## Otras Características

Para el correcto funcionamiento de este microservicio se requiere la ejecución de los servicios de usuarios, publicaciones, trayectos, ofertas e utilidades.

## Autor

[Daniel Escalante Perez](https://github.com/dani32002) - <d.escalante@uniandes.edu.co>