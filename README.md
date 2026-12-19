<p align="center">
  <img src="media/readme/banner.png" alt="Radar Mutuo: del ruido al criterio" width="100%">
</p>

# Radar Mutuo · Automatización editorial con Python

**¿Qué novedades de IA justifican la atención de un equipo editorial, y con qué evidencia?** Radar transforma feeds dispersos en un brief con fuentes, estados y criterios visibles. El proceso genera insumos para que una persona decida qué llevar a un programa o publicar en redes; no publica esas piezas automáticamente.

[**Ver el brief en GitHub Pages**](https://federicoramos67.github.io/Radar-Mutuo/) · [**Ver una edición en JSON**](docs/datos/2026-12-18.json) · [Video de 32 s](media/radar-promo.mp4) · [Presentación](media/radar-presentacion.pdf)

## Una ejecución que podés auditar

La edición del **18 de diciembre de 2026** registra respuesta de **21 de 22 fuentes configuradas**, **94 entradas recientes**, **30 historias evaluadas** y **2 seleccionadas para el brief**. La [ejecución de Actions](https://github.com/federicoramos67/Radar-Mutuo/actions/runs/50335339584) terminó correctamente; el [JSON de esa edición](docs/datos/2026-12-18.json) permite revisar las fuentes, las decisiones y el estado del modelo. Es evidencia de una corrida real de la versión publicada, no una evaluación general de exactitud editorial, una garantía de puntualidad ni una medición del tiempo ahorrado.

## Cómo pasa de 22 feeds a un brief

| Etapa | Qué hace y cómo comprobarlo |
|---|---|
| **1. Recolectar y limpiar** | Lee RSS y Atom, quita duplicados y aplica filtros por tema y fecha. [Lectura de feeds](radar/fuentes.py) · [Limpieza](radar/limpieza.py) |
| **2. Agrupar y clasificar** | El código propone historias relacionadas; el modelo puede ayudar a agruparlas. Reglas explícitas separan lo corroborado, los comunicados y lo que queda sin confirmar. [Reglas de verificación](radar/verificacion.py) |
| **3. Priorizar** | Ordena por señal, impacto, conversación y antihype. La rúbrica usa cuatro ejes de 0 a 5; se documentan puntajes y motivos de descarte. [Rúbrica](radar/config.py) · [Selección editorial](radar/editor.py) |
| **4. Redactar y controlar** | Cuando hay respuesta del modelo, genera una nota y borradores en voseo. Busca cifras sin respaldo, lenguaje promocional y afirmaciones que el material del feed no sostiene. Tras intentar corregir una vez, repite la revisión mecánica y semántica; si esta última falla o devuelve un contrato inválido, conserva las alertas semánticas anteriores. [Control de fidelidad](radar/fidelidad.py) |
| **5. Guardar y publicar** | Produce HTML, archivo histórico y JSON por edición. GitHub Actions ejecuta pruebas antes de generar el brief y luego despliega a GitHub Pages. [Orquestación en Python](radar/__main__.py) · [Workflow](.github/workflows/radar.yml) |

**Por qué separé las reglas del modelo:** dos medios de dominios distintos, o una fuente oficial con cobertura adicional, son señales distintas de un comunicado sin cobertura. Un lanzamiento o una investigación con datos de origen oficial puede clasificarse como fuente primaria; eso respalda que el anuncio o trabajo existe, no valida todas sus cifras. El modelo ayuda a identificar la naturaleza de la nota, pero el código asigna su estado. Dos dominios tampoco garantizan que la cobertura sea realmente independiente.

**Alcance del control:** `verificada` conserva el nombre del estado interno y describe una regla de cobertura, no una certificación de verdad o independencia editorial. La comparación usa principalmente títulos y resúmenes de feeds, no el artículo completo. El informe JSON distingue `revision_modelo` de `revision_modelo_final`; la segunda revisión se solicita cuando hubo un intento de corrección y puede agregar latencia o consumo de cuota. Que el modelo no señale errores tampoco demuestra exactitud editorial general.

## Qué pasa cuando algo falla

- **Una fuente no responde:** las demás siguen y el fallo queda visible. Si no responde ninguna, el proceso termina con error y no continúa al despliegue.
- **El modelo falla o no hay clave:** el sistema puede generar el brief con puntajes de respaldo, sin los borradores que requieren el modelo. El estado y los errores quedan en la edición. [Cliente, reintentos y respaldo](radar/modelo.py)
- **Falla una prueba:** el workflow se detiene antes de generar y publicar una nueva edición. La tarea está configurada para iniciarse a diario a las 07:18 de Montevideo (10:18 UTC); GitHub Actions puede demorar el inicio.

## Cómo evaluarlo en pocos minutos

1. **Abrí el [brief](https://federicoramos67.github.io/Radar-Mutuo/)** y elegí una historia. Revisá sus fuentes y comparala con una marcada como sin confirmar.
2. **Contrastá con [una edición en JSON](docs/datos/2026-12-18.json).** Mirá `fuentes`, `todo_lo_revisado` y `fidelidad` para seguir el rastro de selección y revisión.
3. **Corré [las pruebas](tests/test_radar.py).** Hay casos para caída de una fuente, agrupación, rumores, cifras inventadas y generación sin el modelo. Usan datos y clientes de prueba; no necesitás clave ni paquetes externos de Python.

<p align="center">
  <img src="media/readme/brief-movil.png" alt="Captura del brief en el celular" width="31%">
  &nbsp;
  <img src="media/readme/brief-escritorio.png" alt="Captura del brief en computadora" width="63%">
</p>

## Reproducir o desplegar

Con **[uv](https://docs.astral.sh/uv/)** y Python 3.12:

```bash
git clone https://github.com/federicoramos67/Radar-Mutuo.git
cd Radar-Mutuo
uv run --no-project --python 3.12 python -m unittest discover -s tests -v
uv run --no-project --python 3.12 python -m radar
```

La generación consulta feeds públicos y deja la salida local en `docs/index.html`. Sin clave funciona en modo de respaldo. Para probar redacción asistida, configurá `GROQ_API_KEY` en el entorno local sin escribirla en el código. El proveedor aplica sus propias cuotas y condiciones.

Para desplegar en un **fork**, guardá `GROQ_API_KEY` como secreto de Actions, ejecutá **Radar diario → Run workflow** y configurá **Settings → Pages** para publicar desde la rama `gh-pages` cuando exista. Las fuentes, la rúbrica y la voz se ajustan en [`radar/config.py`](radar/config.py) sin editar la lógica. [Licencia MIT](LICENSE)

---

Caso de portafolio de [**Federico Ramos**](https://github.com/federicoramos67), Montevideo, Uruguay. Propuesto para Canal Mutuo. Combina **automatización en Python, control de calidad de datos y trazabilidad**: no solo importa que el proceso corra, sino que alguien pueda explicar por qué entró cada nota y qué hacer cuando la evidencia no alcanza.
