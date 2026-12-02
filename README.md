# Captura de movimiento sin límites

**Captura de movimiento humano sin marcadores mediante visión computacional.**

El proyecto convierte un video grabado con una cámara común (un celular fijo) en una animación 3D en formato **BVH**, lista para importar en **Blender**. No usa trajes, marcadores ni estudio. Usamos un modelo preentrenado de estimación de pose (MediaPipe Pose) y, sobre él, construimos todo lo necesario para pasar de puntos a una animación: limpieza, filtrado, esqueleto, rotaciones, exportación y evaluación.

<p align="center">
  <img src="outputs/previews/wave_01_bvh.gif" alt="Esqueleto BVH generado a partir del video de un saludo" width="420">
</p>

Proyecto final de Visión Computacional · Especialización

**Integrantes:** Juan Santiago Gutiérrez Panesso, Juan Diego López Valencia, Juan Esteban Estacio Alomia, Sebastian Rivas Jimenez

---

## ¿Por qué?

La captura de movimiento tradicional necesita trajes con marcadores o sensores, varias cámaras calibradas y un estudio dedicado. Eso la deja fuera del alcance de animadores independientes, estudiantes y estudios pequeños. Nuestra pregunta fue:

> ¿Podemos obtener una animación corporal útil para un personaje 3D con una sola cámara común y modelos preentrenados?

## Pipeline

```
video (MP4/MOV) → normalización (1280×720, ~30 fps) → MediaPipe Pose Full (33 puntos 2D/3D)
      → limpieza (visibilidad ≥ 0,3, huecos ≤ 5 fotogramas) → filtro Savitzky-Golay (15, 3)
      → esqueleto de 21 articulaciones → rotaciones Euler ZXY + traslación de la cadera
      → archivo BVH → Blender
```

![Pipeline del sistema](outputs/previews/pipeline.png)

| Fase | Notebook | Qué hace |
|---|---|---|
| 1. Recolección | `notebooks/01_recoleccion.ipynb` | Define el problema, documenta los 5 videos y el protocolo de captura |
| 2. Preparación | `notebooks/02_preparacion.ipynb` | Normaliza los videos, extrae los 33 puntos con MediaPipe y los limpia |
| 3. Selección | `notebooks/03_seleccion_modelos.ipynb` | Compara MediaPipe Lite, Full y Heavy, y 11 configuraciones de filtro |
| 4. Implementación | `notebooks/04_implementacion.ipynb` | Construye el esqueleto, calcula rotaciones y exporta los BVH |
| 5. Evaluación | `notebooks/05_evaluacion.ipynb` | Mide precisión (indirecta), estabilidad y tiempo, y analiza aciertos y fallos |
| 6. Interpretación | `Informe_06.docx` | Informe con la interpretación de resultados, la aplicación en Blender, las limitaciones y las conclusiones |

## Datos

Usamos 5 videos grabados por nosotros, uno por movimiento, con un iPhone fijo en un soporte, en exteriores y con una sola persona que dio su consentimiento. Primero probamos el dataset Weizmann, pero su baja resolución (180×144) no permitía detectar a la persona de forma estable.

| Video | Movimiento | Vista |
|---|---|---|
| `bend_01` | agacharse | lateral |
| `jump_01` | saltar | lateral |
| `walk_01` | caminar | lateral |
| `wave_01` | saludar | frontal |
| `turn_01` | girar | frontal |

En total son 1.180 fotogramas tras la normalización, de los cuales 1.053 llegan al BVH.

## Resultados

| Video | Detección % | Error de reconstrucción (mm) | Variación de huesos % | Jitter −% | Amplitud conservada % | Deslizamiento de pies (cm/s) | fps | Criterios cumplidos |
|---|---|---|---|---|---|---|---|---|
| bend_01 | 100,0 | 24,9 | 5,55 | 81,3 | 93,4 | 27,2 | 28,0 | 6/8 |
| jump_01 | 64,6 | 26,6 | 6,70 | 75,3 | 88,3 | 46,7 | 29,6 | 4/8 |
| turn_01 | 100,0 | 21,7 | 4,81 | 80,0 | 95,4 | 66,1 | 29,2 | 7/8 |
| walk_01 | 71,3 | 16,6 | 4,33 | 81,3 | 92,5 | 140,0 | 29,9 | 6/8 |
| wave_01 | 100,0 | 8,1 | 3,95 | 78,2 | 91,3 | 8,0 | 29,1 | 8/8 |
| **Promedio** | **87,2** | **19,6** | **5,07** | **79,2** | **92,2** | — | **29,2** | **31/40** |

