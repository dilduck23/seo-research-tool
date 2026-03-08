# Arquitectura de Datos: Clon de Answer The Public

## Visión General
Esta arquitectura relacional está diseñada para almacenar, procesar y consultar de manera eficiente los datos de autocompletado y análisis semántico extraídos de motores de búsqueda. 

El modelo se divide en 4 entidades principales interrelacionadas.

---

## 1. Entidad: `searches` (Búsquedas Principales)
Almacena la metadata del término raíz consultado por el usuario. Actúa como el nodo central del que parten todas las variaciones.

| Columna | Tipo de Dato (SQL) | Descripción | Restricciones |
| :--- | :--- | :--- | :--- |
| `id` | UUID | Identificador único de la búsqueda. | PRIMARY KEY |
| `base_keyword` | VARCHAR(255) | Palabra clave ingresada (ej. "ampollas"). | NOT NULL |
| `country_code` | VARCHAR(2) | País objetivo de la búsqueda (ej. "EC"). | NOT NULL |
| `language_code` | VARCHAR(2) | Idioma de la búsqueda (ej. "ES"). | NOT NULL |
| `total_volume` | INT | Suma del volumen de todas las variaciones. | DEFAULT 0 |
| `average_cpc` | DECIMAL(10,2) | Costo por clic promedio de la palabra raíz. | DEFAULT 0.00 |
| `created_at` | TIMESTAMP | Fecha y hora en que se ejecutó la búsqueda. | DEFAULT NOW() |

---

## 2. Entidad: `sources` (Fuentes de Datos)
Catálogo estático que define de qué plataforma se extrajo la información. 

| Columna | Tipo de Dato (SQL) | Descripción | Restricciones |
| :--- | :--- | :--- | :--- |
| `id` | INT | Identificador único de la fuente. | PRIMARY KEY, AUTOINCREMENT |
| `name` | VARCHAR(50) | Nombre de la fuente (Google, YouTube, TikTok, Shopping). | UNIQUE, NOT NULL |
| `type` | VARCHAR(50) | Categoría (Buscador, Red Social, E-commerce). | NOT NULL |

---

## 3. Entidad: `keyword_results` (Resultados de Variaciones)
Es la tabla más pesada. Almacena cada una de las frases generadas al combinar la `base_keyword` con modificadores.

| Columna | Tipo de Dato (SQL) | Descripción | Restricciones |
| :--- | :--- | :--- | :--- |
| `id` | UUID | Identificador único del resultado. | PRIMARY KEY |
| `search_id` | UUID | Relación con la búsqueda raíz. | FOREIGN KEY (`searches.id`), ON DELETE CASCADE |
| `source_id` | INT | Relación con la plataforma de origen. | FOREIGN KEY (`sources.id`) |
| `modifier_category`| VARCHAR(50) | Categoría de la regla (Pregunta, Preposición, Comparación, Alfabeto).| NOT NULL |
| `modifier_word` | VARCHAR(50) | La partícula exacta usada (ej. "cómo", "para", "vs", "a"). | NOT NULL |
| `generated_phrase` | TEXT | La frase completa extraída (ej. "cómo usar ampollas capilares").| NOT NULL |
| `search_volume` | INT | Búsquedas mensuales estimadas de esta frase exacta. | DEFAULT 0 |
| `cpc` | DECIMAL(10,2) | Costo por clic de esta frase exacta. | DEFAULT 0.00 |

---

## 4. Entidad: `ai_analysis` (Análisis Semántico)
Almacena el procesamiento de IA (similar al módulo "Composeo" de ATP) sobre cada frase generada. Usar formato JSONB aquí es ideal para datos no estructurados o listas de marcas.

| Columna | Tipo de Dato (SQL) | Descripción | Restricciones |
| :--- | :--- | :--- | :--- |
| `id` | UUID | Identificador único del análisis. | PRIMARY KEY |
| `keyword_result_id`| UUID | Relación con la frase específica analizada. | FOREIGN KEY (`keyword_results.id`), UNIQUE |
| `intent` | VARCHAR(50) | Intención de búsqueda (Informativa, Transaccional, Navegacional).| NOT NULL |
| `sentiment` | VARCHAR(50) | Emoción detectada (Positivo, Negativo, Neutral). | NOT NULL |
| `detected_brands` | JSONB | Array de marcas detectadas en la frase (ej. `["alfaparf", "maxybelt"]`). | NULLABLE |
| `ai_prompt` | TEXT | El prompt sugerido por la IA para crear contenido. | NULLABLE |
| `analyzed_at` | TIMESTAMP | Fecha en que la IA procesó esta fila. | DEFAULT NOW() |

---

## Relaciones Principales (Entity-Relationship)
* **1 a Muchos (1:N):** Una `search` tiene múltiples `keyword_results`. Si se elimina la búsqueda raíz, se eliminan todos sus resultados en cascada.
* **1 a Muchos (1:N):** Una `source` agrupa múltiples `keyword_results`.
* **1 a 1 (1:1):** Cada `keyword_result` tiene un único `ai_analysis` asociado (opcional, solo si el usuario solicita el análisis).