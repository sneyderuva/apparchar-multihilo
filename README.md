# Apparchar · Boletería bajo carga

Proyecto Final de **Programación en Red y Multihilo** · Unitrópico, Yopal.
Autor: Freddy Sneyder Cedeño Uva · Docente: Julián Alberto Ramírez Losada.

Apparchar es una plataforma de venta y validación de boletas diseñada para sostener
ventas flash con cientos de compradores simultáneos, sin sobreventa de sillas y con
respuesta controlada ante picos de tráfico. Está construida únicamente con la
biblioteca estándar de Python: no requiere instalar dependencias.

## Características

| Componente | Solución de concurrencia | Resultado medido |
|---|---|---|
| Servidor web (puerto 8080) | Pool de 8 hilos + semáforo de 16 conexiones | Con 50 solicitudes a `/lento`: 16 atendidas, 10 rechazadas (429) y 24 en cola saturada (503) |
| Venta de sillas | `Lock` por evento y por localidad, con orden fijo para evitar interbloqueos | 200 compradores para 60 sillas: 0 sobreventas |
| Caja de pagos | Cola `queue.Queue` con 3 cajeros | 60 órdenes: 18,0 s con 1 cajero y 6,0 s con 3 |
| Reservas | Hilo vigilante: vencen a los 90 s y liberan la silla | Estado guardado en JSON cada 3 s |
| Puertas de acceso (puerto 9090) | Servidor TCP con un hilo por puerta (máximo 6) y cliente Tkinter | PC y celular validando al mismo tiempo |
| Límite de tasa | 40 solicitudes por 10 s por IP y 5 compras por minuto | Respuesta 429 al exceder |
| Experimento comparativo | `asyncio` frente a pool y hilo por cliente | 100 clientes: pool 13,1 s; asyncio 1,0 s |

Sin candado se vendieron entre 162 y 191 boletas para 60 sillas; con candado, exactamente 60.

## Requisitos

- Python 3.10 o superior (probado en 3.10 y 3.13).
- Tkinter (incluido en el instalador oficial de Python para Windows) para el cliente de puerta.
- Sistema operativo: Windows (lanzadores `.bat`); los scripts también corren en Linux y macOS con `python3`.

## Ejecución rápida (Windows)

Doble clic en los lanzadores de la raíz, en este orden:

| Archivo | Función |
|---|---|
| `1_INICIAR_APPARCHAR.bat` | Inicia el servidor web (8080) y el servidor de puertas (9090) |
| `2_ABRIR_PUERTA.bat` | Abre un cliente de puerta (interfaz Tkinter) |
| `3_VENTA_FLASH_200_COMPRADORES.bat` | Simula 200 compradores para el evento `standup-llanero` |
| `4_DEMO_CARRERA_SIN_Y_CON_LOCK.bat` | Demuestra la condición de carrera sin candado y con candado |
| `5_EXPERIMENTO_ASYNCIO.bat` | Compara pool de hilos, hilo por cliente y asyncio |
| `6_PRUEBAS_AUTOMATICAS.bat` | Ejecuta las 9 pruebas automáticas |
| `7_PRUEBA_DE_CARGA_LAMINA_06.bat` | Prueba de carga contra `/lento` |

## Ejecución por línea de comandos

```bash
cd codigo
python apparchar.py                         # servidor: http://localhost:8080
python cliente_puerta.py                    # cliente de puerta (otra terminal)
python simulador_compradores.py standup-llanero 200
python demo_carrera.py
python experimento_asyncio.py 100
python pruebas_apparchar.py                 # 9 pruebas
python prueba_carga.py /lento 127.0.0.1
```

Desde otro dispositivo de la misma red, el servidor imprime su dirección
(por ejemplo `http://192.168.x.x:8080`) para abrir la boletería desde un celular.

## Estructura

```
codigo/                      Código fuente
  apparchar.py               Punto de entrada: rutas web, persistencia y vigilante
  servidor_web.py            Servidor HTTP propio: pool, semáforo y límite de tasa
  taquilla.py                Eventos, localidades, reservas, órdenes y cajeros
  servidor_puertas.py        Servidor TCP de validación de ingresos
  cliente_puerta.py          Cliente de puerta (Tkinter)
  datos.py, plantillas.py    Datos de eventos y vistas HTML
  simulador_compradores.py   Venta flash con compradores concurrentes
  demo_carrera.py            Carrera de datos sin candado frente a con candado
  experimento_asyncio.py     Comparación de modelos de concurrencia
  pruebas_apparchar.py       Pruebas automáticas (unittest)
  prueba_carga.py            Generador de carga para el servidor web
documento/                   Documento del proyecto (ICONTEC), Word y PDF
plan_b_sitio_web_bajo_carga/ Versión previa del sitio web bajo carga
CONSTRUIR_EJECUTABLES.bat    Genera los .exe con PyInstaller (carpeta ejecutable/)
```

## Protocolo de puertas (TCP, puerto 9090)

Mensajes de texto terminados en salto de línea: `EVENTOS`, `HOLA`, `VALIDAR`,
`CHAO` e `INGRESOS`. Cada puerta conectada se atiende en un hilo propio, con un
máximo de 6 puertas simultáneas.

## Ejecutables (opcional)

`CONSTRUIR_EJECUTABLES.bat` instala PyInstaller y genera en `ejecutable/`:
`ApparcharServidor.exe`, `PuertaApparchar.exe`, `VentaFlash.exe` y `DemoCarrera.exe`.
Los binarios no se versionan en este repositorio.

## Documentación

El informe completo, con diagramas de clases y arquitectura, análisis de concurrencia,
evidencias y manual de ejecución, está en [`documento/`](documento/).
