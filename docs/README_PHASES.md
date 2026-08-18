# v0.1.0 Phase Roadmap

1. Project foundation — COMPLETE
2. Architecture and scope — COMPLETE
3. Domain models and application ports — IN PROGRESS
   - Phase 3A - Domain models — COMPLETE
   - Phase 3B - Application ports and service boundary — NEXT
4. ROS 2 Jazzy adapter foundation
5. Sensor discovery and inspection
6. Camera / Image / CameraInfo
7. Depth
8. PointCloud2
9. LaserScan
10. TF / Frames / Freshness / Rate / Health
11. MCP Tools / Resources / Prompts
12. Safety bounds and diagnostics
13. Focused software verification
14. Real-hardware verification — RealSense D435i
15. Real-hardware verification — RPLIDAR A2M8
16. Final audit, documentation and v0.1.0 release readiness

Phases 1 and 2 are complete.

Phase 3A is complete with the vendor-neutral domain models and focused domain
verification implemented. Phase 3B is the next implementation step and will add
the minimal application ports and application service boundary.

Phase 3 as a whole remains IN PROGRESS until Phase 3B is complete.

Each later phase requires explicit scope and must preserve the read-only,
bounded, vendor-neutral architecture.
