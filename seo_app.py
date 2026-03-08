"""
Answer The Public - Version Local Python (Multi-Plataforma + Google Trends)
Interfaz web para investigacion de contenido en tendencia.
Ejecutar: python3 seo_app.py
Abrir: http://localhost:5050
"""

import urllib.request
import urllib.parse
import json
import time
import csv
import io
import os
import threading
from datetime import datetime
from flask import Flask, render_template, request, jsonify, Response

app = Flask(__name__)

# Estado global de busquedas en progreso
busquedas_activas = {}

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
}


# ============================================================
#  PLATAFORMAS DE BUSQUEDA
# ============================================================

PLATAFORMAS = {
    "google": {
        "nombre": "Google",
        "icono": "G",
        "color": "#4285f4",
        "descripcion": "Busquedas organicas en Google",
    },
    "youtube": {
        "nombre": "YouTube",
        "icono": "Y",
        "color": "#ff0000",
        "descripcion": "Lo que la gente busca en YouTube",
    },
    "bing": {
        "nombre": "Bing",
        "icono": "B",
        "color": "#00809d",
        "descripcion": "Busquedas en Bing / Microsoft",
    },
    "amazon": {
        "nombre": "Amazon",
        "icono": "A",
        "color": "#ff9900",
        "descripcion": "Lo que la gente busca para comprar",
    },
    "shopping": {
        "nombre": "Google Shopping",
        "icono": "S",
        "color": "#5f6368",
        "descripcion": "Productos en Google Shopping",
    },
}


# ============================================================
#  CONFIGURACION DE CATEGORIAS
# ============================================================

CATEGORIAS = {
    "preguntas": {
        "nombre": "Preguntas",
        "icono": "help-circle",
        "color": "#6366f1",
        "posicion": "prefijo",
        "modificadores": [
            "que es", "que son", "que tipo de",
            "como usar", "como aplicar", "como hacer", "como elegir",
            "por que usar", "por que se usa", "por que",
            "cuando usar", "cuando aplicar", "cuando es mejor",
            "donde comprar", "donde conseguir", "donde encontrar",
            "cual es mejor", "cual es la diferencia", "cual elegir",
            "quien usa", "quien necesita", "quien vende",
            "para que sirve", "para que se usa",
            "es buena", "es malo", "es seguro", "es necesario",
        ]
    },
    "preposiciones": {
        "nombre": "Preposiciones",
        "icono": "link",
        "color": "#8b5cf6",
        "posicion": "sufijo",
        "modificadores": [
            "con", "sin", "para", "contra",
            "en", "de", "como", "sobre",
            "antes de", "despues de", "junto con",
            "cerca de", "dentro de",
        ]
    },
    "comparaciones": {
        "nombre": "Comparaciones",
        "icono": "git-compare",
        "color": "#ec4899",
        "posicion": "sufijo",
        "modificadores": [
            "vs", "o", "mejor que", "peor que",
            "diferencia entre", "comparado con",
            "similar a", "alternativa a",
        ]
    },
    "comercial": {
        "nombre": "Comercial",
        "icono": "shopping-cart",
        "color": "#f59e0b",
        "posicion": "sufijo",
        "modificadores": [
            "precio", "barato", "oferta", "descuento",
            "mejor marca", "recomendado", "top",
            "opiniones", "resena", "vale la pena",
            "comprar", "tienda", "envio gratis",
        ]
    },
    "contexto": {
        "nombre": "Long-Tail",
        "icono": "trending-up",
        "color": "#10b981",
        "posicion": "sufijo",
        "modificadores": [
            "para principiantes", "profesional", "casero",
            "natural", "rapido", "facil",
            "paso a paso", "tutorial", "guia",
            "beneficios", "efectos", "resultados",
            "2025", "2026", "tendencia",
        ]
    },
    "alfabetico": {
        "nombre": "Alfabetico A-Z",
        "icono": "type",
        "color": "#06b6d4",
        "posicion": "sufijo",
        "modificadores": list("abcdefghijklmnopqrstuvwxyz"),
    },
}


# ============================================================
#  FUNCIONES DE SUGGEST POR PLATAFORMA
# ============================================================