- **Precisión (indirecta):** no tenemos una captura de referencia 3D, así que no reportamos MPJPE. El error de reconstrucción mide qué tan fiel es el BVH a los puntos del modelo. La baja detección de `jump_01` y `walk_01` se debe a que la persona entra o sale del cuadro al inicio y al final del clip; en el tramo útil la detección es del 100 %.
- **Estabilidad:** el filtro reduce el temblor (jitter) un 79 % y conserva el 92 % de la amplitud del movimiento. El costo aparece en el salto, que conserva el 88 %.
- **Tiempo:** unos 34 ms por fotograma (≈29 fps) en la CPU de Colab, casi en tiempo real.
- **Principales fallos:** deslizamiento de pies en 4 de 5 videos (el pipeline no fija el pie al suelo) y profundidad inestable en los movimientos con más oclusión.

Umbrales usados: detección ≥ 90 %, error de reconstrucción ≤ 30 mm, variación de huesos ≤ 5 %, reducción de jitter ≥ 30 %, amplitud ≥ 90 %, deslizamiento de pies ≤ 15 cm/s, tiempo ≤ 100 ms por fotograma.

## Estructura del repositorio

```
proyectoMocap/
├── notebooks/          # 01 a 05, uno por fase
├── data/
│   ├── raw/            # videos originales
│   ├── processed/      # videos normalizados (1280×720, ~30 fps)
│   └── landmarks/      # puntos de MediaPipe por video y variante (.npz)
├── models/             # pose_landmarker_{lite,full,heavy}.task
├── outputs/
│   ├── bvh/            # animaciones BVH, con y sin filtro
│   ├── metricas/       # métricas de las fases 4, 5 y 6 (.csv)
│   └── previews/       # figuras, GIFs, videos comparativos y evidencia de Blender
├── docs/               # registro de datos, decisiones, configuraciones y script de Blender
└── Informe_06.docx     # informe de interpretación de resultados (fase 6)
```

## Cómo ejecutarlo

### En Google Colab (recomendado)

1. Sube la carpeta `proyectoMocap` a Google Drive.
2. Abre los notebooks en orden, de `01` a `05`, y ejecútalos completos. Cada notebook monta Drive y encuentra la carpeta del proyecto por sí solo.
3. Los notebooks instalan MediaPipe si falta y descargan el modelo en `models/` si no está.

Los notebooks no repiten trabajo: si un video ya está normalizado o sus puntos ya existen, los reutilizan. Para reprocesar todo, cambia `OVERWRITE = True` en la celda de parámetros del notebook 02.

### En local

```bash
pip install mediapipe opencv-python numpy pandas scipy matplotlib jupyter
export PROYECTO_MOCAP=/ruta/a/proyectoMocap
jupyter notebook notebooks/
```

### Usar un BVH en Blender

1. Abre Blender y ve a la pestaña **Scripting**.
2. Abre `docs/blender_importar_bvh.py`, cambia `CARPETA` por la ruta de `outputs/bvh` y `ARCHIVO` por el BVH que quieras (por ejemplo, `wave_01.bvh`).
3. Ejecuta el script y dale **Play**. El esqueleto se puede transferir a un personaje (retargeting).

También puedes usar **Archivo > Importar > Motion Capture (.bvh)**, con *Forward* = -Z y *Up* = Y.

## Limitaciones

- La precisión se mide de forma indirecta, porque no hay captura de referencia 3D.
- El esqueleto no tiene dedos y no recupera la torsión del antebrazo ni de la cabeza.
- Con una sola cámara, la profundidad se estima y se vuelve inestable con oclusiones.
- Los pies patinan porque el pipeline no impone el contacto con el suelo.
- El filtro recorta los movimientos rápidos y necesita fotogramas futuros, así que no sirve tal cual para uso en vivo.
- El alcance es acotado: una persona, cámara fija y cinco movimientos con un clip cada uno.

## Trabajo futuro

- Evaluar con datos con referencia 3D (3DPW, Human3.6M) y PA-MPJPE.
- Detectar el contacto del pie y fijarlo al suelo con cinemática inversa (IK).
- Probar modelos 3D basados en cuerpo paramétrico (WHAM, MotionBERT) y un filtro adaptativo (One Euro).
- Agregar manos y cara con MediaPipe Holistic.
- Ampliar los datos (más clips y personas) y llevar el pipeline a una aplicación con controles de calidad.

## Créditos y licencias de terceros

- [MediaPipe Pose Landmarker](https://ai.google.dev/edge/mediapipe/solutions/vision/pose_landmarker) (Google), licencia Apache 2.0. Los modelos `.task` se descargan de `storage.googleapis.com/mediapipe-models`.
- [Blender](https://www.blender.org/) para importar y visualizar los BVH.
- Los videos de `data/` son grabaciones propias del equipo, con el consentimiento de la persona que aparece en ellos.
