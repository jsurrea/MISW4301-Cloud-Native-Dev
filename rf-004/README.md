@ -0,0 +1,253 @@
# Post Agreggation

Esta carpeta contiene el microservicio RF-004 de la aplicación, que utiliza el patrón Saga. Este microservicio gestiona la creación de ofertas sobre publicaciones activas en la plataforma, garantizando la integridad y coherencia de la operación mediante un esquema transaccional con compensaciones.

El proceso inicia cuando un usuario proporciona la información de su oferta (descripción, tamaño, fragilidad y monto) junto con un token de autorización. Se valida que la publicación referenciada exista, no haya expirado y no pertenezca al mismo usuario que realiza la oferta. Luego, se registra la oferta en el servicio correspondiente y se calcula su utilidad. En caso de falla en cualquier etapa del proceso, se ejecutan compensaciones para revertir los cambios realizados y garantizar la consistencia del sistema.

En una sección posterior se detallarán los endpoints y su funcionamiento.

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
│   |   └── rf_004.py # Definición e implementación de los endpoints.
│   ├── commands # Definición de la lógica del microservicio.
│   |   ├── __init__.py # Inicialización del paquete.
│   |   ├── base_command.py # Comando base/padre de los demás comandos.
│   |   ├── offer_operations.py # Comando para hacer peticiones al microservicio de ofertas.
│   |   ├── post_operations.py # Comando para hacer peticione al microservicio de publicaciones.
│   |   ├── saga_logger.py # Comando para ejecutar las compensaciones para revertir los cambios en caso de falla.
│   |   ├── score_operations.py # Comando para hacer peticiones al microservicio de score y trayecto.
│   └── errors # Definición de los errores HTTP.
│       ├── __init__.py # Inicialización del paquete.
│       └── errors.py # Archivo con la definición de todos los errores utilizados.
└── tests # Pruebas unitarias del microservicio.
    ├── __init__.py # Archivo de inicialización del paquete.
    ├── conftest.py # Archivo de configuración de las pruebas.
    └── test_main.py # Definición de las pruebas de la aplicación.
    └── blueprints # Definición de las pruebas de las rutas.
        ├── __init__.py # Inicialización del paquete.
        ├── test_rf_004.py # Pruebas de la definición de las rutas
    └── commands # Definición de las pruebas de los commandos.
        ├── __init__.py # Inicialización del paquete.
│   |   ├── test_base_command.py # Pruebas del comando base/padre de los demás comandos.
│   |   ├── test_offer_operations.py # Pruebas del comando para hacer peticiones al microservicio de ofertas.
│   |   ├── test_post_operations.py # Pruebas del comando para hacer peticione al microservicio de publicaciones.
│   |   ├── test_saga_logger.py # Pruebas del comando para ejecutar las compensaciones para revertir los cambios en caso de falla.
│   |   ├── test_score_operations.py # Pruebas del comando para hacer peticiones al microservicio de score y trayecto.
```
## Ejecución

### Sin Docker

Para ejecutar el microservicio, entre al directorio `rf-004`, descargue pipenv y despues las dependencias.

```bash
cd rf-004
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
flask run -h 0.0.0.0 -p 3006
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

Despues, cree la imagen con el siguiente comando en el directorio `rf-004`:

```bash
docker build -t rf004_image .
```

Finalmente, ejecute el contenedor con el siguiente comando:

```bash
docker run -p 3006:3006 rf004_image 
```



## Uso

### **1. Creación de Oferta**

<table>
<tr>
<td> Método </td>
<td> POST </td>
</tr>
<tr>
<td> Ruta </td>
<td> <strong>/rf004/posts/{id}/offers</strong></td>
</tr>
<tr>
<td> Parámetros </td>
<td> id: identificador de la publicación a la que se quiere asociar la oferta.</td>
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
    "description": descripción del paquete a llevar,
    "size": LARGE ó MEDIUM ó SMALL,
    "fragile" : booleano que indica si es un paquete delicado o no,
    "offer": valor en dólares de la oferta para llevar el paquete
}
```
</td>
</tr>
</table>

### **Respuestas**

<table>
<tr>
<td> Código </td> <td> Descripción </td> <td> Cuerpo </td>
</tr>
<tr>
<td> 400 </td> <td> En el caso que alguno de los campos no esté presente en la solicitud.</td> <td> N/A </td>
</tr>
<tr>
<td> 401 </td> <td> El token no es válido o está vencido.</td> <td> N/A </td>
</tr>
<tr>
<td> 403 </td> <td> El token no está en la solicitud.</td> <td> N/A </td>
</tr>
<tr>
<td> 404 </td> <td> La publicación a la que se quiere asociar la oferta no existe.</td> <td> N/A </td>
</tr>
<tr>
<td> 412 </td> <td> La publicación es del mismo usuario y no se puede ofertar por ella.</td> <td> N/A </td>
</tr>
<tr>
<td> 412 </td> <td> La publicación ya está expirada y no se reciben más ofertas por ella.</td> <td> N/A </td>
</tr>
<tr>
</tr>
<tr>
<td> 201 </td>
<td> Si la creación de la oferta es exitosa. La utilidad de la oferta queda almacenada en la base de datos del servicio de utilidad.</td>
<td>

```json
{
    "data": {
       "id": id de la oferta,
       "userId": id del usuario dueño de la oferta,
       "createdAt": fecha de creación de la oferta,
       "postId": id de la publicación
    },
    "msg": Resumen de la operación *.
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
<td> <strong>/rf004/ping</strong> </td>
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

Para ejecutar las pruebas unitarias ejecute el siguiente comando en el directorio `rf-004`:

```bash
pytest --cov-fail-under=70 --cov=src --cov-report=html
```
Esto mostrará la ejecución de las pruebas y si estas fueron exitosas. Adicionalmente, se generará una carpeta `htmlcov`. Abra el archivo `index.html` para revisar la cobertura.

## Otras Características

Para el correcto funcionamiento de este microservicio se requiere la ejecución de los servicios de usuarios, publicaciones, trayectos, ofertas y utilidades.

## Autor

[Daniel Villar González](https://github.com/danielvillarg) - <d.villarg@uniandes.edu.co>