"""Perception service implementation for ROS 2 perception MCP.

This module implements the main application service that provides semantic
perception operations through the PerceptionPort abstraction.
"""

from ros2_perception_mcp.application.ports import PerceptionPort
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

class PerceptionService:
    """Main application service boundary for semantic perception operations."""

    def __init__(self, port: PerceptionPort):
        """Initialize with application port abstraction."""
        self._port = port

    def discover_sensors(self) -> tuple[SensorDescriptor, ...]:
        """Discover all available perception sensors."""
        return self._port.discover_sensors()

    def discover_streams(self, sensor_id: str) -> tuple[StreamDescriptor, ...]:
        """Discover streams from a specific sensor."""
        return self._port.discover_streams(sensor_id)

    def get_camera_metadata(self, camera_id: str) -> CameraDescriptor:
        """Get metadata for a specific camera."""
        return self._port.get_camera_metadata(camera_id)

    def get_depth_metadata(self, depth_id: str) -> DepthDescriptor:
        """Get metadata for a specific depth sensor."""
        return self._port.get_depth_metadata(depth_id)

    def get_pointcloud_metadata(self, pointcloud_id: str) -> PointCloudDescriptor:
        """Get metadata for a specific point cloud."""
        return self._port.get_pointcloud_metadata(pointcloud_id)

    def get_laserscan_metadata(self, scan_id: str) -> LaserScanDescriptor:
        """Get metadata for a specific laser scan."""
        return self._port.get_laserscan_metadata(scan_id)

    def get_frame_relationships(self, frame_id: str) -> tuple[FrameDescriptor, ...]:
        """Get frame relationship information for a given frame."""
        return self._port.get_frame_relationships(frame_id)

    def get_freshness_evidence(self, sensor_id: str) -> FreshnessStatus:
        """Get freshness evidence for a sensor."""
        return self._port.get_freshness_evidence(sensor_id)

    def get_health_evidence(self, sensor_id: str) -> SensorHealth:
        """Get health evidence for a sensor."""
        return self._port.get_health_evidence(sensor_id)
