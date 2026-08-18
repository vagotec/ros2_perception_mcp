# Phase 3 - Domain Models and Application Ports

## Status

Phase 3 is divided into two implementation steps:

- Phase 3A - Domain models — **COMPLETE**
- Phase 3B - Application ports and service boundary — **NEXT**

Phase 3 as a whole remains **IN PROGRESS** until Phase 3B has been implemented,
tested, reviewed, and documented.

---

## Goal

Implement the vendor-neutral domain and application boundary defined
conceptually in Phase 2 without coupling the core architecture to ROS 2, MCP,
sensor vendors, or hardware-specific APIs.

The intended dependency direction remains:

```text
MCP Client
    |
    v
MCP Adapter / Semantic Perception Surface
    |
    v
Application Layer
    |
    v
Domain Layer
    ^
    |
ROS 2 Adapter
    |
    v
ROS 2 Jazzy
```

The domain and application layers form the stable semantic core.

ROS 2, MCP, and hardware integrations are adapters around that core and must
not become dependencies of the domain model.

---

# Phase 3A - Domain Models

## Goal

Implement the pure Python perception domain model that later application,
ROS 2 Jazzy adapter, MCP, safety/bounds, and hardware-verification phases can
use.

Phase 3A implements data representation and deterministic structural
validation only.

It does not implement ROS communication, MCP capabilities, sensor access,
hardware control, or application orchestration.

---

## Result

The Phase 3A domain implementation is located in:

```text
src/ros2_perception_mcp/domain/models.py
```

Public domain exports are provided through:

```text
src/ros2_perception_mcp/domain/__init__.py
```

Focused tests are located in:

```text
tests/test_domain_models.py
```

The domain layer remains independent of:

- `rclpy`
- ROS message packages
- `tf2`
- MCP SDK types
- RealSense SDKs
- SLAMTEC SDKs
- OpenCV
- device-specific APIs
- hardware access
- ROS executors
- ROS subscriptions

The RealSense D435i and RPLIDAR A2M8 remain future physical verification
devices and are not dependencies of the domain architecture.

---

## Implemented Domain Models

Phase 3A implements eleven domain dataclasses.

### `SensorDescriptor`

Represents the semantic identity and observed characteristics of a perception
sensor.

Current fields:

```text
sensor_id: str
sensor_kind: str
streams: tuple[StreamDescriptor, ...]
frames: tuple[str, ...]
available: bool
```

Responsibilities:

- identify a sensor semantically
- describe its sensor kind
- associate observed streams
- associate known frame identifiers
- represent observed availability

The model does not contain ROS node objects, subscriptions, vendor handles, or
hardware objects.

---

### `StreamDescriptor`

Represents a semantic perception data stream.

Current fields:

```text
stream_id: str
source: str
message_category: str
frame_id: str | None
encoding: str | None
stream_kind: str
status: str
```

Responsibilities:

- identify a stream
- describe its observed source
- describe the message category
- associate an optional frame
- preserve optional encoding information
- classify the stream semantically
- expose an observed status

The domain does not restrict stream kinds, encodings, or message categories to
closed enumerations.

This allows future and vendor-specific stream types to remain representable.

---

### `CameraDescriptor`

Represents semantic camera metadata.

Current fields:

```text
camera_id: str
camera_intrinsics: CameraIntrinsics | None
resolution_width: int | None
resolution_height: int | None
frame_id: str | None
stream_id: str | None = None
```

Responsibilities:

- identify a camera
- associate optional calibration information
- represent optional observed resolution
- associate an optional frame
- associate an optional stream

Resolution is intentionally optional.

A camera can therefore be represented before complete stream metadata has been
observed.

---

### `CameraIntrinsics`

Represents vendor-neutral camera calibration metadata.

Current fields:

```text
focal_length_x: float
focal_length_y: float
principal_point_x: float
principal_point_y: float
distortion_coefficients: tuple[float, ...]
camera_model: str
```

Responsibilities:

