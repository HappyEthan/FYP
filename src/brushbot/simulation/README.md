# brushbot.simulation

仿真、触觉模型和机器人模型资产，使用 MuJoCo/NumPy；不属于真机采集链。

- `sim_loop.py`：闭环仿真 harness、V0 噪声回放、对象模型和评价指标。
- `tactile/`：触角磁学、接触仿真、可分离性研究和写字触觉合成。
- `assets/elfin5/`：Elfin5 URDF、网格和来源说明；当前没有运行路径依赖它。

合成磁信号和仿真结果只能表示模型预测，不能用于替代装配态实测标定或真机性能结论。
