# Hypertension Multi-Drug Combination Analysis | 高血压多药组合分析

<div align="center">

**Clinical Research Project | 临床研究项目**

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Research](https://img.shields.io/badge/Research-Cardiology%20%26%20TCM-green.svg)]()

**Author | 作者**: YichuanAlex (Zixi Jiang)  
**Email | 邮箱**: jiangzixi1527435659@gmail.com  
**Last Updated | 最后更新**: 2026-03-24

</div>

---

## Overview | 项目概述

**English:**  
This clinical research project evaluates the efficacy and safety of multi-drug combination therapies for hypertension, integrating traditional Chinese medicine (TCM) with conventional antihypertensive medications. The study focuses on blood pressure control, left ventricular remodeling, RAAS indicators, and TCM syndrome scores.

**中文:**  
本临床研究项目评估多药组合疗法治疗高血压的疗效和安全性，整合中医药与传统降压药物。研究聚焦于血压控制、左心室重塑、RAAS 指标和中医证候积分。

---

## Research Objectives | 研究目标

**English:**
1. Evaluate blood pressure reduction efficacy of combination therapies
2. Assess improvements in left ventricular structure indicators
3. Analyze changes in RAAS-related biomarkers (PRA, ALD, ADRR)
4. Examine TCM syndrome score improvements
5. Monitor safety indicators (liver and kidney function)

**中文:**
1. 评估组合疗法的降压疗效
2. 评估左心室结构指标的改善
3. 分析 RAAS 相关生物标志物的变化（PRA、ALD、ADRR）
4. 调查中医证候积分改善
5. 监测安全性指标（肝肾功能）

---

## Methodology | 研究方法

**English:**
- **Study Design**: Randomized controlled trial
- **Participants**: 62 patients with hypertension and left ventricular remodeling (phlegm-dampness syndrome)
- **Groups**: Treatment group (n=31) vs. Control group (n=31)
- **Intervention**: Conventional antihypertensives + Yuxia Capsule (TCM)
- **Duration**: 12 weeks
- **Outcomes**: Blood pressure, LVMI, IVST, LVPWT, LVEDD, RAAS indicators, TCM scores

**中文:**
- **研究设计**: 随机对照试验
- **参与者**: 62 名高血压伴左心室重塑患者（痰湿内盛证）
- **分组**: 治疗组（n=31）vs. 对照组（n=31）
- **干预**: 常规降压药 + 玉夏胶囊
- **疗程**: 12 周
- **结局**: 血压、LVMI、IVST、LVPWT、LVEDD、RAAS 指标、中医积分

---

## Project Structure | 项目结构

```
高血压多药组合分析/
│
├── 大论文课题数据收集.xlsx                # Data collection | 数据收集
├── 大论文课题数据收集_清洗.csv            # Cleaned data | 清洗后数据
│
├── 表 1-表 9*.xlsx                        # Result tables | 结果表
│   ├── 表 1 两组患者基本情况比较.xlsx     # Baseline characteristics | 基线特征
│   ├── 表 2 两组患者治疗前后血压值比较.xlsx # Blood pressure | 血压
│   ├── 表 7 两组患者治疗前后左心重塑指标比较.xlsx # LV remodeling | 左心重塑
│   ├── 表 8 两组患者治疗前后 RASS 相关指标比较.xlsx # RAAS indicators | RAAS 指标
│   └── ... (other tables)
│
├── qa/outputs/                            # QA analysis outputs | QA 分析输出
│   ├── QA_基线比较_*.xlsx                 # Baseline comparison | 基线比较
│   ├── QA_组内比较_*.xlsx                 # Within-group comparison | 组内比较
│   ├── QA_组间下降幅度比较_*.xlsx         # Between-group comparison | 组间比较
│   └── *_prepost_bar.png                  # Before-after plots | 前后对比图
│
├── 论文大纲.md                            # Thesis outline | 论文大纲
├── 总结性文档.md                          # Summary document | 总结文档
│
└── *.pdf                                  # Reference papers | 参考文献
```

---

## Key Findings | 主要发现

**English:**
1. Combination therapy achieves superior blood pressure reduction
2. Significant improvements in left ventricular structure indicators
3. RAAS indicators show favorable trends
4. TCM syndrome scores significantly improved
5. No adverse effects on liver and kidney function

**中文:**
1. 组合疗法实现更优的血压降低
2. 左心室结构指标显著改善
3. RAAS 指标显示有利趋势
4. 中医证候积分显著改善
5. 对肝肾功能无不良影响

---

## Installation and Usage | 安装与使用

**English:**
```bash
# Install dependencies
pip install pandas numpy matplotlib seaborn statsmodels openpyxl

# Run analysis
python simulate_dataset.py
python generate_tables.py
```

**中文:**
```bash
# 安装依赖
pip install pandas numpy matplotlib seaborn statsmodels openpyxl

# 运行分析
python simulate_dataset.py
python generate_tables.py
```

---

## License | 许可证

**English:**
MIT License

**中文:**
MIT 许可证

---

## Contact | 联系方式

**English:**
- **Author**: Zixi Jiang
- **Email**: jiangzixi1527435659@gmail.com
- **GitHub**: https://github.com/YichuanAlex

**中文:**
- **作者**: 姜子溪
- **邮箱**: jiangzixi1527435659@gmail.com
- **GitHub**: https://github.com/YichuanAlex

---

## Keywords | 关键词

**English:**  
Hypertension, Combination Therapy, Traditional Chinese Medicine, Left Ventricular Remodeling, RAAS, Blood Pressure Control, Clinical Trial

**中文:**  
高血压、联合治疗、中医药、左心室重塑、RAAS、血压控制、临床试验

---

<div align="center">

**Thank you for your interest in this research!**  
**感谢您对本研究的关注!**

⭐ **If you find this project helpful, please give it a star!**  
**如果您觉得本项目有帮助，请给个星星!**

</div>