- represent focal lengths
- represent the principal point
- preserve distortion coefficients
- preserve the camera model identifier

The model does not depend on `sensor_msgs/msg/CameraInfo`.

Conversion from ROS 2 `CameraInfo` belongs to a later ROS adapter phase.

Structural validation currently requires:

- focal lengths to be finite and positive
- principal-point values to be finite
- distortion coefficients to contain finite values

No vendor-specific calibration limits are imposed.

---

### `DepthDescriptor`

Represents semantic depth-stream metadata.

Current fields:

```text
depth_id: str
units: str
encoding: str | None
valid_min_range: float | None
valid_max_range: float | None
resolution_width: int | None
resolution_height: int | None
frame_id: str | None
```

Responsibilities:

- identify depth data
- preserve units
- preserve optional encoding
- represent optional valid range metadata
- represent optional resolution
- associate an optional frame

Unknown range and resolution metadata are intentionally represented with
`None`.

The domain does not invent missing sensor characteristics.

---

### `PointCloudField`

Represents one descriptive field in a point-cloud schema.

Current fields:

```text
name: str
offset: int
datatype: str
count: int
```

Responsibilities:

- preserve the field name
- preserve its byte offset
- preserve its datatype identifier
- preserve its element count

Structural validation requires:

- a non-empty field name
- a non-negative offset
- a strictly positive count

The datatype remains an open string.

The domain intentionally does not define a closed datatype enum.

---

### `PointCloudDescriptor`

Represents point-cloud metadata without imposing a canonical point-cloud
schema.

Current fields:

```text
pointcloud_id: str
frame_id: str | None
fields: tuple[PointCloudField, ...]
width: int
height: int
is_dense: bool
is_bigendian: bool
```

Responsibilities:

- identify a point cloud
- associate an optional frame
- describe its fields
- represent dimensions
- preserve density information
- preserve endianness information

The model intentionally does not require canonical `x`, `y`, or `z` fields.

This is important because the perception MCP must inspect representable
point-cloud schemas rather than reject unusual, incomplete, future, or
vendor-specific schemas.

The model also does not introduce a canonical point-cloud organization enum.

---

### `LaserScanDescriptor`

Represents semantic laser-scan metadata.

Current fields:

```text
scan_id: str
frame_id: str | None
angle_min: float
angle_max: float
angle_increment: float
time_increment: float
scan_time: float
range_min: float
range_max: float
```

Responsibilities:

- identify a laser scan
- associate an optional frame
- represent angular bounds
- represent angular increments
- represent timing metadata
- represent range bounds

Structural validation requires numeric metadata to be finite.

The following relationships are also enforced:

```text
angle_min <= angle_max
range_min <= range_max
```

The domain does not impose hardware-specific scan angles, frequencies, or
distance limits.

---

### `FrameDescriptor`

Represents frame identity and a queryable parent relationship without exposing
a `tf2` implementation object.

Current fields:

```text
frame_id: str
parent_frame_id: str | None
```

Responsibilities:

- identify a frame
- represent an optional parent frame

The model intentionally does not contain:

- a `tf2` buffer
- ROS transform messages
- ROS timestamps
- transform listeners
- ROS nodes

TF lookup and conversion belong to later ROS adapter phases.

---

### `FreshnessStatus`

Represents observed freshness evidence without embedding freshness policy.

Current fields:

```text
observation_time: float
age_seconds: float
evidence: Evidence
category: FreshnessCategory | None = None
```

Responsibilities:

- preserve observation time
- preserve calculated age
- preserve supporting evidence
- optionally carry an application-derived freshness category

Structural validation requires:

- `observation_time` to be finite
- `age_seconds` to be finite
- `age_seconds` to be non-negative

Freshness thresholds are intentionally not stored in this domain model.

The domain represents evidence and result state, not the policy used to derive
that state.

---

### `SensorHealth`

Represents a semantic summary of observed sensor-health evidence.

Current fields:

