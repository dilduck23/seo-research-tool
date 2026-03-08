import urllib.request
import urllib.parse
import json
import time
import csv
import os
from datetime import datetime

# ============================================================
#  ANSWER THE PUBLIC - VERSION PYTHON
#  Sistema de investigacion de contenido en tendencia
# ============================================================

def obtener_sugerencias(palabra_clave, intentos=3):
    """Consulta Google Suggest y extrae las sugerencias con reintentos."""
    palabra_codificada = urllib.parse.quote(palabra_clave)
    url = f"http://suggestqueries.google.com/complete/search?client=chrome&q={palabra_codificada}&hl=es"
    peticion = urllib.request.Request(url, headers={
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    })

    for intento in range(intentos):
        try:
            with urllib.request.urlopen(peticion, timeout=10) as respuesta:
                datos = json.loads(respuesta.read().decode('utf-8'))
                return datos[1]
        except Exception as e:
            if intento < intentos - 1:
                time.sleep(2 * (intento + 1))
            else:
                print(f"  [!] Error tras {intentos} intentos para '{palabra_clave}': {e}")
                return []


def buscar_categoria(keyword, modificadores, posicion="prefijo", pausa=1.5):
    """
    Busca sugerencias combinando keyword con una lista de modificadores.
    posicion: 'prefijo' = modificador + keyword, 'sufijo' = keyword + modificador
    Retorna dict {modificador: [sugerencias]}
    """
    resultados = {}
    for mod in modificadores:
        if posicion == "prefijo":
            frase = f"{mod} {keyword}"
        else:
            frase = f"{keyword} {mod}"

        sugerencias = obtener_sugerencias(frase)
        if sugerencias:
            resultados[mod] = sugerencias
        time.sleep(pausa)

    return resultados


def expansion_alfabetica(keyword, pausa=1.5):
    """Busca keyword + cada letra del alfabeto (a-z)."""
    letras = "abcdefghijklmnopqrstuvwxyz"
    resultados = {}
    for letra in letras:
        frase = f"{keyword} {letra}"
        sugerencias = obtener_sugerencias(frase)
        if sugerencias:
            resultados[letra] = sugerencias
        time.sleep(pausa)
    return resultados


def imprimir_categoria(nombre, resultados):
    """Imprime resultados de una categoria de forma organizada."""
    if not resultados:
        return 0

    total = 0
    print(f"\n{'='*60}")
    print(f"  {nombre}")
    print(f"{'='*60}")

    for modificador, sugerencias in resultados.items():
        print(f"\n  [{modificador.upper()}]")
        for s in sugerencias:
            print(f"    -> {s}")
            total += 1

    return total


