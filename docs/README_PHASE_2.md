# Phase 2 - Architecture and Scope

## Goal and result

Define the dependency direction, ownership boundary, initial semantic language,
and safety posture before perception features are implemented.

```text
MCP Client
    | stdio
    v
MCP Server -> Semantic Perception MCP Surface -> PerceptionService
    -> Domain Models + Safety / Bounds -> Application Ports
    -> RosPerceptionAdapter -> JazzyRosPerceptionAdapter -> ROS 2 Jazzy
    -> Image / CameraInfo / PointCloud2 / LaserScan / TF
    -> RealSense D435i / RPLIDAR A2M8 verification hardware
```

Dependencies point inward: MCP and ROS are adapters around application and
domain code. Domain and application code must not import MCP, `rclpy`, ROS
messages, `tf2`, or vendor SDKs. Application ports describe semantic needs; the
Jazzy adapter performs ROS discovery, subscription, message conversion, and
resource lifecycle management.

## Initial domain vocabulary for Phase 3

- `SensorDescriptor`: semantic identity, kind, streams, frames, and availability.
- `StreamDescriptor`: stream kind, source, message category, frame, encoding,
  and observed status.
- `CameraDescriptor` and `CameraIntrinsics`: camera/stream relationships and
  calibrated projection metadata derived from `CameraInfo`.
- `DepthDescriptor`: units, encoding, valid range, resolution, and bounded-data
  availability.
- `PointCloudDescriptor`: frame, fields, dimensions, organization, density,
  endianness, and bounded-sample availability.
- `LaserScanDescriptor`: frame, angular/range bounds, increments, timing, and
  bounded-sample availability.
- `FrameDescriptor`: frame identity and queryable relationships without leaking
  a `tf2` buffer.
- `FreshnessStatus`: observation time, age, threshold, and freshness category.
- `SensorHealth`: availability, freshness/rate evidence, findings, and category.

Names and exact invariants are proposals to be finalized and implemented in
Phase 3. ROS topic names and message types are adapter metadata, not domain
identity. Device profiles will be declarative hints below the application
boundary, never conditions embedded in domain behavior.

## Safety and bounded-data policy

- Version 0.1.0 is read-only-first; inspection cannot configure devices or
  cause actuation.
- Image, depth, point-cloud, and scan outputs require explicit maximum sample
  counts and byte limits enforced below the MCP surface.
- Full-rate streams and unbounded payload forwarding are prohibited.
- Freshness and rate are timestamped observations, not guarantees.
- Health summarizes evidence and never claims physical safety.
- Malformed data, staleness, missing transforms, unsupported encodings, and
  bound violations become stable semantic failures rather than raw ROS errors.

## Ownership exclusions

The public surface will not provide arbitrary topic subscriptions/publications,
service/action calls, parameter mutation, process or launch execution, shell
commands, camera configuration, LiDAR motor control, ROS control, MoveIt, robot
movement, SLAM, Nav2, detection, segmentation, or pose estimation.

## Authoritative assumptions

- MCP protocol baseline: 2025-11-25. Stdio is a standard transport; tools,
  resources, and prompts are distinct optional server capabilities.
- MCP Python SDK: resolved 2.0.0. `MCPServer.run(transport="stdio")` is the
  supported synchronous entry point used here.
- ROS target: Jazzy on Ubuntu 24.04. Locally installed ros-base Debian package
  version is 0.11.0 and `sensor_msgs` is 5.3.8.
- Message field semantics will come from installed/official Jazzy definitions
  during adapter work. TF relationships are time-buffered frame-tree queries.
- RealSense and SLAMTEC driver versions and conventions are not assumed until
  their integration phases.

## Deferred

Phase 2 defines contracts conceptually only. Phase 3 has not started: there are
no domain dataclasses, application protocols, service methods, ROS conversions,
MCP capabilities, or feature tests.
