"""Typed configuration loading without ROS or MCP dependencies."""

from dataclasses import dataclass
from math import isfinite
import os
from pathlib import Path
import tomllib

CONFIG_ENV_VAR = "ROS2_PERCEPTION_MCP_CONFIG"
PACKAGED_DEFAULT_CONFIG = Path(__file__).with_name("default.toml")


@dataclass(frozen=True)
class RuntimeSettings:
    """Runtime selection and bounded operation timeout."""

    backend: str
    transport: str
    operation_timeout_seconds: float


@dataclass(frozen=True)
class BoundsSettings:
    """Conservative defaults for future bounded perception reads."""

    max_sample_points: int
    max_snapshot_bytes: int
    freshness_threshold_seconds: float


@dataclass(frozen=True)
class Settings:
    """Application configuration."""

    runtime: RuntimeSettings
    bounds: BoundsSettings


def resolve_config_path(config_path: Path | None = None) -> Path:
    """Resolve an explicit, environment, or packaged configuration path."""
    candidate = config_path
    if candidate is None and (environment_path := os.environ.get(CONFIG_ENV_VAR)):
        candidate = Path(environment_path)
    resolved = (candidate or PACKAGED_DEFAULT_CONFIG).expanduser().resolve()
    if not resolved.is_file():
        raise FileNotFoundError(f"Configuration file was not found: {resolved}")
    return resolved


def load_settings(config_path: Path | None = None) -> Settings:
    """Load and validate the small Phase 1 TOML configuration."""
    with resolve_config_path(config_path).open("rb") as config_file:
        data = tomllib.load(config_file)
    runtime_data = data["runtime"]
    bounds_data = data["bounds"]
    timeout = float(runtime_data["operation_timeout_seconds"])
    freshness = float(bounds_data["freshness_threshold_seconds"])
    sample_points = int(bounds_data["max_sample_points"])
    snapshot_bytes = int(bounds_data["max_snapshot_bytes"])
    if runtime_data["backend"] != "ros2_jazzy":
        raise ValueError("Only the ros2_jazzy backend is supported.")
    if runtime_data["transport"] != "stdio":
        raise ValueError("Only stdio transport is supported.")
    if not isfinite(timeout) or timeout <= 0:
        raise ValueError("operation_timeout_seconds must be finite and positive.")
    if not isfinite(freshness) or freshness <= 0:
        raise ValueError("freshness_threshold_seconds must be finite and positive.")
    if sample_points <= 0 or snapshot_bytes <= 0:
        raise ValueError("sample and snapshot bounds must be positive.")
    return Settings(
        runtime=RuntimeSettings(
            backend=str(runtime_data["backend"]),
            transport=str(runtime_data["transport"]),
            operation_timeout_seconds=timeout,
        ),
        bounds=BoundsSettings(
            max_sample_points=sample_points,
            max_snapshot_bytes=snapshot_bytes,
            freshness_threshold_seconds=freshness,
        ),
    )
