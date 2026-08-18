# Phase 1 - Project Foundation

## Goal and result

Establish an independent uv-managed Python package with a minimal MCP stdio
entry point, typed configuration foundation, intended package boundaries, and
project documentation. No ROS or sensor behavior is implemented.

The package uses a `src/` layout, Python 3.12+, MCP Python SDK 2.x, `uv_build`,
and the `ros2-perception-mcp` command. `create_server()` loads configuration and
creates an empty `MCPServer`; ROS is not imported or started.

## Structure

```text
src/ros2_perception_mcp/
  application/       future use cases and ports
  config/            typed settings and packaged defaults
  domain/            future vendor-neutral perception values
  mcp/               protocol-facing instructions and registration
  profiles/          future declarative sensor profiles
  ros/jazzy/         future ROS 2 Jazzy implementation
  safety/            future deterministic bounds
  server.py          composition root and stdio entry point
docs/
```

Empty architectural packages are intentional boundary markers, not placeholder
implementations.

## Configuration

The packaged TOML declares `ros2_jazzy` as the future backend, `stdio` as the
only transport, and conservative future limits for samples, snapshot bytes,
freshness, and operation timeout. An alternate file can be selected with
`ROS2_PERCEPTION_MCP_CONFIG`. Settings are validated without importing ROS.

## Validation

```bash
uv sync --locked
uv run python -m compileall -q src
uv run python -c "from ros2_perception_mcp.server import create_server; create_server()"
```

No tests are introduced because syntax, import, configuration, and construction
checks cover the implemented behavior without inventing a broad suite.

## Deferred

There are no domain models, ports, application service, ROS adapter, MCP
capabilities, sensor subscriptions, hardware integrations, or HTTP transport.

## Next phase

[Phase 2](README_PHASE_2.md) fixes the architecture and semantic boundary before
feature implementation.
