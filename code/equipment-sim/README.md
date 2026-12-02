# EquipmentSim + ATE Lab · V4
Single evolving C++17 project; [lab servers](../lab/README.md) are provided. [GUI quickstart](../../08-设备与问题排查/VSCode图形调试.md) opens root project.
- W02–03: implement state machine and device SDK in src/, interface in include/, tests/.
- W04: add actual TCP transport and exception paths; W05: minimal HSMS decode, GEM business adapter.
- W06: separate ATE app, shared transport and diagnosis; W07/08: Recipe/Job, Linux interface, optional board deployment.
- W09: release candidate, evidence and demo; W12: freeze after verification.
Suggested tags AFTER passing real acceptance: v0.2-fsm, v0.4-comm, v0.5-gem, v0.6-scpi, v0.8-integration, v0.9-rc, v1.0. No tags created in advance.
Root CMake builds equipment_app and ate_app, both currently scaffolds only. CTest/GTest smoke tests do not certify implementation. Weekly folders retain links and standalone practice; do not duplicate main project.
