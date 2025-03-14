# Proyecto Desarrollo de Aplicaciones Nativas en la Nube

## Descripción

En los últimos años, el comercio electrónico y la logística han experimentado un crecimiento acelerado, impulsado por factores globales como la pandemia. Este proyecto busca aprovechar esta tendencia creciente mediante un servicio de intermediación (broker) en el sector de envíos, utilizando un modelo de economía colaborativa que permita optimizar la logística de distribución de paquetes.

## Índice

1. [Estructura](#estructura)
2. [Ejecución en Local](#ejecución-en-local)
3. [Despliegue en Nube](#despliegue-en-nube)
4. [Uso](#uso)
5. [Pruebas](#pruebas)
6. [Otras características](#otras-características)
7. [Autores](#autores)

## Estructura

El sistema se basa en una arquitectura de microservicios, con los siguientes componentes principales:

```
├── LICENSE
├── README.md
├── config.yaml
├── docker-compose.yml
├── mail_secrets_template.yaml # Contiene el template de los secretos para el funcionamiento del correo
├── secrets_template.yaml # Contiene el template de los secretos para que todos los pods declaren sus variables de entorno
├── secrets_truenative_template.yaml # Contiene el template de los secretos de trueNative
├── .github/workflows # Carpeta con los workflows definidos para las pruebas
│
├── imagenes # Carpeta con las imagenes de la documentación
│   ├── entrega2
│   └── entrega3
|
├── deployment # Archivos para el despliegue en la plataforma GCP
│   ├── k8s-base-layer-deployment.yaml
│   ├── k8s-ingress-deployment.yaml
│   ├── k8s-clouddevscardsproducer-serviceaccount.yaml
│   ├── k8s-componentes-entrega3.yaml
│   ├── k8s-mail-serviceaccount.yaml
│   ├── k8s-true-native-deployment.yaml
│   └── k8s-new-services-deployment.yaml
|
├── mails # Funciones para el envio de correos
│   ├── consumer
│   └── producer
|
├── polling # Función para realizar el polling
│   ├── README.md
│   ├── main.py
│   └── requirements.txt
│
├── offers # Microservicio de ofertas
│   ├── Dockerfile
│   ├── Pipfile
│   ├── README.md
│   ├── src
│   └── tests
│
├── posts # Microservicio de publicaciones
│   ├── Dockerfile
│   ├── Pipfile
│   ├── README.md
│   ├── src
│   └── tests
│
├── routes # Microservicio de rutas
│   ├── Dockerfile
│   ├── Pipfile
│   ├── README.md
│   ├── src
│   └── tests
│
├── users # Microservicio de usuarios
│   ├── Dockerfile
│   ├── Pipfile
│   ├── README.md
│   ├── src
│   └── tests
│
├── scores # Microservicio de utilidades
│   ├── Dockerfile
│   ├── Pipfile
│   ├── README.md
│   ├── src
│   └── tests
│
├── credit-cards # Microservicio de tarjetas de crédito
│   ├── Dockerfile
│   ├── Pipfile
│   ├── README.md
│   └── src
│
├── rf-003 # Microservicio que responde al Requerimiento RF-003
│   ├── Dockerfile
│   ├── Pipfile
│   ├── README.md
│   ├── src
│   └── tests
│
├── rf-004 # Microservicio que responde al Requerimiento RF-004
│   ├── Dockerfile
│   ├── Pipfile
│   ├── README.md
│   ├── src
│   └── tests
│
└── rf-005 # Microservicio que responde al Requerimiento RF-005
   ├── Dockerfile
   ├── Pipfile
   ├── README.md
   ├── src
   └── tests

```

Cada microservicio tiene su propia documentación detallada en su respectivo `README.md`.

### Variables de Entorno en secrets

Dentro del archivo `secrets_template.yaml` se tienen las siguientes variables de entorno declaradas. Su objetivo es poder generar la conexión entre los microservicios y la base de datos en Cloud SQL.

- user: El nombre de usuario administrador de la base de datos
- password: La contraseña del usuario administrador de la base de datos
- host: El entorno en el que ejecuta la base de datos
- port: El número de puerto a través del que se comunican los servicios con la BD.
- name: El nombre de la base de datos.

Dentro del archivo `mail_secrets_template.yaml` se tienen las siguientes variables de entorno declaradas. Su objetivo es configurar ciertas variables para el correcto funcionamiento del servicio de correo.

- MAILJET_API_KEY: Llave del API de MAILJET.
- MAILJET_SECRET_KEY: Llave secreta de MAILJET.
- LOCATION_ID: Identificador de la localización del proyecto (ej. us-central1).
- PROJECT_ID: Identificador del proyecto.
- QUEUE_ID: Identificador de la cola de mensajes.

Dentro del archivo `secrets_truenative_template.yaml` se tienen las siguientes variables de entorno declaradas. Su objetivo es configurar el servicio de TrueNative.

- SECRET_TOKEN: Token secreto de TrueNative.


## Ejecución en Local

El sistema se ejecuta localmente utilizando Docker Compose, lo que permite desplegar los microservicios de la Entrega 1 simultáneamente. Para iniciar el entorno, ejecutar:

```bash
docker-compose up --build
```

Esto levantará los cuatro microservicios y todas sus dependencias.

## Despliegue en Nube

Como proveedor de nube, se hace uso de la plataforma Google Cloud (GCP) y del orquestador de contenedores Kubernetes.

Para realizar el despliegue, es necesario contar con permisos de acceso al proyecto de GCP y haberlo configurado desde la terminal shell de Google CLI con un correo válido y una zona horaria us-central-1.

Adicionalmente, se debe contar con una base de datos creada en Cloud SQL, en la cual se van a almacenar los datos relacionados con los microservicios originales en cuatro tablas independientes entre sí.

A continuación, desde el directorio `deployments` del proyecto, ejecutar en orden los siguientes comandos:

```bash
kubectl apply -f k8s-base-layer-deployment.yaml
kubectl apply -f k8s-new-services-deployment.yaml
kubectl apply -f k8s-ingress-deployment.yaml
```

Esto levantará los microservicios en el cluster de Kubernetes y el ingress que permitirá el enrutamiento hacia los endpoints de cada uno de los microservicios y de los requerimientos funcionales.

Por ultimo, hay que desplegar la función de polling en GCP. Para esto puede seguir las instrucciones especificadas en el README.md de la carpeta de `polling`.

## Uso

Cada microservicio expone un conjunto de APIs que permiten interactuar con sus funcionalidades. Para más información sobre los endpoints y ejemplos de uso, revisar la documentación específica de cada microservicio en sus respectivos `README.md`.

## Pruebas

Cada microservicio hasta la segunda entrega incluye pruebas unitarias utilizando `pytest`. Para ejecutarlas, ingresar a la carpeta del microservicio correspondiente y ejecutar:

```bash
pytest --cov-fail-under=70 --cov=src
```

Esto asegurará que el código (hasta la entrega 2) cumple con un mínimo del 70% de cobertura de pruebas.

## Otras características

El proyecto cuenta con un _pipeline_ de CI/CD utilizando GitHub Actions, que ejecuta las pruebas unitarias y verifica la cobertura de código en cada _push_ a la rama principal. Puede consultarse el archivo `.github/workflows/ci_pipeline.yml` para más detalles. De igual modo, se incluye un archivo `config.yaml` que contiene los metadatos del proyecto que permiten la ejecución del _pipeline_ evaluador.

## Autores

Equipo **Clouddevs**:

- [Daniel Villar González](https://github.com/danielvillarg) - <d.villarg@uniandes.edu.co>
- [Juan Sebastian Urrea Lopez](https://github.com/jsurrea) - <js.urrea@uniandes.edu.co>
- [Nicolás Rincón Sánchez](https://github.com/nrincon2302) - <n.rincon4@uniandes.edu.co>
- [Daniel Escalante Perez](https://github.com/dani32002) - <d.escalante@uniandes.edu.co>
