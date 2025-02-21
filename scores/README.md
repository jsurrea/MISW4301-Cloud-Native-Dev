# Score Management

Este proyecto es un microservicio de gestión de utilidades. La aplicación permite a los usuarios obtener utilidades de un conjunto de ofertas.

## Índice

1. [Estructura](#estructura)
2. [Ejecución](#ejecución)
3. [Uso](#uso)
4. [Pruebas](#pruebas)
5. [Otras caracteristicas](#otras-características)
6. [Autor](#autor)

## Estructura

```plaintext
├── Dockerfile # Configuración del contenedor Docker para este microservicio
├── Pipfile # Dependencias gestionadas con pipenv
├── Pipfile.lock # Archivo de bloqueo de dependencias
├── README.md # Documentación del microservicio
├── src # Código fuente del microservicio
│   ├── __init__.py # Inicialización del módulo
│   ├── blueprints # Definición de las rutas y controladores de la API
│   │   ├── __init__.py
│   │   └── scores.py # Rutas relacionadas con utilidades
│   ├── commands # Lógica de negocio estructurada en comandos
│   │   ├── __init__.py
│   │   ├── base_command.py # Clase base para los comandos
│   │   └── get_scores.py # Comando para listar utilidades
│   ├── errors # Manejo de errores personalizados
│   │   ├── __init__.py
│   │   └── errors.py
│   └── main.py # Punto de entrada del microservicio
├── tests # Pruebas unitarias
```

## Ejecución

Empiece configurando `pipenv` y activando el entorno virtual:

```bash
cd scores
pipenv shell
pipenv install
```

Seguidamente, configure las variables de entorno necesarias creando un archivo `.env.development` en el directorio raíz del proyecto. Puede usar como base el archivo `.env.template`.

Finalmente, ejecute el microservicio con el siguiente comando:

```bash
FLASK_APP=./src/main.py flask run -h 0.0.0.0 -p 3004
```

También puede ejecutar el microservicio en un contenedor Docker. Para ello, ejecute los siguientes comandos:

```bash
docker build . -t scores
docker run -p 3004:3004 scores
```

## Uso

### 1. Obtener utilidades

- **Método:** `POST`
- **Ruta:** `/scores`
- **Cuerpo:**

```json
[
  {
    "offerId": "id de la oferta",
    "offer": "valor en dólares de la oferta para llevar el paquete",
    "size": "LARGE|MEDIUM|SMALL",
    "bagCost": "costo de envío de maleta"
  }
]
```

- **Respuestas:**
  - `400`: Alguno de los parámetros tiene formato incorrecto.
  - `200`: Listado de utilidades calculadas.
  ```json
  [
    {
      "offerId": "id de la oferta",
      "score": "utilidad asociada a la oferta"
    }
  ]
  ```

### 2. Consulta de salud del servicio

- **Método:** `GET`
- **Ruta:** `/scores/ping`
- **Respuestas:**
  - `200`: Servicio activo (`pong`).

### 3. Restablecer base de datos

- **Método:** `POST`
- **Ruta:** `/scores/reset`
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

Este microservicio no requiere una instancia de base de datos para funcionar, pues todo el procesamiento se realiza en memoria. Tampoco realiza validaciones de token, ya que no se requiere autenticación para acceder a los servicios.

## Autor

[Juan Sebastian Urrea Lopez](https://github.com/jsurrea) - <js.urrea@uniandes.edu.co>
