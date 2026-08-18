"""Tests for domain models in ROS 2 perception MCP."""

from dataclasses import FrozenInstanceError

import pytest

from ros2_perception_mcp.domain.models import (
    CameraDescriptor,
    DepthDescriptor,
    FreshnessCategory,
    FreshnessStatus,
    HealthCategory,
    LaserScanDescriptor,
    PointCloudDescriptor,
    PointCloudField,
    SensorDescriptor,
    SensorHealth,
    StreamDescriptor,
)


def test_frozen_dataclass_immutability():
    """Test that dataclasses are frozen and immutable."""
    descriptor = CameraDescriptor(
        camera_id="test_camera",
        camera_intrinsics=None,
        resolution_width=640,
        resolution_height=480,
        frame_id="camera_frame",
    )

    with pytest.raises(FrozenInstanceError):
        descriptor.camera_id = "modified"


def test_required_identifier_validation():
    """Test validation of required identifiers."""
    with pytest.raises(ValueError, match="camera_id must be non-empty"):
        CameraDescriptor(
            camera_id="",
            camera_intrinsics=None,
            resolution_width=640,
            resolution_height=480,
            frame_id="camera_frame",
        )

    with pytest.raises(ValueError, match="sensor_id must be non-empty"):
        SensorDescriptor(
            sensor_id="",
            sensor_kind="camera",
            streams=(),
            frames=(),
            available=True,
        )


def test_camera_descriptor_optional_resolution():
    """Test that CameraDescriptor accepts None for resolution."""
    descriptor = CameraDescriptor(
        camera_id="test_camera",
        camera_intrinsics=None,
        resolution_width=None,
        resolution_height=None,
        frame_id="camera_frame",
    )

    assert descriptor.resolution_width is None
    assert descriptor.resolution_height is None


def test_depth_descriptor_optional_range_resolution():
    """Test that DepthDescriptor accepts None for range/resolution metadata."""
    descriptor = DepthDescriptor(
        depth_id="test_depth",
        units="m",
        encoding=None,
        valid_min_range=None,
        valid_max_range=None,
        resolution_width=None,
        resolution_height=None,
        frame_id="depth_frame",
    )

    assert descriptor.valid_min_range is None
    assert descriptor.valid_max_range is None
    assert descriptor.resolution_width is None
    assert descriptor.resolution_height is None


def test_negative_dimensions_rejected():
    """Test that negative dimensions are rejected."""
    with pytest.raises(ValueError, match="resolution_width must be non-negative"):
        CameraDescriptor(
            camera_id="test_camera",
            camera_intrinsics=None,
            resolution_width=-1,
            resolution_height=480,
            frame_id="camera_frame",
        )

    with pytest.raises(ValueError, match="width must be non-negative"):
        PointCloudDescriptor(
            pointcloud_id="test_pointcloud",
            frame_id="pointcloud_frame",
            fields=(),
            width=-1,
            height=480,
            is_dense=True,
            is_bigendian=False,
        )

    with pytest.raises(ValueError, match="height must be non-negative"):
        PointCloudDescriptor(
            pointcloud_id="test_pointcloud",
            frame_id="pointcloud_frame",
            fields=(),
            width=640,
            height=-1,
            is_dense=True,
            is_bigendian=False,
        )


def test_pointcloudfield_offset_and_count_validation():
    """Test PointCloudField offset >= 0 and count > 0 validation."""
    with pytest.raises(ValueError, match="offset must be non-negative"):
        PointCloudField(
            name="x",
            offset=-1,
            datatype="FLOAT32",
            count=1,
        )

    with pytest.raises(ValueError, match="count must be strictly positive"):
        PointCloudField(
            name="x",
            offset=0,
            datatype="FLOAT32",
            count=0,
        )


def test_pointclouddescriptor_non_negative_dimensions():
    """Test PointCloudDescriptor non-negative dimensions."""
    descriptor = PointCloudDescriptor(
        pointcloud_id="test_pointcloud",
        frame_id="pointcloud_frame",
        fields=(),
        width=640,
        height=480,
        is_dense=True,
        is_bigendian=False,
    )

    assert descriptor.width == 640
    assert descriptor.height == 480