def _request(url, intentos=3):
    """Hace un request HTTP con reintentos."""
    peticion = urllib.request.Request(url, headers=HEADERS)
    for intento in range(intentos):
        try:
            with urllib.request.urlopen(peticion, timeout=10) as resp:
                return resp.read().decode('utf-8')
        except Exception:
            if intento < intentos - 1:
                time.sleep(2 * (intento + 1))
    return None


def suggest_google(query):
    """Google Autocomplete."""
    q = urllib.parse.quote(query)
    text = _request(f"http://suggestqueries.google.com/complete/search?client=chrome&q={q}&hl=es")
    if text:
        return json.loads(text)[1]
    return []


def suggest_youtube(query):
    """YouTube Autocomplete."""
    q = urllib.parse.quote(query)
    text = _request(f"https://suggestqueries.google.com/complete/search?client=youtube&ds=yt&q={q}&hl=es")
    if text:
        start = text.index('(') + 1
        end = text.rindex(')')
        data = json.loads(text[start:end])
        return [item[0] for item in data[1]]
    return []


def suggest_bing(query):
    """Bing Autocomplete."""
    q = urllib.parse.quote(query)
    text = _request(f"https://api.bing.com/osjson.aspx?query={q}&language=es")
    if text:
        return json.loads(text)[1]
    return []


def suggest_amazon(query):
    """Amazon Autocomplete — consulta Amazon US + Mexico para maximo cobertura."""
    q = urllib.parse.quote(query)
    resultados = []
    vistas = set()

    # Amazon US (ATVPDKIKX0DER) — funciona con espanol e ingles
    MARKETPLACES = [
        ("https://completion.amazon.com/api/2017/suggestions"
         f"?mid=ATVPDKIKX0DER&alias=aps&prefix={q}"
         "&event=onKeyPress&limit=10&fb=1&suggestion-type=KEYWORD"),
        ("https://completion.amazon.com.mx/api/2017/suggestions"
         f"?mid=A1AM78C64UM0Y8&alias=aps&prefix={q}"
         "&event=onKeyPress&limit=10&fb=1&suggestion-type=KEYWORD"),
    ]

    for url in MARKETPLACES:
        text = _request(url)
        if text:
            try:
                data = json.loads(text)
                for s in data.get('suggestions', []):
                    val = s.get('value', '')
                    if val and val.lower() not in vistas:
                        vistas.add(val.lower())
                        resultados.append(val)
            except Exception:
                pass

    return resultados


def suggest_shopping(query):
    """Google Shopping Autocomplete."""
    q = urllib.parse.quote(query)
    text = _request(f"http://suggestqueries.google.com/complete/search?client=chrome&q={q}&hl=es&tbm=shop")
    if text:
        return json.loads(text)[1]
    return []


# Mapa de funciones por plataforma
SUGGEST_FN = {
    "google": suggest_google,
    "youtube": suggest_youtube,
    "bing": suggest_bing,
    "amazon": suggest_amazon,
    "shopping": suggest_shopping,
}


# ============================================================
#  GOOGLE TRENDS
# ============================================================

