from __future__ import annotations

from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, mean_squared_error
from sklearn.model_selection import GridSearchCV, TimeSeriesSplit
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from xgboost import XGBRegressor


def candidate_models():
    return {
        "ridge": (
            Pipeline([("scale", StandardScaler()), ("model", Ridge())]),
            {"model__alpha": [0.1, 1.0, 10.0]},
        ),
        "random_forest": (
            RandomForestRegressor(random_state=42, n_jobs=-1),
            {"n_estimators": [150, 300], "max_depth": [5, 10], "min_samples_leaf": [2, 5]},
        ),
        "gradient_boosting": (
            GradientBoostingRegressor(random_state=42),
            {"n_estimators": [100, 200], "learning_rate": [0.03, 0.1], "max_depth": [2, 3]},
        ),
        "xgboost": (
            XGBRegressor(random_state=42, n_jobs=-1, objective="reg:squarederror"),
            {"n_estimators": [150, 300], "learning_rate": [0.03, 0.1], "max_depth": [2, 3]},
        ),
    }


def tune_models(X_train, y_train):
    cv = TimeSeriesSplit(n_splits=5)
    tuned = {}
    for name, (model, grid) in candidate_models().items():
        search = GridSearchCV(model, grid, cv=cv, scoring="neg_root_mean_squared_error", n_jobs=-1)
        search.fit(X_train, y_train)
        tuned[name] = search
    return tuned


def metrics(model, X, y):
    pred = model.predict(X)
    return {
        "rmse": float(mean_squared_error(y, pred) ** 0.5),
        "mae": float(mean_absolute_error(y, pred)),
    }


def baseline_metrics(X, y):
    pred = X["pen_vol_21"].to_numpy()
    return {
        "rmse": float(mean_squared_error(y, pred) ** 0.5),
        "mae": float(mean_absolute_error(y, pred)),
    }
