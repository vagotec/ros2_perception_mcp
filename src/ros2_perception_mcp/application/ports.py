"""Application port definitions for ROS 2 perception MCP.

This module defines the application-facing contracts that separate domain
models from ROS adapters and hardware-specific implementations.
"""

from typing import Protocol
from ros2_perception_mcp.domain.models import (
    SensorDescriptor,
    StreamDescriptor,
    CameraDescriptor,
    DepthDescriptor,
    PointCloudDescriptor,
    LaserScanDescriptor,
    FrameDescriptor,
    FreshnessStatus,
    SensorHealth,
)

class PerceptionPort(Protocol):
    """Application port for semantic perception operations."""

    def discover_sensors(self) -> tuple[SensorDescriptor, ...]:
        """Discover all available perception sensors."""

    def discover_streams(self, sensor_id: str) -> tuple[StreamDescriptor, ...]:
        """Discover streams from a specific sensor."""

    def get_camera_metadata(self, camera_id: str) -> CameraDescriptor:
        """Get metadata for a specific camera."""

    def get_depth_metadata(self, depth_id: str) -> DepthDescriptor:
        """Get metadata for a specific depth sensor."""

    def get_pointcloud_metadata(self, pointcloud_id: str) -> PointCloudDescriptor:
        """Get metadata for a specific point cloud."""

    def get_laserscan_metadata(self, scan_id: str) -> LaserScanDescriptor:
        """Get metadata for a specific laser scan."""

    def get_frame_relationships(self, frame_id: str) -> tuple[FrameDescriptor, ...]:
        """Get frame relationship information for a given frame."""

    def get_freshness_evidence(self, sensor_id: str) -> FreshnessStatus:
        """Get freshness evidence for a sensor."""

    def get_health_evidence(self, sensor_id: str) -> SensorHealth:
        """Get health evidence for a sensor."""
