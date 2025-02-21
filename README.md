# Proyecto Desarrollo de Aplicaciones Nativas en la Nube

## Descripción

En los últimos años, el comercio electrónico y la logística han experimentado un crecimiento acelerado, impulsado por factores globales como la pandemia. Este proyecto busca aprovechar esta tendencia creciente mediante un servicio de intermediación (broker) en el sector de envíos, utilizando un modelo de economía colaborativa que permita optimizar la logística de distribución de paquetes.

## Índice

1. [Estructura](#estructura)
2. [Ejecución](#ejecución)
3. [Uso](#uso)
4. [Pruebas](#pruebas)
5. [Otras características](#otras-características)
6. [Autores](#autores)

## Estructura

El sistema se basa en una arquitectura de microservicios, con cuatro componentes principales:

```
├── LICENSE
├── README.md
├── config.yaml
├── docker-compose.yml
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
└── scores # Microservicio de utilidades
    ├── Dockerfile
    ├── Pipfile
    ├── README.md
    ├── src
    └── tests
```

Cada microservicio tiene su propia documentación detallada en su respectivo `README.md`.

## Ejecución

El sistema se ejecuta utilizando Docker Compose, lo que permite desplegar todos los microservicios simultáneamente. Para iniciar el entorno, ejecutar:

```bash
docker-compose up --build
```

Esto levantará los cuatro microservicios y todas sus dependencias.

## Uso

Cada microservicio expone un conjunto de APIs que permiten interactuar con sus funcionalidades. Para más información sobre los endpoints y ejemplos de uso, revisar la documentación específica de cada microservicio en sus respectivos `README.md`.

## Pruebas

Cada microservicio incluye pruebas unitarias utilizando `pytest`. Para ejecutarlas, ingresar a la carpeta del microservicio correspondiente y ejecutar:

```bash
pytest --cov-fail-under=70 --cov=src
```

Esto asegurará que el código cumple con un mínimo del 70% de cobertura de pruebas.

## Otras características

El proyecto cuenta con un _pipeline_ de CI/CD utilizando GitHub Actions, que ejecuta las pruebas unitarias y verifica la cobertura de código en cada _push_ a la rama principal. Puede consultarse el archivo `.github/workflows/ci_pipeline.yml` para más detalles. De igual modo, se incluye un archivo `config.yaml` que contiene los metadatos del proyecto que permiten la ejecución del _pipeline_ evaluador.

## Autores

Equipo **Clouddevs**:

- [Daniel Villar González](https://github.com/danielvillarg) - <d.villarg@uniandes.edu.co>
- [Juan Sebastian Urrea Lopez](https://github.com/jsurrea) - <js.urrea@uniandes.edu.co>
- [Nicolás Rincón Sánchez](https://github.com/nrincon2302) - <n.rincon4@uniandes.edu.co>
- [Daniel Escalante Perez](https://github.com/dani32002) - <d.escalante@uniandes.edu.co>
