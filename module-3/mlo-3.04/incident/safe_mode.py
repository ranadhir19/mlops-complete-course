"""Safe-mode path for MLO 3.04: serves the seasonal baseline
forecast and declares its status in every response."""
BASELINE_FORECAST = 32.0  # the reference window mean, a design setting


def serve(request, safe_mode):
    if safe_mode:
        return {"forecast": BASELINE_FORECAST, "status": "SAFE_MODE",
                "model_version": "seasonal-baseline"}
    return {"forecast": request["model_forecast"], "status": "MODEL",
            "model_version": "1.1.0"}
