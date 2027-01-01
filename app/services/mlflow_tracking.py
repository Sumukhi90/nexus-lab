from pathlib import Path


def log_experiment_run(
    name: str,
    configuration: dict,
    dataset_version: str,
    seed: int | None,
    runs: list[dict],
) -> dict:
    try:
        import mlflow
        from app.core.config import get_settings

        settings = get_settings()
        tracking_uri = settings.mlflow_tracking_uri
        if tracking_uri.startswith("."):
            Path(tracking_uri).mkdir(parents=True, exist_ok=True)
        mlflow.set_tracking_uri(tracking_uri)
        mlflow.set_experiment(settings.mlflow_experiment)

        with mlflow.start_run(run_name=name) as active_run:
            mlflow.log_params({
                "dataset_version": dataset_version,
                "seed": seed if seed is not None else -1,
                "run_count": len(runs),
            })
            mlflow.set_tags({
                "nexus.resource": "experiment",
                "nexus.synthetic": str(any(
                    run.get("synthetic", False) for run in runs
                )).lower(),
            })
            for key, value in configuration.items():
                if isinstance(value, (str, int, float, bool)):
                    mlflow.log_param(f"config.{key}", value)
            for run in runs:
                if run.get("latency_ms") is not None:
                    mlflow.log_metric(
                        f"latency_ms.{run.get('provider', 'provider')}",
                        float(run["latency_ms"]),
                    )
                if run.get("estimated_cost_usd") is not None:
                    mlflow.log_metric(
                        f"cost_usd.{run.get('provider', 'provider')}",
                        float(run["estimated_cost_usd"]),
                    )
            return {
                "enabled": True,
                "tracking_uri": tracking_uri,
                "experiment": settings.mlflow_experiment,
                "run_id": active_run.info.run_id,
            }
    except Exception as exc:
        return {
            "enabled": False,
            "error": exc.__class__.__name__,
        }
