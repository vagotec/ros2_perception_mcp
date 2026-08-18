"""Pure Python domain models for ROS 2 perception MCP.

These are vendor-neutral data models that represent semantic perception
metadata without coupling to ROS, MCP, or hardware-specific APIs.

"""

from __future__ import annotations

import math
from dataclasses import dataclass
from enum import StrEnum


EvidenceValue = str | int | float | bool
Evidence = tuple[tuple[str, EvidenceValue], ...]


class FreshnessCategory(StrEnum):
    """Finite freshness categories (based on evidence only)."""

    FRESH = "FRESH"
    STALE = "STALE"
    UNKNOWN = "UNKNOWN"


class HealthCategory(StrEnum):
    """Finite sensor health categories."""

    OK = "OK"
    DEGRADED = "DEGRADED"
    UNAVAILABLE = "UNAVAILABLE"
    UNKNOWN = "UNKNOWN"


@dataclass(frozen=True)
class CameraIntrinsics:
    """Camera calibration metadata without tf2 coupling."""

    focal_length_x: float
    focal_length_y: float
    principal_point_x: float
    principal_point_y: float
    distortion_coefficients: tuple[float, ...]
    camera_model: str

    def __post_init__(self):
        # Validate numeric values
        if not math.isfinite(self.focal_length_x) or self.focal_length_x <= 0:
            raise ValueError("focal_length_x must be finite and positive")
        if not math.isfinite(self.focal_length_y) or self.focal_length_y <= 0:
            raise ValueError("focal_length_y must be finite and positive")
        if not math.isfinite(self.principal_point_x):
            raise ValueError("principal_point_x must be finite")
        if not math.isfinite(self.principal_point_y):
            raise ValueError("principal_point_y must be finite")
        for coeff in self.distortion_coefficients:
            if not math.isfinite(coeff):
                raise ValueError("distortion_coefficients must contain only finite values")


@dataclass(frozen=True)
class CameraDescriptor:
    """Camera sensor descriptor with optional calibration metadata."""

    camera_id: str
    camera_intrinsics: CameraIntrinsics | None
    resolution_width: int | None
    resolution_height: int | None
    frame_id: str | None
    stream_id: str | None = None

    def __post_init__(self):
        # Validate required identifiers
        if not self.camera_id:
            raise ValueError("camera_id must be non-empty")
        if self.resolution_width is not None and self.resolution_width < 0:
            raise ValueError("resolution_width must be non-negative")
        if self.resolution_height is not None and self.resolution_height < 0:
            raise ValueError("resolution_height must be non-negative")


@dataclass(frozen=True)
class SensorDescriptor:
    """Semantic identity and characteristics of a perception sensor."""

    sensor_id: str
    sensor_kind: str
    streams: tuple[StreamDescriptor, ...]
    frames: tuple[str, ...]
    available: bool

    def __post_init__(self):
        # Validate required identifiers
        if not self.sensor_id:
            raise ValueError("sensor_id must be non-empty")


@dataclass(frozen=True)
class StreamDescriptor:
    """Description of a data stream from a sensor."""

    stream_id: str
    source: str
    message_category: str
    frame_id: str | None
    encoding: str | None
    stream_kind: str
    status: str

    def __post_init__(self):
        # Validate required identifiers
        if not self.stream_id:
            raise ValueError("stream_id must be non-empty")
        if not self.source:
            raise ValueError("source must be non-empty")
        if not self.message_category:
            raise ValueError("message_category must be non-empty")
        if not self.stream_kind:
            raise ValueError("stream_kind must be non-empty")


