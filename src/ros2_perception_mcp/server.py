"""Composition root and stdio entry point."""

from mcp.server import MCPServer

from ros2_perception_mcp import __version__
from ros2_perception_mcp.config import load_settings
from ros2_perception_mcp.mcp.instructions import SERVER_INSTRUCTIONS

SERVER_NAME = "ros2-perception-mcp"


def create_server() -> MCPServer:
    """Create an empty foundation server without constructing ROS resources."""
    load_settings()
    return MCPServer(
        SERVER_NAME,
        instructions=SERVER_INSTRUCTIONS,
        version=__version__,
    )


def main() -> None:
    """Run the MCP server over stdio."""
    create_server().run(transport="stdio")


if __name__ == "__main__":
    main()
