# Casa Calvo Sur, boceto 3D

- `video/`: recorrido en video.
- `modelo/casa.blend`: modelo editable en Blender. `modelo/casa.glb`: para otros programas 3D.
- `visor/`: visor web interactivo. Para abrirlo en un computador: `python3 -m http.server` dentro de la carpeta y entrar a http://localhost:8000 (necesita internet: la librería 3D se carga de jsdelivr). Con GitHub Pages activado desde la rama `main`, queda abierto en https://santiagoandres1702.github.io/modelado-3d-casa-calvo-sur/
- `fuente/construir.py`: genera la casa. Muros, puertas, ventanas y muebles están ahí en metros, con las coordenadas de los DWG.

## Propuesta de cambios
Los planos V3 quedan intactos. La propuesta (parqueadero cerrado y techado, depósitos, moto loft y dos patios de ropas en el piso 1; baño social con ducha, puerta corrediza y ventana opalina en el piso 2; tres cuartos y dos baños en el apartamento del frente del piso 3) es otra versión de esos pisos en `visor/propuesta/`, que el visor alterna con los botones "Planos V3" y "Mi propuesta".
- Se genera con `python3 fuente/construir.py salida --propuesta --bake 4096 24` y los mismos pasos 3 y 4, guardando en `visor/propuesta/`.
- Láminas comparativas: `node fuente/lamina.js visor comparativo/piso1.png comparativo/piso1.pdf 1` (y lo mismo con 2 o 3, o con P para el parqueadero)

## Rehacer después de un cambio
1. `pip install bpy numpy pyoidn opencv-python-headless pillow scipy`
2. `python3 fuente/construir.py salida --bake 4096 24` (unos 10 min en 4 núcleos)
3. `python3 fuente/luz.py salida/lm.npy visor/luz.jpg 88 salida/casa.glb`
4. Copiar `salida/datos.json` a `visor/` y guardar `salida/casa.glb` comprimido con gzip y en base64 dentro de `visor/casa.json` como `{"gz": "..."}`. Las texturas salen de `python3 fuente/texturas.py visor/tex`
5. Video: `node fuente/capturar.js visor cuadros 1920 1080 24:0/1` y unir los cuadros con ffmpeg.

## Datos y supuestos
- De los planos: muros, puertas, escaleras, baños, cocinas. Del Revit: niveles 0 / 2,40 / 4,80 / 7,20 m.
- De las fotos y videos: materiales, colores, fachada, reja, tejas, vecinos, calle y tipo de luz.
- Cambia frente a lo actual porque así están los planos: piso 3 con dos apartamentos, escalera nueva y habitación independiente en el piso 1.
- Supuestos: placa de 15 cm, altura y antepecho de ventanas, ventanas hacia el vacío en el piso 3, muebles, cubierta plana (hoy sólo hay tejas; la estructura del piso 3 se hará nueva) y qué acabados actuales se conservan.

## Imágenes realistas
`python3 fuente/foto.py MODELO fuente/auto visor/tex SALIDA.png VISTA ANCHO ALTO MUESTRAS` calcula una imagen con luz física (sol, cielo, vidrios y reflejos) desde la salida de `construir.py --propuesta`. Las vistas están al inicio del archivo y los resultados en `comparativo/fotos/`.

El carro parte de un modelo libre con licencia Apache 2.0; ver `fuente/auto/ORIGEN.txt`.
