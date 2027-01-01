# Pronóstico de volatilidad USD/PEN

Proyecto end-to-end de Machine Learning para pronosticar la volatilidad realizada anualizada del tipo de cambio **USD/PEN** durante los próximos 5 días hábiles.

## Problema

La volatilidad USD/PEN afecta:

- Tesorería empresarial.
- Importadores y exportadores.
- Coberturas cambiarias.
- Riesgo de mercado.
- Gestión de liquidez.
- Precio de contratos y presupuestos en dólares.

Este proyecto estima una volatilidad futura esperada. No predice el tipo de cambio USD/PEN, no garantiza un rango futuro y no reemplaza VaR, límites de riesgo ni políticas de cobertura.

## Objetivo

Pronosticar la volatilidad realizada anualizada a 5 días hábiles:

```text
volatilidad anualizada = desviación estándar de retornos logarítmicos futuros × sqrt(252)
```

El target usa exactamente los retornos `t+1` a `t+5`.

## Datos

Datos diarios descargados desde Yahoo Finance:

- `PEN=X`: USD/PEN.
- `^VIX`: índice de volatilidad CBOE.
- `DX-Y.NYB`: índice del dólar estadounidense.
- `CL=F`: futuros de petróleo WTI.
- `^TNX`: rendimiento del Treasury estadounidense a 10 años.

La descarga requiere internet. Los datos pueden tener revisiones, calendarios diferentes y observaciones faltantes.

## Limpieza

Se reemplazan saltos diarios USD/PEN mayores al 10% con el último valor válido. Esto evita que errores de fuente se conviertan en volatilidad extrema artificial.

## Features

- Retorno logarítmico lag 1.
- Retorno logarítmico lag 5.
- Volatilidad rolling 5 días.
- Volatilidad rolling 21 días.
- Volatilidad rolling 63 días.
- Retorno absoluto lag 1.
- Rango 21 días.
- Momentum 21 días.
- Cambio lag 1 de VIX.
- Nivel lag 1 de VIX.
- Cambio lag 1 de DXY.
- Nivel lag 1 de DXY.
- Cambio lag 1 de petróleo.
- Nivel lag 1 de petróleo.
- Cambio lag 1 del Treasury 10 años.
- Nivel lag 1 del Treasury 10 años.

Todas las variables externas usan valores lagged para evitar usar información futura.

## Modelado

Modelos comparados:

- Ridge.
- Random Forest.
- Gradient Boosting.
- XGBoost.

Validación:

- Separación cronológica.
- `TimeSeriesSplit`.
- Selección por RMSE de validación.
- Reentrenamiento con train + validation.
- Evaluación final en test.

Baseline:

- Volatilidad rolling 21 días.

## Resultados

Modelo ganador:

```text
Gradient Boosting
learning_rate = 0.03
max_depth = 2
n_estimators = 100
```

Validación:

- Gradient Boosting RMSE: 0.09831
- Gradient Boosting MAE: 0.08336

Test:

- Gradient Boosting RMSE: 0.10559
- Gradient Boosting MAE: 0.08347

Baseline 21 días en test:

- RMSE: 0.08559
- MAE: 0.06636

El baseline 21 días fue mejor en el test reciente. El modelo Gradient Boosting ganó la validación temporal, pero esto no demuestra superioridad permanente.

Backtesting walk-forward:

- 36 ventanas.
- Mean RMSE: 0.09765.
- Mean MAE: 0.08275.

## Intervalo conformal 90%

El endpoint `/api/predict` devuelve:

- Volatilidad anualizada prevista.
- Intervalo 90% inferior.
- Intervalo 90% superior.

El intervalo se calcula con el cuantil 90% de residuos absolutos de validación. Es una estimación de incertidumbre, no una garantía.

## Monitoreo de drift

El endpoint `/api/drift` compara:

- Media de los últimos 60 días.
- Media de entrenamiento.
- Desviación estándar de entrenamiento.

Se considera drift cuando el z-score absoluto es mayor o igual a 2.0.

## API

Endpoints:

- `GET /api/health`: estado del modelo.
- `GET /api/features`: descripción del target y variables.
- `POST /api/predict`: pronóstico.
- `GET /api/drift`: monitoreo de drift.
- `GET /api/docs`: documentación Swagger.

Request de ejemplo:

```json
{
  "horizonte_dias": 5
}
```

## Página web

`index.html` contiene una página visual en español con:

- Predicción actual.
- Intervalo 90%.
- Estado de API.
- Estado de drift.
- Interpretación económica.

La página usa `/api/predict`, `/api/health` y `/api/drift`.

## Ejecutar localmente

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe train.py
.\.venv\Scripts\python.exe eda.py
.\.venv\Scripts\python.exe backtest.py
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m uvicorn predict:app --host 127.0.0.1 --port 8000
```

Swagger local:

```text
http://127.0.0.1:8000/api/docs
```

## Docker

```powershell
docker build -t usdpen-volatility .
docker run --rm -p 8000:8000 usdpen-volatility
```

## Vercel

Producción verificada:

```text
https://usdpen-volatility-forecast.vercel.app
```

Endpoints verificados con HTTP 200:

- `/api/health`
- `/api/features`
- `/api/history`
- `/api/predict`
- `/api/drift`
- `/api/docs`

La predicción de prueba respondió 14.52% anualizado con intervalo 90% de 0.20%–28.84%.

Archivos:

- `api/index.py`: entrada Python/ASGI.
- `vercel.json`: rutas de API y página.
- `index.html`: frontend español.
- `models/usd_pen_volatility.joblib`: modelo.

En Vercel:

1. Importar el repositorio GitHub.
2. Framework preset: FastAPI.
3. Root directory: raíz del proyecto.
4. Build command: vacío.
5. Output directory: vacío.
6. Deploy.

La página estará en `/`.
La API estará en `/api/health`, `/api/features`, `/api/history`, `/api/predict`, `/api/drift` y `/api/docs`.

## Render

`render.yaml` permite desplegar el Dockerfile como Web Service. Render es una alternativa para el backend FastAPI.

## Notebook

`notebook.ipynb` contiene:

- Descarga de datos.
- Feature engineering.
- Target futuro.
- Separación cronológica.
- Comparación de modelos.
- EDA visual.
- Correlaciones.
- Validación temporal.

## Limitaciones

- Yahoo Finance puede revisar datos.
- Los mercados tienen calendarios diferentes.
- El modelo no tiene incertidumbre calibrada completa.
- El intervalo conformal no es VaR.
- El modelo usa un target de volatilidad realizada futura, no volatilidad implícita.
- El test reciente puede favorecer el baseline 21 días.
- El API depende de internet.
- El frontend no verifica la calidad económica del dato actual.
- Un sistema productivo necesitaría monitoreo, retraining, registro de modelo y alertas.
