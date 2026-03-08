# Answer The Public - Local Python Edition

Herramienta local de investigacion SEO multi-plataforma con interfaz web. Clon de Answer The Public que scrappea autocompletados de Google, YouTube, Bing, Amazon y Google Shopping, integra Google Trends, y genera reportes profesionales con Claude Code.

## Caracteristicas

- **5 plataformas**: Google, YouTube, Bing, Amazon, Google Shopping
- **6 categorias de busqueda**: Preguntas, Preposiciones, Comparaciones, Comercial, Long-Tail, Alfabetico A-Z
- **~103 modificadores** por plataforma para descubrir keywords ocultas
- **Google Trends integrado**: Tendencia 12 meses, paises top, rising queries, scores relativos
- **Interfaz web dark mode** con tabs por plataforma, filtros por categoria, sparklines
- **Auto-guardado**: CSV + JSON enriquecido al finalizar cada busqueda
- **Analisis profesional**: Skill de Claude Code que genera reportes completos de SEO, marketing, hooks, ads copy, scoring y mas

## Requisitos

- Python 3.8+
- Flask
- pytrends (para Google Trends)

## Instalacion

```bash
# Clonar o copiar la carpeta del proyecto
cd SEO/

# Instalar dependencias
pip install flask pytrends

# En macOS con Python del sistema:
pip install flask pytrends --break-system-packages
```

## Uso

### 1. Interfaz Web (seo_app.py)

```bash
python3 seo_app.py
```

Abrir el navegador en **http://localhost:5050**

1. Escribir la keyword a investigar (ej: "keratina", "ampolla de cabello")
2. Seleccionar las plataformas deseadas (chips en la interfaz)
3. Activar/desactivar Google Trends (toggle)
4. Click en **Buscar**
5. Esperar a que termine (~5-15 min dependiendo de plataformas seleccionadas)
6. Explorar resultados por plataforma y categoria en las tabs
7. Descargar CSV o usar los archivos auto-guardados en `Reportes/`

### 2. Script de consola (seo.py)

```bash
python3 seo.py
```

Version simplificada que busca solo en Google y exporta CSV por consola.

### 3. Analisis con Claude Code (SEMO)

Una vez que tengas archivos en la carpeta `Reportes/`, usa Claude Code para generar un analisis profesional:

```
SEMO Reportes/seo_keratina_20260308.csv
```

Tambien funciona con:
- `analizar reporte seo Reportes/seo_keratina_20260308.csv`
- `analizar csv seo {archivo}`
- `seo-analyzer {archivo}`

El analisis genera un reporte markdown (`ANALISIS-SEO-[keyword].md`) con:

| Seccion | Descripcion |
|---------|-------------|
| Resumen Ejecutivo | Hallazgos clave en 3-5 puntos |
| Distribucion de Datos | Conteos por plataforma, categoria e intencion |
| Scoring de Oportunidades | Score 1-100 por cluster (demanda, intent, competencia, trend) |
| Keywords de Oro | Sugerencias que aparecen en 2+ plataformas |
| Clusters de Contenido | Agrupacion tematica con recomendaciones |
| Plan de Contenido | 15+ piezas de contenido concretas con formato y prioridad |
| Titulos SEO | Titulos optimizados para CTR (<60 chars) + meta descriptions |
| Hooks para Contenido | Hooks listos para video, blog y redes sociales |
| Angulos Virales | Ideas con potencial viral + hashtags sugeridos |
| Copy para Ads | 5 propuestas para Facebook/Instagram Ads |
| Email Marketing | Subject lines + secuencia de 3 emails |
| CTAs por Intencion | Call to actions personalizados por tipo de busqueda |
| Oportunidades de Venta | Keywords transaccionales, marcas, precios buscados |
| Analisis por Plataforma | Recomendaciones especificas por cada plataforma |
| Marcas y Competencia | Marcas, productos, ingredientes, ubicaciones detectadas |
| Gaps de Mercado | Oportunidades no explotadas |
| Proximos Pasos | Acciones concretas ordenadas por prioridad |

## Estructura del Proyecto

```
SEO/
├── seo_app.py              # App principal Flask (v3.0)
├── seo.py                  # Script de consola original
├── templates/
│   └── index.html          # Frontend web (dark mode)
├── Reportes/               # Archivos generados automaticamente
│   ├── seo_keratina_20260308.csv
│   ├── seo_keratina_20260308_analisis.json
│   ├── ANALISIS-SEO-keratina.md
│   └── ...
└── README.md
```

## Archivos de Salida

Cada busqueda genera 2 archivos en `Reportes/`:

### CSV (`seo_[keyword]_[fecha].csv`)
Formato plano para Excel/Google Sheets:
```
Plataforma,Categoria,Modificador,Sugerencia,Tendencia_Score,Keyword
Google,Preguntas,como usar,como usar keratina en casa,75.2,keratina
```

### JSON enriquecido (`seo_[keyword]_[fecha]_analisis.json`)
Datos procesados para analisis con Claude:
- Metadata de busqueda
- Sugerencias con plataformas, categorias y scores
- Keywords cross-platform pre-calculadas
- Google Trends completo (12 meses, paises, related/rising queries)

## Plataformas Soportadas

| Plataforma | API | Mejor para |
|-----------|-----|-----------|
| Google | Autocomplete API | SEO organico, blog posts, articulos |
| YouTube | Suggest API | Video marketing, tutoriales, reviews |
| Bing | Autosuggest API | SEO alternativo, audiencia Microsoft |
| Amazon | Completion API | E-commerce, productos, intenciones de compra |
| Google Shopping | Autocomplete API | Productos, campanas Shopping, fichas |

## Notas

- Las APIs de autocompletado son publicas y gratuitas pero pueden tener rate limiting
- Google Trends agrega ~2-3 min extra al tiempo de busqueda por los delays necesarios
- Amazon funciona mejor con keywords en ingles (limitacion del mercado)
- Los reportes SEMO requieren tener Claude Code instalado y configurado
- El puerto por defecto es 5050 (configurable en `seo_app.py`)