```text
sensor_id: str
availability: bool
freshness_evidence: Evidence
rate_evidence: Evidence
findings: tuple[str, ...]
category: HealthCategory
```

Responsibilities:

- associate health information with a sensor
- represent observed availability
- preserve freshness evidence
- preserve rate evidence
- preserve semantic findings
- expose a bounded health category

`SensorHealth` is explicitly evidence-oriented.

It must never be interpreted as a physical-safety certification or guarantee.

For example, a health category of `OK` does not mean that:

- a robot is physically safe
- a workspace is safe
- a sensor is correctly mounted
- sensor measurements are physically correct
- actuation is safe
- autonomous operation is safe

Physical safety is outside the responsibility of this model.

---

# Finite Domain States

Phase 3A introduces two application-owned finite classifications using Python
3.12 `StrEnum`.

## `FreshnessCategory`

```text
FRESH
STALE
UNKNOWN
```

These values represent a bounded semantic result.

They do not define the threshold policy that determines freshness.

---

## `HealthCategory`

```text
OK
DEGRADED
UNAVAILABLE
UNKNOWN
```

These values represent the bounded semantic health states currently required by
the v0.1.0 architecture.

They do not represent physical-safety states.

---

# Open-Ended Semantic Values

Not every classification is represented as an enum.

Several values deliberately remain strings because their possible values are
not owned or exhaustively known by the domain.

Examples include:

- `sensor_kind`
- `stream_kind`
- `message_category`
- `encoding`
- point-cloud `datatype`
- `frame_id`
- `camera_model`
- stream `status`
- source identifiers

This is intentional.

Closing these values into enums would unnecessarily couple the domain to the
currently known ROS messages, sensor vendors, encodings, or device types.

Future ROS 2 versions, drivers, sensors, and vendor-specific metadata must
remain representable without requiring changes to the core domain model.

---

# Immutable Domain Values

All Phase 3A domain models are implemented as frozen dataclasses:

```python
@dataclass(frozen=True)
```

This prevents normal reassignment of model fields after construction.

Collections that form part of immutable domain values use tuples rather than
mutable lists.

Examples include:

```text
SensorDescriptor.streams
SensorDescriptor.frames
CameraIntrinsics.distortion_coefficients
PointCloudDescriptor.fields
FreshnessStatus.evidence
SensorHealth.freshness_evidence
SensorHealth.rate_evidence
SensorHealth.findings
```

The evidence representation is:

```python
EvidenceValue = str | int | float | bool
Evidence = tuple[tuple[str, EvidenceValue], ...]
```

This provides a small immutable evidence representation without introducing a
dependency on ROS, MCP, Pydantic, or vendor-specific structures.

---

# Structural Validation Policy

Phase 3A validates only deterministic structural invariants.

It does not attempt to validate physical reality, hardware correctness, vendor
limits, or application policy.

Implemented validation includes:

- required identifiers must be non-empty where enforced
- known dimensions must be non-negative
- point-cloud field offsets must be non-negative
- point-cloud field counts must be strictly positive
- camera intrinsic numeric values must be finite
- focal lengths must be positive
- known depth ranges must contain finite values
- known minimum values must not exceed known maximum values
- laser-scan numeric metadata must be finite
- laser-scan angular bounds must remain ordered
- laser-scan range bounds must remain ordered
- freshness observation time must be finite
- freshness age must be finite and non-negative

The implementation deliberately avoids speculative validation such as:

- arbitrary maximum camera resolution
- arbitrary LiDAR distance limits
- arbitrary scan frequencies
- vendor-specific focal-length ranges
- canonical point-cloud schemas
- hard-coded freshness thresholds
- hard-coded health thresholds

Such rules either belong to later application policy or must be derived from
authoritative sensor/ROS metadata.

---

# Unknown and Incomplete Metadata

A perception inspection system must be able to represent incomplete knowledge.

For this reason, several values may explicitly be `None`.

Examples include:

- camera resolution
- camera calibration
- camera frame
- camera stream relationship
- stream frame
- stream encoding
- depth encoding
- depth range
- depth resolution
- depth frame
- point-cloud frame
- laser-scan frame
- frame parent relationship
- freshness category

