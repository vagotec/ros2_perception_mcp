"""Tests for application service in ROS 2 perception MCP.

This module contains tests for the PerceptionService implementation.
"""

from ros2_perception_mcp.application.service import PerceptionService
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


class FakePerceptionPort(PerceptionPort):
    """Fake implementation for testing service delegation."""

    def __init__(self):
        """Initialize fake port with stable attributes."""
        self.sensor = SensorDescriptor(
            sensor_id="test_sensor",
            sensor_kind="camera",
            streams=(),
            frames=(),
            available=True,
        )
        self.stream = StreamDescriptor(
            stream_id="test_stream",
            source="test_source",
            message_category="test_category",
            frame_id="test_frame",
            encoding="test_encoding",
            stream_kind="test_kind",
            status="test_status",
        )
        self.camera = CameraDescriptor(
            camera_id="test_camera",
            camera_intrinsics=None,
            resolution_width=640,
            resolution_height=480,
            frame_id="camera_frame",
        )
        self.sensors = (self.sensor,)
        self.streams = (self.stream,)

    def discover_sensors(self) -> tuple[SensorDescriptor, ...]:
        """Discover all available perception sensors."""
        return self.sensors

    def discover_streams(self, sensor_id: str) -> tuple[StreamDescriptor, ...]:
        """Discover streams from a specific sensor."""
        return self.streams

    def get_camera_metadata(self, camera_id: str) -> CameraDescriptor:
        """Get metadata for a specific camera."""
        return self.camera

    def get_depth_metadata(self, depth_id: str) -> DepthDescriptor:
        """Get metadata for a specific depth sensor."""
        raise NotImplementedError

    def get_pointcloud_metadata(self, pointcloud_id: str) -> PointCloudDescriptor:
        """Get metadata for a specific point cloud."""
        raise NotImplementedError

    def get_laserscan_metadata(self, scan_id: str) -> LaserScanDescriptor:
        """Get metadata for a specific laser scan."""
        raise NotImplementedError

    def get_frame_relationships(self, frame_id: str) -> tuple[FrameDescriptor, ...]:
        """Get frame relationship information for a given frame."""
        raise NotImplementedError

    def get_freshness_evidence(self, sensor_id: str) -> FreshnessStatus:
        """Get freshness evidence for a sensor."""
        raise NotImplementedError

    def get_health_evidence(self, sensor_id: str) -> SensorHealth:
        """Get health evidence for a sensor."""
        raise NotImplementedError


def test_perception_service_initialization():
    """Test that PerceptionService can be initialized with a port."""
    fake_port = FakePerceptionPort()
    service = PerceptionService(port=fake_port)

    assert service._port is fake_port


def test_perception_service_delegation():
    """Test that PerceptionService properly delegates to the port."""
    fake_port = FakePerceptionPort()
    service = PerceptionService(port=fake_port)

    assert service.discover_sensors() is fake_port.sensors
    assert service.discover_streams("test_sensor") is fake_port.streams
    assert service.get_camera_metadata("test_camera") is fake_port.camera
