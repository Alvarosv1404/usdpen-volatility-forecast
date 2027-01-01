# Pronóstico de volatilidad USD/PEN a 5 días

Proyecto de Machine Learning para estimar la volatilidad realizada anualizada del tipo de cambio **USD/PEN** durante los próximos 5 días hábiles.

La aplicación entrega:

- Una estimación puntual de volatilidad anualizada.
- Un intervalo conformal 90%.
- Estado de drift.
- Gráfica histórica del tipo de cambio USD/PEN.
- Gráfica de volatilidad realizada histórica y proyección T+5.
- API FastAPI con Swagger.

## Demostración

Página web:

```text
https://usdpen-volatility-forecast.vercel.app
```

Swagger API:

```text
https://usdpen-volatility-forecast.vercel.app/api/docs
```

Health check:

```text
https://usdpen-volatility-forecast.vercel.app/api/health
```

La URL de producción fue probada con HTTP 200.

## Índice

- [Comprensión del negocio](#comprensión-del-negocio)
- [Comprensión de los datos](#comprensión-de-los-datos)
- [Resultados](#resultados)
- [Capturas](#capturas)
- [Tecnologías](#tecnologías)
- [Configuración](#configuración)
- [Enfoque](#enfoque)
- [Estado](#estado)
- [Limitaciones](#limitaciones)
- [Créditos](#créditos)

## Comprensión del negocio

El tipo de cambio USD/PEN afecta a empresas que compran, venden, importan o exportan con dólares estadounidenses. Una volatilidad mayor significa mayor incertidumbre sobre movimientos futuros del tipo de cambio.

Este proyecto estima la volatilidad realizada anualizada esperada durante los próximos 5 días hábiles.

La salida no predice el nivel futuro de USD/PEN. Tampoco produce:

- Un VaR.
- Una garantía de rango.
- Una recomendación automática de cobertura.
- Una predicción diaria del tipo de cambio.

El resultado sirve como indicador de riesgo cambiario para análisis, monitoreo y gestión de exposición.

### Usuarios potenciales

- Tesorerías empresariales.
- Importadores y exportadores.
- Empresas con deuda en dólares.
- Analistas de riesgo cambiario.
- Analistas económicos y financieros.

## Comprensión de los datos

Los datos diarios se descargan desde Yahoo Finance:

- `PEN=X`: tipo de cambio USD/PEN.
- `^VIX`: índice de volatilidad CBOE.
- `DX-Y.NYB`: índice del dólar estadounidense.
- `CL=F`: futuros de petróleo WTI.
- `^TNX`: rendimiento del Treasury estadounidense a 10 años.

El target se construye con retornos logarítmicos futuros de USD/PEN:

```text
volatilidad anualizada = desviación estándar de retornos logarítmicos futuros × sqrt(252)
```

Se usa exactamente el período `t+1` hasta `t+5`.

Las variables externas usan valores rezagados para evitar incorporar información futura.

### Features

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

### Limpieza

Se reemplazan saltos diarios USD/PEN mayores al 10% por el último valor válido. Esto evita que errores de fuente produzcan volatilidad artificial extrema.

## Resultados

### Modelo ganador

- Gradient Boosting
- `learning_rate = 0.03`
- `max_depth = 2`
- `n_estimators = 100`

### Validación temporal

- Gradient Boosting RMSE: 0.09831
- Gradient Boosting MAE: 0.08336

### Test

- Gradient Boosting RMSE: 0.10559
- Gradient Boosting MAE: 0.08347

### Baseline 21 días

- Test RMSE: 0.08559
- Test MAE: 0.06636

El baseline 21 días fue mejor en el test reciente. Gradient Boosting ganó la validación temporal, pero esto no demuestra superioridad permanente.

### Backtesting walk-forward

- 36 ventanas.
- Mean RMSE: 0.09765.
- Mean MAE: 0.08275.

### Intervalo conformal 90%

La API devuelve:

- Volatilidad anualizada prevista.
- Intervalo 90% inferior.
- Intervalo 90% superior.

La prueba de producción respondió:

```text
Volatilidad prevista: 14.52%
Intervalo 90%: 0.20%–28.84%
```

El intervalo se calcula con el cuantil 90% de residuos absolutos de validación. Es una estimación de incertidumbre, no una garantía.

## Capturas

Las capturas se pueden guardar en:

```text
docs/screenshots/
```

Ejemplos recomendados:

```text
frontend.png
prediccion.png
grafica_usdpen.png
grafica_volatilidad.png
swagger.png
health.png
drift.png
```

Cuando estén disponibles, se pueden insertar así:

```markdown
### Página principal

![Página principal](docs/screenshots/frontend.png)

### Predicción e intervalo 90%

![Predicción](docs/screenshots/prediccion.png)

### Tipo de cambio observado

![USD/PEN observado](docs/screenshots/grafica_usdpen.png)

### Volatilidad realizada y proyección T+5

![Proyección de volatilidad](docs/screenshots/grafica_volatilidad.png)

### Swagger

![Swagger API](docs/screenshots/swagger.png)
```

Actualmente las capturas no están incluidas en el repositorio. La URL de producción permite revisar la interfaz directamente.

## Tecnologías

- Python 3.12
- pandas
- NumPy
- scikit-learn
- Gradient Boosting
- joblib
- FastAPI
- Pydantic
- Vercel
- JavaScript
- HTML/CSS
- Canvas API
- Yahoo Finance
- Git/GitHub
- Docker
- pytest

El modelo se entrenó con Python 3.12 y scikit-learn 1.10 para mantener compatibilidad con Vercel.

## Configuración

### Requisitos

- Python 3.12
- Git
- Internet
- Opcional: Docker

### Crear entorno

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### Entrenar

```powershell
.\.venv\Scripts\python.exe train.py
```

### Ejecutar API local

```powershell
.\.venv\Scripts\python.exe -m uvicorn predict:app --host 127.0.0.1 --port 8000
```

Abrir:

```text
http://127.0.0.1:8000/
http://127.0.0.1:8000/api/docs
```

### Ejecutar tests

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

### Docker

```powershell
docker build -t usdpen-volatility .
docker run --rm -p 8000:8000 usdpen-volatility
```

### Vercel

Archivos principales:

- `api/index.py`: entrada Python/ASGI.
- `vercel.json`: rutas de API y página.
- `index.html`: frontend español.
- `models/usd_pen_volatility.joblib`: modelo.
- `requirements.txt`: dependencias Python.
- `runtime.txt`: Python 3.12.

Configuración:

1. Importar el repositorio GitHub.
2. Framework preset: FastAPI.
3. Root Directory: raíz del proyecto.
4. Build command: vacío.
5. Output directory: vacío.
6. Deploy.

La página estará en `/`.

API:

- `/api/health`
- `/api/features`
- `/api/history`
- `/api/predict`
- `/api/drift`
- `/api/docs`

Request de ejemplo:

```json
{
  "horizonte_dias": 5
}
```

## Enfoque

1. Descarga de datos USD/PEN y variables externas.
2. Conversión a retornos logarítmicos.
3. Construcción del target futuro 5D.
4. Creación de features lagged y rolling.
5. Limpieza de saltos extremos USD/PEN.
6. Separación cronológica train/validation/test.
7. Comparación de Ridge, Random Forest, Gradient Boosting y XGBoost.
8. Selección por RMSE de validación.
9. Reentrenamiento con train + validation.
10. Evaluación final en test.
11. Backtesting walk-forward.
12. Intervalo conformal 90%.
13. Monitoreo de drift.
14. API FastAPI.
15. Frontend en Vercel.

## Estado

Publicado en producción en Vercel.

Estado actual:

- API funcionando.
- Página web funcionando.
- Swagger funcionando.
- Modelo compatible con Python 3.12.
- `/api/health` verificada.
- `/api/features` verificada.
- `/api/history` verificada.
- `/api/predict` verificada.
- `/api/drift` verificada.
- `/api/docs` verificada.
- Tests básicos aprobados.

Mejoras futuras:

- Caché de Yahoo Finance.
- Reentrenamiento programado.
- Intervalos calibrados.
- Monitoring de drift persistente.
- Modelo separado para nivel futuro USD/PEN.

## Limitaciones

- Yahoo Finance puede revisar datos.
- Los mercados tienen calendarios diferentes.
- El modelo no predice el nivel futuro USD/PEN.
- El intervalo conformal no es VaR.
- El modelo no tiene incertidumbre calibrada completa.
- El test reciente favoreció el baseline 21 días.
- El API depende de internet.
- El frontend no verifica automáticamente la calidad económica del dato actual.
- El modelo usa una volatilidad realizada futura, no volatilidad implícita.

## Créditos

Autor:

- Alvaro

Datos:

- Yahoo Finance

Tecnologías:

- FastAPI
- scikit-learn
- pandas
- NumPy
- Vercel
- GitHub
- Docker

Proyecto desarrollado como proyecto de portfolio económico y analista de riesgo cambiario.