def obtener_trends(keyword, sugerencias_unicas):
    """
    Obtiene datos de Google Trends para la keyword principal y las top sugerencias.
    Retorna dict con tendencia, paises, y scores relativos de sugerencias.
    """
    try:
        from pytrends.request import TrendReq
    except ImportError:
        return {"error": "pytrends no instalado", "disponible": False}

    trends_data = {
        "disponible": True,
        "keyword_principal": {},
        "tendencia_12m": [],
        "paises": [],
        "sugerencias_scores": {},
        "rising_queries": [],
        "related_top": [],
    }

    try:
        pytrends = TrendReq(hl='es', tz=360)

        # 1. Tendencia de la keyword principal (12 meses)
        pytrends.build_payload([keyword], cat=0, timeframe='today 12-m', geo='', gprop='')
        iot = pytrends.interest_over_time()
        if not iot.empty:
            series = iot[keyword]
            trends_data["keyword_principal"] = {
                "promedio": round(float(series.mean()), 1),
                "maximo": int(series.max()),
                "minimo": int(series.min()),
                "actual": int(series.iloc[-1]),
                "hace_3m": int(series.iloc[-13]) if len(series) > 13 else int(series.iloc[0]),
            }
            # Tendencia: subiendo, bajando o estable
            actual = trends_data["keyword_principal"]["actual"]
            hace_3m = trends_data["keyword_principal"]["hace_3m"]
            if actual > hace_3m * 1.15:
                trends_data["keyword_principal"]["tendencia"] = "subiendo"
            elif actual < hace_3m * 0.85:
                trends_data["keyword_principal"]["tendencia"] = "bajando"
            else:
                trends_data["keyword_principal"]["tendencia"] = "estable"

            # Serie temporal para grafico
            for fecha, valor in series.items():
                trends_data["tendencia_12m"].append({
                    "fecha": fecha.strftime("%Y-%m-%d"),
                    "valor": int(valor),
                })

        time.sleep(1.5)

        # 2. Interes por pais
        try:
            regions = pytrends.interest_by_region(resolution='COUNTRY', inc_low_vol=False)
            if not regions.empty:
                top_paises = regions[regions[keyword] > 0].sort_values(keyword, ascending=False).head(15)
                for pais, row in top_paises.iterrows():
                    trends_data["paises"].append({
                        "pais": pais,
                        "interes": int(row[keyword]),
                    })
        except Exception:
            pass

        time.sleep(1.5)

        # 3. Related queries
        try:
            related = pytrends.related_queries()
            if keyword in related:
                if related[keyword]['top'] is not None:
                    for _, row in related[keyword]['top'].head(15).iterrows():
                        trends_data["related_top"].append({
                            "query": row['query'],
                            "value": int(row['value']),
                        })
                if related[keyword]['rising'] is not None:
                    for _, row in related[keyword]['rising'].head(15).iterrows():
                        val = row['value']
                        trends_data["rising_queries"].append({
                            "query": row['query'],
                            "value": str(val),
                        })
        except Exception:
            pass

        time.sleep(1.5)

        # 4. Scores relativos para top sugerencias (en lotes de 5)
        # Seleccionar las sugerencias mas cortas (mas populares) y unicas
        top_sugs = sorted(sugerencias_unicas, key=len)[:50]
        # Filtrar muy cortas o que sean igual a la keyword
        top_sugs = [s for s in top_sugs if s.lower() != keyword.lower() and len(s) > 5][:40]

        # Comparar en lotes de 4 (+ keyword como referencia)
        for i in range(0, min(len(top_sugs), 20), 4):
            batch = top_sugs[i:i+4]
            compare_list = [keyword] + batch
            try:
                pytrends.build_payload(compare_list, cat=0, timeframe='today 3-m', geo='', gprop='')
                iot_batch = pytrends.interest_over_time()
                if not iot_batch.empty:
                    means = iot_batch.drop(columns='isPartial', errors='ignore').mean()
                    kw_base = max(float(means.get(keyword, 1)), 1)
                    for sug in batch:
                        if sug in means:
                            score = round(float(means[sug]) / kw_base * 100, 1)
                            trends_data["sugerencias_scores"][sug] = {
                                "score_relativo": min(score, 100),
                                "promedio_absoluto": round(float(means[sug]), 1),
                            }
            except Exception:
                pass
            time.sleep(2)

    except Exception as e:
        trends_data["error"] = str(e)

    return trends_data


# ============================================================
#  LOGICA DE BUSQUEDA
# ============================================================

