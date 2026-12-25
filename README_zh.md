<p align="right">
  <a href="README.md">
    <img src="https://img.shields.io/badge/Language-English-blue?style=for-the-badge" alt="Switch to English">
  </a>
</p>

# 智慧楼宇暖通空调时序控制与热平衡调度（NeurIPS 2026 Smart Buildings）

**NeurIPS 2026 Smart Buildings Control Competition** 的独立工程解决方案。针对多温区商业楼宇每 5 分钟下发风机转速、送风温差、静压、新风回风比、热水温度及末端风阀再热指令的闭环控制任务，从物理热力学第一性原理设计在线热平衡辨识与离散工况枚举调度控制器（`HeatBalanceDispatchPolicy`）。

---

## 核心成绩与泛化验证

| 策略版本 | 公开榜损失（越低越好） | 跨气候/楼宇对比验证 |
|---|---|---|
| **`policy_v2b`（Sub `59529558`, 2026-12-08）** | **0.00948** | 零保守裕度边界微调（`BASE_MARGIN = 0.0`），较 `v2` 进一步下降 0.5% |
| **`policy_v2`（Sub `59374750` / `59443956`）** | **0.00953** | 30 训练场景均值 **0.00669**；16 个气象留出场景均值 **0.00877** |
| **自建未知楼型 4 场景泛化验证** | — | 四套未见过建筑结构 8,640 步均值 **0.01590**，零崩坏，优于官方 PID 基线（0.0564） |

---

## 原创三层物理调度架构（`src/policy_v2b.py`、`src/policy_v2.py`）

1. **逐区在线热平衡辨识（`ZoneObserver`）**：
   - 在每个控制步根据物理房间热容、围护结构热耦合及内部人员发热估算实时更新单区热平衡模型，桥接观测一步延迟并精准预测下一时刻温度响应。
2. **逐空气处理机离散工况闭式寻优（`Dispatch`）**：
   - 将电耗与碳排折算为统一燃气等效瓦特权重（`ELECTRIC_WEIGHT = 1.9`）；枚举各 AHU 运行模式（关闭 / 不同静压与送风设定值及回风比组合），在闭式解析求解每区风门与末端再热阀最小代价后全局选择总成本最低控制点。
3. **人员占用衰减感知与舒适死区释放（`OccupancySense`）**：
   - 动态跟踪人数变化并归因至温度产生单人步进响应的温区，在无人空置期果断停机释放舒适惩罚窗口。
4. **自动化离线评估与隐私笔记本打包器（`src/evaluate_policy.py`、`src/package_submission.py`）**：
   - 支持无联网环境笔记本自动构建（`submission.parquet`）及多气候仿真基准批量回测。

---

## 仓库结构

```text
smart-buildings-control/
├── src/
│   ├── policy_v2b.py          # 0.00948 最佳热平衡离散调度控制器 (BASE_MARGIN=0.0)
│   ├── policy_v2.py           # 0.00953 在线热平衡辨识与 AHU 工况枚举基准版本
│   ├── policy.py              # PID + 最劣温区冷水复位参考封装
│   ├── evaluate_policy.py     # 多气候/多楼型闭环仿真并行评测脚手架
│   ├── package_submission.py  # 独立无依赖评估笔记本自动化打包器
│   └── make_submission_nb.py  # 基础推理笔记本生成器
├── requirements.txt
└── LICENSE
```

---

## 快速开始

```bash
pip install -r requirements.txt
python src/evaluate_policy.py --help
python src/package_submission.py src/policy_v2b.py HeatBalanceDispatchPolicy submission_pkg --owner local --slug sb-dispatch --title "Heat Balance Dispatch v2b"
```