`None` means that the information is currently unknown, unavailable, or not
observed.

The domain must not fabricate metadata merely to satisfy a model.

---

# Point-Cloud Policy

Point-cloud representation is intentionally descriptive.

The Phase 3A domain does not enforce a canonical schema.

In particular, it does not require:

```text
x
y
z
```

fields.

It also does not introduce closed enums for all possible point-cloud field
datatypes or organizations.

This preserves compatibility with:

- unusual ROS 2 point clouds
- vendor-specific fields
- additional semantic fields
- organized clouds
- unorganized clouds
- incomplete observations
- future message conventions

Bounded extraction of actual point data is deferred to the PointCloud2 feature
phase.

---

# Freshness Policy

Phase 2 originally proposed a `FreshnessStatus` containing:

```text
observation time
age
threshold
freshness category
```

Phase 3A deliberately refines this design.

The implemented model contains:

```text
observation time
age
evidence
optional freshness category
```

A freshness threshold is not stored in the domain value.

This is intentional because a threshold is policy, not observation evidence.

Different stream types may require different freshness expectations.

For example, appropriate freshness policies for:

- camera images
- depth images
- laser scans
- point clouds
- transforms

may differ substantially.

Threshold configuration and category derivation therefore belong to later
application and safety/bounds work.

This keeps the domain representation independent of deployment-specific policy.

---

# Health Policy

`SensorHealth` summarizes evidence from perception observations.

Possible evidence can later include:

- availability
- message observations
- freshness
- observed rate
- missing metadata
- malformed data
- missing transforms
- bounded diagnostic findings

Health categories remain semantic inspection results.

They must not become:

- physical-safety certifications
- hardware guarantees
- robot safety decisions
- control authorization
- motion authorization

This boundary is especially important because `ros2_perception_mcp` is an
inspection system, not a safety controller.

---

# Vendor-Neutrality

The domain layer must remain vendor-neutral.

No domain behavior may depend on identifying a device as:

```text
Intel RealSense D435i
RPLIDAR A2M8
```

These devices are planned physical verification targets for v0.1.0.

They are not domain types.

A future camera, depth camera, LiDAR, or compatible ROS 2 perception source must
be representable through the same semantic model without requiring
vendor-specific domain logic.

Vendor-specific knowledge, when eventually required, belongs below the
application boundary in adapters or declarative profiles.

---

# ROS 2 Independence

Phase 3A deliberately contains no ROS 2 imports.

The domain does not know about:

```text
sensor_msgs/msg/Image
sensor_msgs/msg/CameraInfo
sensor_msgs/msg/PointCloud2
sensor_msgs/msg/LaserScan
geometry_msgs
tf2_ros
rclpy
```

Later ROS 2 Jazzy adapters will translate ROS observations into the domain
models.

For example:

```text
ROS 2 CameraInfo
        |
        v
Jazzy ROS adapter
        |
        v
CameraIntrinsics
```

and:

```text
ROS 2 PointCloud2
        |
        v
Jazzy ROS adapter
        |
        v
PointCloudDescriptor
```

This translation boundary prevents ROS message structures from becoming the
public semantic API of the MCP server.

---

# MCP Independence

Phase 3A also contains no MCP SDK types.

The domain models are not MCP tools, resources, prompts, or protocol objects.

The intended future direction is:

```text
ROS 2
  |
  v
ROS Adapter
  |
  v
Application Service
  |
  v
Domain Models
  |
  v
MCP Adapter
  |
  v
MCP Client
```

The same domain and application logic should remain usable independently of a
specific MCP transport or client.

---

# Safety Boundary

The v0.1.0 project remains read-only-first.

Phase 3A introduces no mechanism capable of:

