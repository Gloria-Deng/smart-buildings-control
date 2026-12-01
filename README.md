# 智慧楼宇暖通空调时序控制与冷水复位系统（NeurIPS 2026 Smart Buildings）

**NeurIPS 2026 Smart Buildings Control Competition** 的独立工程方案。围绕大型商业楼宇真实暖通空调（HVAC）动力学仿真环境，在保障室内多温区舒适区间与能耗代价均衡的前提下部署闭环反馈控制器与官方在线推理服务端封装。

---

## 实验记录与状态说明

- **本地 `atlanta_2` 完整仿真评估（8,641 步）**：运行验证闭合控制回环 `mean reward = -0.0028`，多温区温度跟踪与风水复位策略稳定无震荡。
- **在线评测端接入现状**：已完成面向 `smart_buildings_inference_server` 的控制器包装与笔记本自动生成脚手架（`WaterResetPolicy` 基于 `PIDWaterResetPolicy` 完成温区跟踪、节能省煤器与比例再热及冷冻水温度复位闭环联动）。

---

## 控制链路设计

1. **五级协同 PID 水温复位架构（`src/policy.py`）**：
   - **PID 温控内环**：实时调节变风量末端箱与风门开度抑制房间热负荷扰动；
   - **最劣温区动态跟踪（Worst-Zone Tracking）**：捕捉偏离目标舒适应带最严重的末端区域并动态调整系统供风/供水需求；
   - **空气侧经济器（Economizer）与比例再热**：在室外干球温度适当时优先引入免费新风冷源，降低冷水机组压缩机功耗；
   - **冷冻水重置环路（Chilled-Water Reset）**：根据末端阀门全开度反馈逐步抬升冷水供水温度设定值，减少不必要机械制冷开销。
2. **标准化赛事提交脚手架（`src/make_submission_nb.py`）**：
   - 自动检测 Kaggle 输入目录挂载路径并一键生成可直接提交评估服务器的推理笔记本 `submission.ipynb`。

---

## 仓库结构

```text
smart-buildings-control/
├── src/
│   ├── policy.py              # 温区追踪 PID + 经济器 + 冷水复位推理入口封装
│   └── make_submission_nb.py  # 提交笔记本自动化生成脚本
├── requirements.txt
└── LICENSE
```

---

## 快速开始

```bash
pip install -r requirements.txt

# 生成标准推理提交笔记本
python src/make_submission_nb.py

# 启动推理服务封装（需官方评测模块与数据目录）
python src/policy.py
```
