# Frozen experiment plan fixtures

These five self-contained plan directories were copied unchanged from
`runs/brush2/plans/` in the historical `ethan` branch (commit `da2f686`):

- `ry15_rz0_suite_60_200_v1/`
- `12_中字朝负Y_正X为右/`
- `feedforward_calibration_handoff_v2/`
- `08_短平台160到240回160_P与PI/`
- `10_中字原地进笔_快速转场/`

They are test inputs: several control, identification and validation tests
read their settings, calibration data and StrokePlan samples. The integration
branch does not track `runs/`; complete experiment records and all remaining
plan directories stay in the `ethan` history. Add new run outputs outside this
directory rather than extending these fixtures.
