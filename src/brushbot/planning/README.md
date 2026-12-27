# brushbot.planning

笔画计划、几何与模板。除书法渲染外，这里的核心契约不依赖 GUI 或机器人 I/O。

- `target_strokeplan.py`：当前 V3 目标计划，只含目标字段。
- `strokeplan.py`：V2 兼容契约；历史实验和兼容测试仍在使用。
- `strokeplan_compile.py`：离线 V3 编译。
- `feedforward.py`：测量得到的前馈表的校验、查询和执行门禁。
- `image_geometry.py`、`vector_paths.py`：共享图像和 SVG 几何原语。
- `character_xy/`：整字图像几何，不推断笔画顺序。
- `stroke_templates/`：带版本和相位信息的笔画/字形模板、教学资源和报告。
- `xy_comparison/`：固定参考系下的 XY 比较与参考图像。
- `calligraphy/`：字形中线、笔序转换和墨迹渲染。
