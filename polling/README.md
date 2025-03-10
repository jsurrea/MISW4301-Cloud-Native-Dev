# Polling function

Esta carpeta contiene la función como servicio de polling generica de la aplicación. En el contexto de la aplicación, la función recibe solicitudes de polling de una cola de tareas. Las solicitudes de polling consisten en un servicio para vigilar y un servicio para notificar. Al realizar el polling, si el trabajo asincronico acabó, se envia la respuesta del servicio objetivo del polling al servicio para notificar mediante un webhook, de lo contrario se retorna un codigo 400 lo que retorna la tarea a la cola.


## Índice

1. [Estructura](#estructura)
2. [Ejecución](#ejecución)
3. [Uso](#uso)
4. [Otras caracteristicas](#otras-Características)
5. [Autor](#autor)

## Estructura

```plaintext
├── main.py # Implementación de la función.
├── README.md # Documentación de la función.
└── requirements.txt # Archivo con la declaración de las dependencias.
```
## Ejecución

Para realizar la ejecución de la función debera tener un proyecto configurado con los APIs necesarios para la publicación de funciones en GCP y haber configurado el cliente de `gcloud` localmente.

```bash
cd polling
gcloud functions deploy polling-function --entry-point polling --runtime python39 --trigger-http --allow-unauthenticated --memory 128Mi --region us-central1 --timeout 120 --min-instances 0 --max-instances 1
```

## Uso

### Solicitud de polling

<table>
<tr>
<td> Método </td>
<td> POST </td>
</tr>
<tr>
<td> Ruta </td>
<td> N/A </td>
</tr>
<tr>
<td> Parámetros </td>
<td> N/A </td>
</tr>
<td> Encabezados </td>
<td> N/A </td>
</tr>
<tr>
<td> Cuerpo </td>
<td>

```json
{
    "webhook": {
        "method": metodo del webhook,
        "url": URL del webhook,
        "successCode": Codigo de respuesta exitosa,
        "headers": headers para el webhook,
    },
    "objective": {
        "method": metodo del objetivo de polling,
        "url": URL del objetivo de polling,
        "waitCode": Codigo de respuesta que significa que hay que continuar con el polling,
        "headers": headers para el webhook
    }
}
```
</td>
</tr>
<tr>
<td> Token de autenticación </td>
<td> Usando el token secreto <strong>SECRET_TOKEN</strong> definido como variable de ambiente.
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
<td> La tarea asincronica no ha acabado. </td>
<td> N/A </td>
</tr>
<tr>
<td> 200 </td>
<td> La tarea asincronica acabó. </td>
<td>

N/A

</td>
</tr>
</tbody>
</table>

## Otras Características

La función es generica, lo que significa que se podria reutilizar para hacer polling a diversos servicios. La función en el contexto de la aplicación recibe tareas de una cola configurada en GCP, no obstante, esta cuenta con el endpoint que podria ser invocado directamente.

## Autor

[Daniel Escalante Perez](https://github.com/dani32002) - <d.escalante@uniandes.edu.co>