- publishing arbitrary ROS topics
- calling arbitrary ROS services
- invoking arbitrary ROS actions
- changing ROS parameters
- starting ROS processes
- starting launch files
- executing shell commands
- configuring cameras
- configuring LiDARs
- controlling LiDAR motors
- controlling robot motors
- moving a robot
- moving a manipulator
- changing hardware state

The domain models are data representations only.

---

# Bounded-Data Principle

The project architecture requires perception payload access to remain bounded.

Phase 3A does not yet implement sample extraction or payload limits.

Later phases must ensure that image, depth, point-cloud, and laser-scan access
does not turn the MCP server into an unrestricted high-bandwidth streaming
interface.

The intended model is:

```text
continuous ROS perception stream
              |
              v
       ROS adapter observes
              |
              v
 semantic metadata / bounded sample
              |
              v
         MCP response
```

not:

```text
continuous ROS perception stream
              |
              v
      unrestricted forwarding
              |
              v
           MCP client
```

Full-rate image and point-cloud streaming remains explicitly out of scope for
v0.1.0.

---

# Phase 3A Verification

Focused tests are implemented in:

```text
tests/test_domain_models.py
```

The tests currently cover:

1. frozen dataclass immutability
2. required identifier validation
3. optional camera resolution
4. optional depth range and resolution metadata
5. rejection of negative known dimensions
6. point-cloud field offset and count validation
7. point-cloud descriptor dimension validation
8. laser-scan finite-value and range validation
9. freshness timestamp and age validation
10. `FreshnessCategory` and `HealthCategory` `StrEnum` behavior
11. evidence-only `SensorHealth` construction
12. tuple-based immutable collections and evidence

The focused Phase 3A test command is:

```bash
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
uv run python -m pytest -q tests/test_domain_models.py
```

Verified result:

```text
............                                                             [100%]
12 passed in 0.01s
```

---

# Pytest Environment Note

The development environment includes ROS 2 Jazzy.

ROS 2 exposes pytest plugins such as `launch_testing` through the Python
environment.

During initial testing, automatic pytest plugin loading caused an unrelated ROS
launch-testing dependency to be imported and resulted in:

```text
ModuleNotFoundError: No module named 'yaml'
```

This failure was not caused by the Phase 3A domain models.

For the focused pure-Python domain test suite, automatic third-party pytest
plugin loading is therefore disabled:

```bash
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
```

This isolates the domain tests from unrelated ROS pytest plugins.

ROS-specific tests in later phases may use their required ROS testing
environment explicitly.

---

# Development Dependency

`pytest` was added as a project development dependency during Phase 3A.

The project therefore keeps the test dependency reproducible through the
project configuration and `uv.lock`.

The domain itself still has no runtime dependency on pytest.

---

# Phase 3A Explicitly Does Not Implement

Phase 3A does not implement:

- application ports
- `PerceptionService`
- ROS 2 adapters
- ROS discovery
- ROS subscriptions
- ROS executors
- ROS message conversion
- TF lookup
- MCP tools
- MCP resources
- MCP prompts
- MCP perception capabilities
- sensor profiles
- hardware access
- RealSense integration
- RPLIDAR integration
- camera configuration
- LiDAR configuration
- LiDAR motor control
- parameter mutation
- process execution
- launch execution
- shell execution
- robot control
- manipulator control
- full-rate image streaming
- full-rate point-cloud streaming
- object detection
- segmentation
- pose estimation
- SLAM
- Nav2
- MoveIt
- IMU support

These exclusions prevent Phase 3A from absorbing responsibilities assigned to
later phases or other dedicated MCP servers.

---

# Relationship to Other MCP Servers

`ros2_perception_mcp` remains a dedicated perception server.

Responsibilities intentionally remain separated from the other MCP projects.

```text
ros2_mcp
    -> generic bounded ROS 2 inspection

ros2_control_mcp
    -> ros2_control semantics

ros2_manipulator_mcp
    -> manipulator-specific semantics

ros2_perception_mcp
    -> perception and sensor semantics
```

Phase 3A must not introduce generic ROS functionality that belongs to
`ros2_mcp`.