def ejecutar_busqueda(busqueda_id, keyword, plataformas_seleccionadas, incluir_trends, keyword_en=None):
    """Ejecuta la busqueda completa en background."""
    estado = busquedas_activas[busqueda_id]
    estado["status"] = "running"

    total_mods = sum(len(c["modificadores"]) for c in CATEGORIAS.values())
    # Si trends, agregar ~10% extra al progreso
    total_pasos = total_mods * len(plataformas_seleccionadas)
    if incluir_trends:
        total_pasos = int(total_pasos * 1.1)
    procesados = 0

    # Modificadores en ingles para Amazon cuando se usa keyword_en
    MODS_EN = {
        "preguntas": {
            "posicion": "prefijo",
            "modificadores": [
                "what is", "how to use", "how to apply", "how to make",
                "why use", "why is", "when to use", "where to buy",
                "which is best", "is it good", "is it safe",
                "best way to", "can you",
            ]
        },
        "preposiciones": {
            "posicion": "sufijo",
            "modificadores": [
                "with", "without", "for", "against",
                "in", "on", "before", "after",
                "near", "like",
            ]
        },
        "comparaciones": {
            "posicion": "sufijo",
            "modificadores": [
                "vs", "or", "better than", "compared to",
                "similar to", "alternative to",
            ]
        },
        "comercial": {
            "posicion": "sufijo",
            "modificadores": [
                "price", "cheap", "deal", "discount",
                "best brand", "recommended", "top rated",
                "review", "worth it", "buy", "free shipping",
            ]
        },
        "contexto": {
            "posicion": "sufijo",
            "modificadores": [
                "for beginners", "professional", "homemade",
                "natural", "fast", "easy",
                "step by step", "tutorial", "guide",
                "benefits", "results", "2025", "2026",
            ]
        },
        "alfabetico": {
            "posicion": "sufijo",
            "modificadores": list("abcdefghijklmnopqrstuvwxyz"),
        },
    }

    for plat_id in plataformas_seleccionadas:
        if estado.get("cancelar"):
            estado["status"] = "cancelled"
            return

        suggest_fn = SUGGEST_FN.get(plat_id)
        if not suggest_fn:
            continue

        plat_nombre = PLATAFORMAS[plat_id]["nombre"]
        estado["resultados"][plat_id] = {}

        # Usar keyword en ingles + modificadores en ingles para Amazon
        usar_en = (plat_id == "amazon" and keyword_en)
        kw_actual = keyword_en if usar_en else keyword

        for cat_id, cat_config in CATEGORIAS.items():
            if estado.get("cancelar"):
                estado["status"] = "cancelled"
                return

            # Si Amazon con keyword_en, usar modificadores en ingles
            if usar_en and cat_id in MODS_EN:
                mods_usar = MODS_EN[cat_id]["modificadores"]
                pos_usar = MODS_EN[cat_id]["posicion"]
            else:
                mods_usar = cat_config["modificadores"]
                pos_usar = cat_config["posicion"]

            resultados_cat = {}
            for mod in mods_usar:
                if estado.get("cancelar"):
                    estado["status"] = "cancelled"
                    return

                if pos_usar == "prefijo":
                    frase = f"{mod} {kw_actual}"
                else:
                    frase = f"{kw_actual} {mod}"

                sugerencias = suggest_fn(frase)
                if sugerencias:
                    resultados_cat[mod] = sugerencias

                procesados += 1
                estado["progreso"] = min(round((procesados / total_pasos) * 100), 99)
                estado["paso_actual"] = f"{plat_nombre} > {cat_config['nombre']}: {mod}"
                time.sleep(1.0)

            if resultados_cat:
                estado["resultados"][plat_id][cat_id] = resultados_cat

    # Google Trends (fase final)
    if incluir_trends and not estado.get("cancelar"):
        estado["paso_actual"] = "Google Trends: analizando tendencias..."

        # Recopilar sugerencias unicas
        todas = set()
        for plat_data in estado["resultados"].values():
            for cat_data in plat_data.values():
                for sugs in cat_data.values():
                    todas.update(sugs)

        trends = obtener_trends(keyword, list(todas))
        estado["trends"] = trends
        estado["progreso"] = 100
        estado["paso_actual"] = "Completado"

    estado["status"] = "done"
    estado["progreso"] = 100
    estado["fin"] = datetime.now().isoformat()

    # Auto-guardar archivos en Reportes/
    guardar_reportes(estado)


# ============================================================
#  AUTO-GUARDADO DE REPORTES
# ============================================================

REPORTES_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Reportes")