@dataclass(frozen=True)
class DepthDescriptor:
    """Depth sensor metadata."""

    depth_id: str
    units: str
    encoding: str | None
    valid_min_range: float | None
    valid_max_range: float | None
    resolution_width: int | None
    resolution_height: int | None
    frame_id: str | None

    def __post_init__(self):
        # Validate required identifiers
        if not self.depth_id:
            raise ValueError("depth_id must be non-empty")
        if self.valid_min_range is not None and not math.isfinite(self.valid_min_range):
            raise ValueError("valid_min_range must be finite when specified")
        if self.valid_max_range is not None and not math.isfinite(self.valid_max_range):
            raise ValueError("valid_max_range must be finite when specified")
        if (self.valid_min_range is not None and
            self.valid_max_range is not None and
            self.valid_min_range > self.valid_max_range):
            raise ValueError("valid_min_range must be <= valid_max_range")
        if self.resolution_width is not None and self.resolution_width < 0:
            raise ValueError("resolution_width must be non-negative")
        if self.resolution_height is not None and self.resolution_height < 0:
            raise ValueError("resolution_height must be non-negative")


@dataclass(frozen=True)
class PointCloudField:
    """Individual field in a point cloud."""

    name: str
    offset: int
    datatype: str
    count: int

    def __post_init__(self):
        # Validate required identifiers
        if not self.name:
            raise ValueError("name must be non-empty")
        if self.offset < 0:
            raise ValueError("offset must be non-negative")
        if self.count <= 0:
            raise ValueError("count must be strictly positive")


@dataclass(frozen=True)
class PointCloudDescriptor:
    """Point cloud metadata without enforcing canonical organization."""

    pointcloud_id: str
    frame_id: str | None
    fields: tuple[PointCloudField, ...]
    width: int
    height: int
    is_dense: bool
    is_bigendian: bool

    def __post_init__(self):
        # Validate required identifiers
        if not self.pointcloud_id:
            raise ValueError("pointcloud_id must be non-empty")
        if self.width < 0:
            raise ValueError("width must be non-negative")
        if self.height < 0:
            raise ValueError("height must be non-negative")


@dataclass(frozen=True)
class LaserScanDescriptor:
    """Laser scan metadata."""

    scan_id: str
    frame_id: str | None
    angle_min: float
    angle_max: float
    angle_increment: float
    time_increment: float
    scan_time: float
    range_min: float
    range_max: float

    def __post_init__(self):
        # Validate required identifiers
        if not self.scan_id:
            raise ValueError("scan_id must be non-empty")
        if not math.isfinite(self.angle_min):
            raise ValueError("angle_min must be finite")
        if not math.isfinite(self.angle_max):
            raise ValueError("angle_max must be finite")
        if not math.isfinite(self.angle_increment):
            raise ValueError("angle_increment must be finite")
        if not math.isfinite(self.time_increment):
            raise ValueError("time_increment must be finite")
        if not math.isfinite(self.scan_time):
            raise ValueError("scan_time must be finite")
        if not math.isfinite(self.range_min):
            raise ValueError("range_min must be finite")
        if not math.isfinite(self.range_max):
            raise ValueError("range_max must be finite")
        if self.angle_min > self.angle_max:
            raise ValueError("angle_min must be <= angle_max")
        if self.range_min > self.range_max:
            raise ValueError("range_min must be <= range_max")


@dataclass(frozen=True)
class FrameDescriptor:
    """Frame identity and relationships without tf2 coupling."""

    frame_id: str
    parent_frame_id: str | None

    def __post_init__(self):
        # Validate required identifiers
        if not self.frame_id:
            raise ValueError("frame_id must be non-empty")


@dataclass(frozen=True)
class FreshnessStatus:
    """Observation evidence of freshness without policy thresholds."""

    observation_time: float
    age_seconds: float
    evidence: Evidence
    category: FreshnessCategory | None = None

    def __post_init__(self):
        # Validate numeric values
        if not math.isfinite(self.observation_time):
            raise ValueError("observation_time must be finite")
        if not math.isfinite(self.age_seconds) or self.age_seconds < 0:
            raise ValueError("age_seconds must be finite and non-negative")


@dataclass(frozen=True)
class SensorHealth:
    """Sensor health summary without physical safety claims."""

    sensor_id: str
    availability: bool
    freshness_evidence: Evidence
    rate_evidence: Evidence
    findings: tuple[str, ...]
    category: HealthCategory

    def __post_init__(self):
        # Validate required identifiers
        if not self.sensor_id:
            raise ValueError("sensor_id must be non-empty")