It must not introduce control semantics that belong to `ros2_control_mcp`.

It must not introduce manipulator or actuation semantics that belong to
`ros2_manipulator_mcp`.

---

# Planned Physical Verification

The two physical sensors planned for later v0.1.0 hardware verification are:

1. Intel RealSense D435i
2. RPLIDAR A2M8

The roadmap currently assigns:

```text
Phase 14 - Real-hardware verification — RealSense D435i
Phase 15 - Real-hardware verification — RPLIDAR A2M8
```

These phases will verify that the vendor-neutral semantic architecture works
with real ROS 2 perception hardware.

Hardware-specific assumptions must not be introduced into the domain model
before those integration requirements are established from authoritative
sources and actual observed behavior.

---

# Phase 3A Completion Criteria

Phase 3A is considered complete because:

- the agreed domain models are implemented
- domain models are frozen dataclasses
- immutable domain collections use tuples
- finite application-owned states use `StrEnum`
- open-ended classifications remain extensible
- structural invariants are validated
- unknown metadata remains representable
- the domain has no ROS dependency
- the domain has no MCP dependency
- the domain has no vendor SDK dependency
- no hardware functionality was introduced
- focused tests pass
- Phase 3A architecture and decisions are documented

Phase 3A status:

```text
COMPLETE
```

---

# Phase 3B - Application Ports and Service Boundary

## Status

```text
COMPLETE
```

Phase 3B will implement the minimal application boundary required by later ROS
2 adapter and MCP phases.

The purpose of Phase 3B is not to implement ROS 2 functionality.

Its purpose is to define what semantic perception operations the application
needs from external adapters.

## Phase 3B Verification

Phase 3B is complete because:

- PerceptionPort application contract is implemented
- PerceptionService delegation boundary is defined
- Vendor-neutral application layer is established
- No ROS/rclpy/tf2/MCP/hardware/vendor implementation was introduced
- 14 tests passed (including new test_application_service.py)
- compileall succeeded

The implementation defines the minimal application-facing contracts required by later ROS 2 adapter phases while maintaining the read-only, bounded, vendor-neutral architecture.

## Intended Direction

The architectural dependency direction remains:

```text
                  MCP Adapter
                      |
                      v
              PerceptionService
                      |
          +-----------+-----------+
          |                       |
          v                       v
    Domain Models          Application Ports
                                  ^
                                  |
                                  |
                         ROS 2 Jazzy Adapter
```

Application code may depend on domain abstractions.

ROS adapters may depend on application ports and domain models.

Domain code must not depend on application, ROS, or MCP layers.

---

## Phase 3B Expected Responsibilities

Phase 3B is expected to define the minimal application-facing contracts for
later semantic operations such as:

- sensor discovery
- stream discovery
- semantic metadata inspection
- camera metadata access
- depth metadata access
- point-cloud metadata access
- laser-scan metadata access
- frame relationship queries
- freshness evidence
- rate evidence
- health evidence
- bounded sample requests

Exact interfaces and method signatures must be reviewed before implementation.

Phase 3B must not prematurely encode ROS topic APIs into the application
contract.

---

## Phase 3B Must Not Implement

Phase 3B must not implement:

- `rclpy` subscriptions
- ROS executors
- ROS message parsing
- `tf2` buffers
- RealSense APIs
- RPLIDAR APIs
- hardware communication
- MCP tools
- MCP resources
- MCP prompts
- arbitrary ROS access
- device configuration
- actuation
- full-rate streaming

Those responsibilities belong to later roadmap phases.

---

# Phase 3 Completion

Phase 3 is not complete yet.

Current status:

```text
Phase 3A - Domain models                         COMPLETE
Phase 3B - Application ports and service boundary NEXT
Phase 3 overall                                  IN PROGRESS
```

Phase 3 will become **COMPLETE** only after Phase 3B has been:

- explicitly scoped
- implemented
- tested
- reviewed against the architecture
- documented

The next development step is therefore:

```text
Phase 3B - Application ports and service boundary
```
