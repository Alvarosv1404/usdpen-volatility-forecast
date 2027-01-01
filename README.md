# Pronóstico de volatilidad USD/PEN

Servicio web que proyecta la **volatilidad realizada anualizada futura del tipo de cambio USD/PEN a 5 días hábiles**, con intervalo conformal 90%, monitoreo de drift y API FastAPI.

La salida **no predice el nivel futuro USD/PEN**. La gráfica histórica USD/PEN es contexto para interpretar el mercado; no representa una trayectoria futura. La gráfica T+5 muestra un punto agregado de volatilidad a 5 días hábiles, no una trayectoria diaria.

**Servicio en vivo:** <https://usdpen-volatility-forecast.vercel.app>

[![Python](https://img.shields.io/badge/Python-3.12-blue)](https://www.python.org/)
[![scikit-learn](https://img.shields.io/badge/scikit--learn-1.10-orange)](https://scikit-learn.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-API-009688)](https://fastapi.tiangolo.com/)
[![Docker](https://img.shields.io/badge/Docker-listo-2496ED)](https://www.docker.com/)
[![Vercel](https://img.shields.io/badge/Vercel-en%20vivo-black)](https://usdpen-volatility-forecast.vercel.app)

---

## 1. Descripción del proyecto

El tipo de cambio USD/PEN afecta a empresas con compras, ventas, importaciones, exportaciones o deuda en dólares. Una volatilidad mayor indica más incertidumbre sobre movimientos futuros del tipo de cambio.

Este proyecto proyecta la volatilidad realizada anualizada esperada de los retornos logarítmicos USD/PEN durante los próximos **5 días hábiles**. El target se construye con los retornos de `t+1` a `t+5` y se anualiza con `sqrt(252)`.

La aplicación entrega:

- Una estimación puntual de volatilidad anualizada.
- Un intervalo conformal 90%.
- Estado de drift de variables.
- Historial USD/PEN como contexto.
- Volatilidad realizada histórica y punto agregado T+5.
- API FastAPI con Swagger.

> La predicción responde “cuánta volatilidad se espera durante el horizonte de 5 días hábiles”, no “qué nivel tendrá USD/PEN”.

---

## 2. Datos y variables

Los datos diarios se descargan desde Yahoo Finance:

- `PEN=X`: tipo de cambio USD/PEN.
- `^VIX`: índice de volatilidad CBOE.
- `DX-Y.NYB`: índice del dólar estadounidense.
- `CL=F`: futuros de petróleo WTI.
- `^TNX`: rendimiento del Treasury estadounidense a 10 años.

El target se calcula como:

```text
volatilidad anualizada = desviación estándar de retornos logarítmicos futuros × sqrt(252)
```

Se usa exactamente el período `t+1` hasta `t+5`.

Las variables externas usan valores rezagados para evitar incorporar información futura. Las variables principales son:

- Retorno logarítmico lag 1 y lag 5.
- Volatilidad rolling 5, 21 y 63 días.
- Retorno absoluto lag 1.
- Rango y momentum 21 días.
- Cambio lag 1 y nivel lag 1 de VIX, DXY, petróleo y Treasury 10 años.

La limpieza reemplaza saltos diarios USD/PEN mayores al 10% por el último valor válido. Esto evita que errores de fuente produzcan volatilidad artificial extrema.

---

## 3. Resultados reales

| Evaluación | Modelo / referencia | RMSE | MAE |
|---|---|---:|---:|
| Validación temporal | **Gradient Boosting ganador** | **0.09831** | **0.08336** |
| Test | Gradient Boosting | 0.10559 | 0.08347 |
| Test reciente | Baseline 21D | **0.08559** | **0.06636** |
| Backtesting | 36 ventanas, mean | **0.09765** | **0.08275** |

Gradient Boosting ganó la validación temporal con:

- `learning_rate = 0.03`
- `max_depth = 2`
- `n_estimators = 100`

El baseline 21D fue mejor en el test reciente: su RMSE fue 0.08559 frente a 0.10559 del Gradient Boosting, y su MAE fue 0.06636 frente a 0.08347. Esto indica que la superioridad del modelo ganador en validación no se sostuvo en ese test reciente; no se debe asumir superioridad permanente.

El intervalo conformal 90% se calcula con el cuantil 90% de residuos absolutos de validación. Es una estimación de incertidumbre, no una garantía.

### Predicción de prueba

```text
Volatilidad prevista: 14.52%
Intervalo 90%: 0.20%–28.84%
```

---

## 4. Capturas reales

Las capturas se toman directamente de [`docs/screenshots/`](docs/screenshots/).

| Página principal | Predicción |
|---|---|
| ![Página principal](docs/screenshots/frontend.png) | ![Predicción](docs/screenshots/prediction.png) |

| Swagger | Health |
|---|---|
| ![Swagger](docs/screenshots/swagger.png) | ![Health](docs/screenshots/health.png) |

| Drift | Features |
|---|---|
| ![Drift](docs/screenshots/drift.png) | ![Features](docs/screenshots/features.png) |

La página principal muestra la predicción actual, intervalo 90%, estado de API y drift, historial USD/PEN, volatilidad realizada histórica y punto T+5 agregado. El historial USD/PEN funciona como contexto; no es una trayectoria futura.

---

## 5. Servicio en vivo y API

**Página:** <https://usdpen-volatility-forecast.vercel.app>

**Swagger:** <https://usdpen-volatility-forecast.vercel.app/api/docs>

**Health:** <https://usdpen-volatility-forecast.vercel.app/api/health>

Endpoints:

| Endpoint | Uso |
|---|---|
| `/api/health` | Estado de la API y carga del modelo |
| `/api/features` | Objetivo, fuente y solicitud esperada |
| `/api/history` | Historial reciente USD/PEN |
| `/api/predict` | Predicción T+5 e intervalo 90% |
| `/api/drift` | Monitoreo de drift |
| `/api/docs` | Swagger UI |

Request de ejemplo:

```json
{"horizonte_dias": 5}
```

---

## 6. Estructura del proyecto

```text
usdpen-volatility-forecast/
├── README.md
├── index.html                 # Frontend español
├── predict.py                 # FastAPI local: rutas /health, /api/* y frontend
├── api/
│   └── index.py               # Entrada ASGI para Vercel
├── src/fxvol/
│   ├── data.py                # Descarga y limpieza de Yahoo Finance
│   ├── features.py            # Features, target 5D y separación temporal
│   ├── modeling.py            # Modelos, ajuste y métricas
│   ├── backtesting.py         # Walk-forward
│   └── drift.py               # Monitoreo de drift
├── models/
│   └── usd_pen_volatility.joblib
├── reports/
│   ├── metrics.json
│   ├── backtest.json
│   └── eda/
├── docs/screenshots/
│   ├── frontend.png
│   ├── prediction.png
│   ├── swagger.png
│   ├── health.png
│   ├── drift.png
│   └── features.png
├── tests/
│   └── test_features.py
├── notebook.ipynb             # Notebook ejecutado
├── train.py
├── backtest.py
├── requirements.txt
├── runtime.txt
├── Dockerfile
├── render.yaml
└── vercel.json
```

---

## 7. Configuración local

### Requisitos

- Python 3.12
- Git
- Internet para Yahoo Finance
- Docker opcional

### Crear entorno

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

`requirements.txt` contiene las dependencias del servicio. `runtime.txt` declara `python-3.12`.

El modelo fue entrenado con **Python 3.12** y **scikit-learn 1.10**. El archivo `requirements.txt` usa una versión mínima de scikit-learn; para reproducir exactamente el entorno de entrenamiento, instala scikit-learn 1.10:

```powershell
.\.venv\Scripts\python.exe -m pip install scikit-learn==1.10
```

`train.py` también importa XGBoost. Si el entorno no lo tiene instalado, agrega:

```powershell
.\.venv\Scripts\python.exe -m pip install xgboost
```

---

## 8. Cómo entrenar

```powershell
.\.venv\Scripts\python.exe train.py
```

El proceso:

1. Descarga datos USD/PEN y variables externas.
2. Construye retornos logarítmicos.
3. Construye target futuro 5D.
4. Crea features lagged y rolling.
5. Limpia saltos extremos.
6. Divide train/validation/test cronológicamente.
7. Ajusta Ridge, Random Forest, Gradient Boosting y XGBoost.
8. Selecciona por RMSE de validación.
9. Reentrena con train + validation.
10. Evalúa en test.
11. Guarda `models/usd_pen_volatility.joblib`.
12. Actualiza `reports/metrics.json`.

El modelo compatible incluido es:

```text
models/usd_pen_volatility.joblib
```

El notebook ejecutado [`notebook.ipynb`](notebook.ipynb) conserva resultados y gráficos. Los tests incluidos están en [`tests/test_features.py`](tests/test_features.py) y cubren target 5D, uso de cinco retornos futuros y limpieza de saltos extremos.

---

## 9. Cómo ejecutar la API local

```powershell
.\.venv\Scripts\python.exe -m uvicorn predict:app --host 127.0.0.1 --port 8000
```

Abrir:

```text
http://127.0.0.1:8000/
http://127.0.0.1:8000/api/docs
http://127.0.0.1:8000/api/health
```

La aplicación local expone rutas `/health`, `/features`, `/history`, `/predict`, `/drift` y `/api/*`.

---

## 10. Cómo probar la API

```bash
curl -X POST http://127.0.0.1:8000/api/predict \
  -H "Content-Type: application/json" \
  -d "{\"horizonte_dias\": 5}"
```

PowerShell:

```powershell
$body = @{ horizonte_dias = 5 } | ConvertTo-Json
Invoke-RestMethod -Uri "http://127.0.0.1:8000/api/predict" `
  -Method Post -Body $body -ContentType "application/json"
```

Health:

```bash
curl http://127.0.0.1:8000/api/health
```

Tests:

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

---

## 11. Docker

El `Dockerfile` usa Python 3.11 slim y ejecuta Uvicorn en el puerto 8000. El modelo incluido fue entrenado con Python 3.12/scikit-learn 1.10; la imagen Docker actual no cambia ese archivo de modelo.

Construir:

```bash
docker build -t usdpen-volatility .
```

Ejecutar:

```bash
docker run --rm -p 8000:8000 usdpen-volatility
```

Abrir:

```text
http://localhost:8000/
http://localhost:8000/api/docs
http://localhost:8000/api/health
```

Render puede usar el `render.yaml` incluido como alternativa de despliegue con runtime Docker. La ruta de health configurada es `/health`.

---

## 12. Despliegue en Vercel

El proyecto incluye `api/index.py`, `vercel.json` y `index.html`.

1. Entra a <https://vercel.com> e inicia sesión con GitHub.
2. Importa el repositorio `Alvarosv1404/usdpen-volatility-forecast`.
3. Usa la raíz del proyecto como Root Directory.
4. Deja el Build Command y el Output Directory vacíos.
5. Despliega.

`vercel.json` dirige `/api/(.*)` a `api/index.py` y el resto a `index.html`.

La URL real de producción es:

```text
https://usdpen-volatility-forecast.vercel.app
```

Swagger:

```text
https://usdpen-volatility-forecast.vercel.app/api/docs
```

Health:

```text
https://usdpen-volatility-forecast.vercel.app/api/health
```

---

## 13. Cómo se construyó el modelo

1. Descarga de USD/PEN, VIX, DXY, petróleo y Treasury 10 años.
2. Conversión a retornos logarítmicos.
3. Construcción del target futuro 5D con `t+1` a `t+5`.
4. Features lagged y rolling.
5. Limpieza de saltos extremos USD/PEN.
6. Separación cronológica train/validation/test.
7. Comparación de Ridge, Random Forest, Gradient Boosting y XGBoost.
8. Ajuste con validación temporal.
9. Selección por RMSE de validación.
10. Reentrenamiento con train + validation.
11. Evaluación final en test.
12. Backtesting walk-forward de 36 ventanas.
13. Intervalo conformal 90%.
14. Monitoreo de drift.
15. API FastAPI y frontend.

La gráfica histórica USD/PEN sirve como contexto, no como trayectoria futura. La gráfica T+5 representa un punto agregado de volatilidad durante el horizonte de 5 días hábiles, no una serie diaria.

---

## 14. Limitaciones

- Yahoo Finance puede revisar o corregir datos.
- Los mercados tienen calendarios diferentes; los días hábiles de USD/PEN no necesariamente coinciden con todos los mercados externos.
- El modelo proyecta volatilidad realizada anualizada futura a 5 días hábiles; no predice el nivel futuro USD/PEN.
- El intervalo conformal 90% no es VaR ni una garantía de rango.
- El test reciente favoreció el baseline 21D.
- El modelo no ofrece incertidumbre calibrada completa.
- La API depende de internet para descargar datos actuales.
- El frontend no verifica automáticamente la calidad económica de cada dato actual.
- El modelo usa volatilidad realizada futura, no volatilidad implícita.
- El `Dockerfile` actual usa Python 3.11, mientras el modelo fue entrenado con Python 3.12/scikit-learn 1.10.

---

## 15. Autor

**Alvaro Andres Salazar Valdez**

Machine Learning Zoomcamp 2026 — proyecto capstone 2.

---

## 16. Créditos

- Yahoo Finance — datos de mercado.
- FastAPI — API web.
- scikit-learn — modelos y evaluación.
- pandas — estructura y transformación de datos.
- NumPy — cálculos numéricos.
- Vercel — despliegue de producción.
- GitHub — control de versiones y repositorio.
- Docker — empaquetado de contenedor.