def test_laserscandescriptor_finite_values():
    """Test LaserScanDescriptor finite numeric values and min/max relationships."""
    with pytest.raises(ValueError, match="angle_min must be finite"):
        LaserScanDescriptor(
            scan_id="test_scan",
            frame_id="scan_frame",
            angle_min=float("inf"),
            angle_max=1.0,
            angle_increment=0.1,
            time_increment=0.01,
            scan_time=0.1,
            range_min=0.1,
            range_max=10.0,
        )

    with pytest.raises(ValueError, match="angle_min must be <= angle_max"):
        LaserScanDescriptor(
            scan_id="test_scan",
            frame_id="scan_frame",
            angle_min=2.0,
            angle_max=1.0,
            angle_increment=0.1,
            time_increment=0.01,
            scan_time=0.1,
            range_min=0.1,
            range_max=10.0,
        )

    with pytest.raises(ValueError, match="range_min must be <= range_max"):
        LaserScanDescriptor(
            scan_id="test_scan",
            frame_id="scan_frame",
            angle_min=0.0,
            angle_max=1.0,
            angle_increment=0.1,
            time_increment=0.01,
            scan_time=0.1,
            range_min=10.0,
            range_max=1.0,
        )


def test_freshnessstatus_finite_values():
    """Test FreshnessStatus finite observation_time and finite non-negative age_seconds."""
    with pytest.raises(ValueError, match="observation_time must be finite"):
        FreshnessStatus(
            observation_time=float("inf"),
            age_seconds=1.0,
            evidence=(),
        )

    with pytest.raises(ValueError, match="age_seconds must be finite and non-negative"):
        FreshnessStatus(
            observation_time=1.0,
            age_seconds=-1.0,
            evidence=(),
        )

    with pytest.raises(ValueError, match="age_seconds must be finite and non-negative"):
        FreshnessStatus(
            observation_time=1.0,
            age_seconds=float("inf"),
            evidence=(),
        )


def test_freshnesscategory_and_healthcategory_strenum():
    """Test FreshnessCategory and HealthCategory StrEnum behavior."""
    assert FreshnessCategory.FRESH == "FRESH"
    assert FreshnessCategory.STALE == "STALE"
    assert FreshnessCategory.UNKNOWN == "UNKNOWN"

    assert HealthCategory.OK == "OK"
    assert HealthCategory.DEGRADED == "DEGRADED"
    assert HealthCategory.UNAVAILABLE == "UNAVAILABLE"
    assert HealthCategory.UNKNOWN == "UNKNOWN"


def test_sensorhealth_evidence_only_construction():
    """Test SensorHealth evidence-only construction."""
    health = SensorHealth(
        sensor_id="test_sensor",
        availability=True,
        freshness_evidence=(("timestamp", 1.0), ("age", 0.5)),
        rate_evidence=(("frequency", 10.0),),
        findings=(),
        category=HealthCategory.OK,
    )

    assert health.sensor_id == "test_sensor"
    assert health.availability is True
    assert health.freshness_evidence == (("timestamp", 1.0), ("age", 0.5))
    assert health.rate_evidence == (("frequency", 10.0),)
    assert health.findings == ()
    assert health.category == HealthCategory.OK


def test_tuple_immutability():
    """Test that tuple-based collections are immutable."""
    evidence = (("timestamp", 1.0), ("age", 0.5))

    with pytest.raises(TypeError):
        evidence[0] = ("timestamp", 2.0)

    stream_descriptor = StreamDescriptor(
        stream_id="test_stream",
        source="test_source",
        message_category="test_category",
        frame_id="test_frame",
        encoding="test_encoding",
        stream_kind="test_kind",
        status="test_status",
    )

    sensor_descriptor = SensorDescriptor(
        sensor_id="test_sensor",
        sensor_kind="camera",
        streams=(stream_descriptor,),
        frames=("frame1", "frame2"),
        available=True,
    )

    assert isinstance(sensor_descriptor.streams, tuple)
    assert isinstance(sensor_descriptor.frames, tuple)

    with pytest.raises(TypeError):
        sensor_descriptor.streams[0] = stream_descriptor

    with pytest.raises(TypeError):
        sensor_descriptor.frames[0] = "test"
