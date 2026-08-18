# ros2_perception_mcp

`ros2_perception_mcp` is a dedicated, read-only-first MCP server for bounded,
semantic inspection of ROS 2 perception systems. Version 0.1.0 targets Ubuntu
24.04, Python 3.12, ROS 2 Jazzy, MCP Python SDK 2.x, and stdio transport.

The repository currently contains **Phase 1 (project foundation)** and **Phase
2 (architecture and scope)** only. It intentionally exposes no perception
tools, resources, prompts, ROS subscriptions, or hardware integrations yet.

## Architecture

```text
MCP Client -> stdio MCP Server -> Semantic Perception Surface
           -> PerceptionService -> Domain Models + Safety / Bounds
           -> Application Ports -> RosPerceptionAdapter
           -> JazzyRosPerceptionAdapter -> ROS 2 Jazzy
           -> RealSense D435i / RPLIDAR A2M8 verification hardware
```

Everything above the ROS adapter remains vendor-neutral and independent of
ROS, MCP, RealSense, and SLAMTEC APIs. The D435i and A2M8 are future verification
devices, not public API dependencies.

## Boundaries

This server owns perception semantics: sensor and stream discovery, metadata,
freshness, rates, health, diagnostics, and explicitly bounded samples or
snapshots. It will not expose arbitrary ROS topic/service/action access,
parameter mutation, process or launch execution, shell commands, device
configuration, motor control, or robot movement. Full-rate image and point-cloud
streaming is explicitly out of scope.

Generic ROS access belongs in `ros2_mcp`; control semantics belong in
`ros2_control_mcp`; manipulator semantics belong in `ros2_manipulator_mcp`.

## Run the foundation server

```bash
uv sync
uv run ros2-perception-mcp
```

The process waits for MCP JSON-RPC on standard input and currently advertises no
capabilities. Set `ROS2_PERCEPTION_MCP_CONFIG` to select an alternate TOML file.

See [the phase roadmap](docs/README_PHASES.md), [Phase 1](docs/README_PHASE_1.md),
and [Phase 2](docs/README_PHASE_2.md).

## Version assumptions

The foundation was resolved and checked on 2026-08-17 with Python 3.12.3, uv
0.11.32, MCP Python SDK 2.0.0, ROS 2 Jazzy ros-base package 0.11.0, and Jazzy
`sensor_msgs` package 5.3.8. MCP is constrained to major version 2. ROS Python
packages remain system dependencies and are deliberately absent from
`pyproject.toml` until the adapter phase.

Authoritative design references are the MCP 2025-11-25 specification and
official Python SDK documentation, plus ROS 2 Jazzy `sensor_msgs` and `tf2`
documentation. Hardware-driver assumptions are deferred to integration phases.