def exportar_csv(todas_las_categorias, keyword, carpeta_salida):
    """Exporta todos los resultados a un archivo CSV."""
    os.makedirs(carpeta_salida, exist_ok=True)

    # Nombre del archivo con fecha y keyword limpio
    keyword_limpio = keyword.replace(" ", "_").lower()[:30]
    fecha = datetime.now().strftime("%Y%m%d_%H%M")
    archivo = os.path.join(carpeta_salida, f"seo_{keyword_limpio}_{fecha}.csv")

    with open(archivo, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(["Categoria", "Modificador", "Sugerencia", "Keyword Original"])

        for categoria, resultados in todas_las_categorias.items():
            for modificador, sugerencias in resultados.items():
                for s in sugerencias:
                    writer.writerow([categoria, modificador, s, keyword])

    return archivo


# ============================================================
#  CONFIGURACION DE CATEGORIAS
# ============================================================

# Preguntas (estilo Answer The Public)
PREGUNTAS = [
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

# Preposiciones (keyword + preposicion)
PREPOSICIONES = [
    "con", "sin", "para", "contra",
    "en", "de", "como", "sobre",
    "antes de", "despues de", "junto con",
    "cerca de", "dentro de",
]

# Comparaciones
COMPARACIONES = [
    "vs", "o", "mejor que", "peor que",
    "diferencia entre", "comparado con",
    "similar a", "alternativa a",
]

# Intenciones de compra / comerciales
COMERCIALES = [
    "precio", "barato", "oferta", "descuento",
    "mejor marca", "recomendado", "top",
    "opiniones", "reseña", "vale la pena",
    "comprar", "tienda", "envio gratis",
]

# Long-tail / contexto
CONTEXTO = [
    "para principiantes", "profesional", "casero",
    "natural", "rapido", "facil",
    "paso a paso", "tutorial", "guia",
    "beneficios", "efectos", "resultados",
    "2025", "2026", "tendencia",
]


# ============================================================
#  PROGRAMA PRINCIPAL
# ============================================================

if __name__ == "__main__":
    print("\n" + "="*60)
    print("  ANSWER THE PUBLIC - PYTHON")
    print("  Investigacion de contenido en tendencia")
    print("="*60)

    # Solicitar keyword al usuario
    keyword = input("\n  Ingresa tu palabra clave: ").strip()
    if not keyword:
        print("  [!] Debes ingresar una palabra clave.")
        exit(1)

    print(f"\n  Buscando ideas de contenido para: '{keyword}'")
    print(f"  Esto tomara unos minutos, se paciente...\n")

    todas_las_categorias = {}
    total_sugerencias = 0

    # --- 1. PREGUNTAS ---
    print("[1/6] Buscando PREGUNTAS...")
    res = buscar_categoria(keyword, PREGUNTAS, posicion="prefijo")
    todas_las_categorias["Preguntas"] = res
    total = imprimir_categoria("PREGUNTAS", res)
    total_sugerencias += total
    print(f"  ({total} sugerencias encontradas)")

    # --- 2. PREPOSICIONES ---
    print("\n[2/6] Buscando PREPOSICIONES...")
    res = buscar_categoria(keyword, PREPOSICIONES, posicion="sufijo")
    todas_las_categorias["Preposiciones"] = res
    total = imprimir_categoria("PREPOSICIONES", res)
    total_sugerencias += total
    print(f"  ({total} sugerencias encontradas)")

    # --- 3. COMPARACIONES ---
    print("\n[3/6] Buscando COMPARACIONES...")
    res = buscar_categoria(keyword, COMPARACIONES, posicion="sufijo")
    todas_las_categorias["Comparaciones"] = res
    total = imprimir_categoria("COMPARACIONES", res)
    total_sugerencias += total
    print(f"  ({total} sugerencias encontradas)")

    # --- 4. COMERCIALES ---
    print("\n[4/6] Buscando INTENCIONES COMERCIALES...")
    res = buscar_categoria(keyword, COMERCIALES, posicion="sufijo")
    todas_las_categorias["Comerciales"] = res
    total = imprimir_categoria("INTENCIONES COMERCIALES", res)
    total_sugerencias += total
    print(f"  ({total} sugerencias encontradas)")

    # --- 5. CONTEXTO / LONG-TAIL ---
    print("\n[5/6] Buscando LONG-TAIL / CONTEXTO...")
    res = buscar_categoria(keyword, CONTEXTO, posicion="sufijo")
    todas_las_categorias["Contexto"] = res
    total = imprimir_categoria("LONG-TAIL / CONTEXTO", res)
    total_sugerencias += total
    print(f"  ({total} sugerencias encontradas)")

    # --- 6. EXPANSION ALFABETICA ---
    print("\n[6/6] Buscando EXPANSION ALFABETICA (A-Z)...")
    res = expansion_alfabetica(keyword)
    todas_las_categorias["Alfabetico"] = res
    total = imprimir_categoria("EXPANSION ALFABETICA (A-Z)", res)
    total_sugerencias += total
    print(f"  ({total} sugerencias encontradas)")

    # --- EXPORTAR CSV ---
    carpeta = os.path.dirname(os.path.abspath(__file__))
    archivo_csv = exportar_csv(todas_las_categorias, keyword, carpeta)

    # --- RESUMEN FINAL ---
    print("\n" + "="*60)
    print("  RESUMEN")
    print("="*60)
    print(f"  Keyword:              {keyword}")
    print(f"  Total sugerencias:    {total_sugerencias}")
    print(f"  Categorias analizadas: {len(todas_las_categorias)}")
    print(f"  Archivo CSV:          {archivo_csv}")
    print("="*60)

    # Desglose por categoria
    print("\n  Desglose por categoria:")
    for cat, resultados in todas_las_categorias.items():
        n = sum(len(v) for v in resultados.values())
        barra = "#" * min(n, 40)
        print(f"    {cat:<20} {n:>4} resultados  {barra}")

    print(f"\n  CSV listo para analisis en Excel/Google Sheets.")
    print("  Tip: Filtra por categoria para encontrar tu mejor contenido.\n")