def guardar_reportes(estado):
    """Guarda CSV + JSON de analisis automaticamente al finalizar."""
    os.makedirs(REPORTES_DIR, exist_ok=True)

    keyword = estado["keyword"]
    keyword_limpio = keyword.replace(" ", "_").lower()[:30]
    fecha = datetime.now().strftime("%Y%m%d")
    base_name = f"seo_{keyword_limpio}_{fecha}"

    # --- 1. CSV (para Excel/Sheets) ---
    csv_path = os.path.join(REPORTES_DIR, f"{base_name}.csv")
    trends_scores = {}
    if estado.get("trends") and estado["trends"].get("disponible"):
        for sug, info in estado["trends"].get("sugerencias_scores", {}).items():
            trends_scores[sug] = info.get("score_relativo", "")

    with open(csv_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow([
            "Plataforma", "Categoria", "Modificador", "Sugerencia",
            "Tendencia_Score", "Keyword"
        ])
        for plat_id, categorias in estado["resultados"].items():
            plat_nombre = PLATAFORMAS.get(plat_id, {}).get("nombre", plat_id)
            for cat_id, resultados in categorias.items():
                cat_nombre = CATEGORIAS.get(cat_id, {}).get("nombre", cat_id)
                for mod, sugerencias in resultados.items():
                    for s in sugerencias:
                        score = trends_scores.get(s, "")
                        writer.writerow([plat_nombre, cat_nombre, mod, s, score, keyword])

    # --- 2. JSON enriquecido (para analisis con Claude) ---
    json_path = os.path.join(REPORTES_DIR, f"{base_name}_analisis.json")

    # Recopilar todas las sugerencias unicas con metadata
    todas_sugerencias = {}
    for plat_id, categorias in estado["resultados"].items():
        plat_nombre = PLATAFORMAS.get(plat_id, {}).get("nombre", plat_id)
        for cat_id, resultados in categorias.items():
            cat_nombre = CATEGORIAS.get(cat_id, {}).get("nombre", cat_id)
            for mod, sugerencias in resultados.items():
                for s in sugerencias:
                    if s not in todas_sugerencias:
                        todas_sugerencias[s] = {
                            "plataformas": [],
                            "categorias": [],
                            "modificadores": [],
                            "trend_score": trends_scores.get(s, None),
                        }
                    if plat_nombre not in todas_sugerencias[s]["plataformas"]:
                        todas_sugerencias[s]["plataformas"].append(plat_nombre)
                    if cat_nombre not in todas_sugerencias[s]["categorias"]:
                        todas_sugerencias[s]["categorias"].append(cat_nombre)
                    if mod not in todas_sugerencias[s]["modificadores"]:
                        todas_sugerencias[s]["modificadores"].append(mod)

    # Conteos
    por_plataforma = {}
    for plat_id, categorias in estado["resultados"].items():
        plat_nombre = PLATAFORMAS.get(plat_id, {}).get("nombre", plat_id)
        n = sum(len(sugs) for cats in categorias.values() for sugs in cats.values())
        por_plataforma[plat_nombre] = n

    por_categoria = {}
    for plat_id, categorias in estado["resultados"].items():
        for cat_id, resultados in categorias.items():
            cat_nombre = CATEGORIAS.get(cat_id, {}).get("nombre", cat_id)
            n = sum(len(sugs) for sugs in resultados.values())
            por_categoria[cat_nombre] = por_categoria.get(cat_nombre, 0) + n

    # Cross-platform (keywords de oro)
    cross_platform = [
        {"keyword": s, "plataformas": info["plataformas"], "num_plataformas": len(info["plataformas"]),
         "trend_score": info["trend_score"]}
        for s, info in todas_sugerencias.items()
        if len(info["plataformas"]) >= 2
    ]
    cross_platform.sort(key=lambda x: (-x["num_plataformas"], -(x["trend_score"] or 0)))

    # Trends summary
    trends_summary = None
    if estado.get("trends") and estado["trends"].get("disponible"):
        t = estado["trends"]
        trends_summary = {
            "keyword_principal": t.get("keyword_principal", {}),
            "tendencia_12m": t.get("tendencia_12m", []),
            "paises_top": t.get("paises", []),
            "related_queries": t.get("related_top", []),
            "rising_queries": t.get("rising_queries", []),
            "keywords_con_score": len(t.get("sugerencias_scores", {})),
            "scores": {
                s: info for s, info in
                sorted(t.get("sugerencias_scores", {}).items(),
                       key=lambda x: -x[1]["score_relativo"])
            },
        }

    analisis = {
        "meta": {
            "keyword": keyword,
            "keyword_en": estado.get("keyword_en"),
            "fecha": estado["fin"],
            "plataformas_usadas": list(estado.get("plataformas", [])),
            "duracion": None,
        },
        "resumen": {
            "total_filas": sum(por_plataforma.values()),
            "sugerencias_unicas": len(todas_sugerencias),
            "por_plataforma": por_plataforma,
            "por_categoria": por_categoria,
            "keywords_cross_platform": len(cross_platform),
        },
        "cross_platform_top": cross_platform[:30],
        "trends": trends_summary,
        "sugerencias": todas_sugerencias,
    }

    # Calcular duracion
    if estado.get("inicio") and estado.get("fin"):
        try:
            inicio = datetime.fromisoformat(estado["inicio"])
            fin = datetime.fromisoformat(estado["fin"])
            analisis["meta"]["duracion"] = str(fin - inicio)
        except Exception:
            pass

    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump(analisis, f, ensure_ascii=False, indent=2)

    estado["archivos_guardados"] = {
        "csv": csv_path,
        "json": json_path,
    }


# ============================================================
#  RUTAS DE LA APP
# ============================================================

@app.route("/")
def index():
    return render_template(
        "index.html",
        categorias=CATEGORIAS,
        plataformas=PLATAFORMAS,
    )


@app.route("/api/buscar", methods=["POST"])
def api_buscar():
    """Inicia una busqueda en background."""
    data = request.get_json()
    keyword = data.get("keyword", "").strip()
    keyword_en = data.get("keyword_en", "").strip()
    plataformas = data.get("plataformas", ["google"])
    incluir_trends = data.get("trends", True)

    if not keyword:
        return jsonify({"error": "Keyword vacia"}), 400

    plataformas = [p for p in plataformas if p in PLATAFORMAS]
    if not plataformas:
        plataformas = ["google"]

    busqueda_id = f"{int(time.time())}_{keyword[:20]}"
    busquedas_activas[busqueda_id] = {
        "keyword": keyword,
        "keyword_en": keyword_en or None,
        "plataformas": plataformas,
        "status": "pending",
        "progreso": 0,
        "paso_actual": "Iniciando...",
        "resultados": {},
        "trends": None,
        "inicio": datetime.now().isoformat(),
        "fin": None,
    }

    hilo = threading.Thread(
        target=ejecutar_busqueda,
        args=(busqueda_id, keyword, plataformas, incluir_trends, keyword_en or None),
    )
    hilo.daemon = True
    hilo.start()

    return jsonify({"busqueda_id": busqueda_id})


@app.route("/api/estado/<busqueda_id>")
def api_estado(busqueda_id):
    """Consulta el estado de una busqueda."""
    estado = busquedas_activas.get(busqueda_id)
    if not estado:
        return jsonify({"error": "Busqueda no encontrada"}), 404
    return jsonify(estado)


@app.route("/api/exportar/<busqueda_id>")
def api_exportar(busqueda_id):
    """Exporta resultados a CSV con datos de trends."""
    estado = busquedas_activas.get(busqueda_id)
    if not estado:
        return jsonify({"error": "Busqueda no encontrada"}), 404

    # Preparar scores de trends para lookup rapido
    trends_scores = {}
    if estado.get("trends") and estado["trends"].get("disponible"):
        for sug, info in estado["trends"].get("sugerencias_scores", {}).items():
            trends_scores[sug] = info.get("score_relativo", "")

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow([
        "Plataforma", "Categoria", "Modificador", "Sugerencia",
        "Tendencia_Score", "Keyword"
    ])

    for plat_id, categorias in estado["resultados"].items():
        plat_nombre = PLATAFORMAS.get(plat_id, {}).get("nombre", plat_id)
        for cat_id, resultados in categorias.items():
            cat_nombre = CATEGORIAS.get(cat_id, {}).get("nombre", cat_id)
            for mod, sugerencias in resultados.items():
                for s in sugerencias:
                    score = trends_scores.get(s, "")
                    writer.writerow([plat_nombre, cat_nombre, mod, s, score, estado["keyword"]])

    output.seek(0)
    keyword_limpio = estado["keyword"].replace(" ", "_").lower()[:30]
    fecha = datetime.now().strftime("%Y%m%d")

    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={
            "Content-Disposition": f"attachment; filename=seo_{keyword_limpio}_{fecha}.csv"
        }
    )


@app.route("/api/cancelar/<busqueda_id>", methods=["POST"])
def api_cancelar(busqueda_id):
    """Cancela una busqueda en progreso."""
    estado = busquedas_activas.get(busqueda_id)
    if estado and estado["status"] == "running":
        estado["cancelar"] = True
        return jsonify({"ok": True})
    return jsonify({"error": "No se puede cancelar"}), 400


if __name__ == "__main__":
    print("\n" + "="*50)
    print("  ANSWER THE PUBLIC - LOCAL v3.0")
    print("  Multi-Plataforma + Google Trends")
    print("  Google, YouTube, Bing, Amazon, Shopping")
    print("  Abre tu navegador en: http://localhost:5050")
    print("="*50 + "\n")
    app.run(debug=True, port=5050)
