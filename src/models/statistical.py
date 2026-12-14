"""Univariate statistical baselines for one-year-ahead resistance percentages."""
from statistics import fmean, linear_regression

ALPHA = 0.5
MODELS = {
    "persistence": "Persistence",
    "historical_mean": "Historical mean",
    "moving_average": "3-year moving average",
    "linear_trend": "Linear trend",
    "exponential_smoothing": "Exponential smoothing",
}


def predict(history):
    """Forecast from at least four consecutive observations in chronological order."""
    smoothed = history[0]
    for percentage in history[1:]:
        smoothed = ALPHA * percentage + (1 - ALPHA) * smoothed

    # The last observed year is zero, so the forecast is evaluated at year one.
    trend = linear_regression(range(1 - len(history), 1), history)
    return {
        "persistence": history[-1],
        "historical_mean": fmean(history),
        "moving_average": fmean(history[-3:]),
        "linear_trend": min(100, max(0, trend.intercept + trend.slope)),
        "exponential_smoothing": smoothed,
    }
