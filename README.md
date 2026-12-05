# 会员空间平台 · 品牌架构交付（S1-BRAND-012）

主品牌「会员空间平台」与旗下栏目、产品的品牌架构设计。全部内容为虚构示意：不含客户名称、不含真实品牌名、不含真实个人或企业数据。

## 交付物清单

| 文件 | 内容 |
|---|---|
| `deliverables/diagram.svg` / `deliverables/diagram.png` | 品牌架构图：1 个主品牌（L1）+ 6 个栏目（L2）+ 2 个产品（L3），共 9 节点，标注 owned_by / sub_of 关系与每栏目组合全称 |
| `deliverables/comparison.md` | 三种模式对比（单一主品牌 / 主品牌加描述性子名 / 独立子品牌，模式名逐字沿用订单原文）：每档优势、劣势、适用条件 + 推荐方案与理由 |
| `deliverables/naming_rules.md` | 每个栏目的命名方式与组合规则（平台名 + 栏目词根，如「平台名 + 学院」→「会员空间平台·学院」）+ 产品（L3）词根包含规则 |
| `data/manifest.json` | 机器可读 manifest：modes（3 条，含 pros/cons/applicable_conditions）+ nodes（9 条，字段 node_id/level/parent_id/name/role/naming_rule/relation_type） |

## 运行与测试方法

环境：Python 3.11+（验证脚本仅用标准库）。

```bash
# 1. 自动验收检查（5 道闸，全过 exit 0，末行输出 RESULT: PASS 3/9/6/100%）
python scripts/verify.py

# 2. 重新生成架构图（PNG 生成需要 Pillow：pip install pillow）
python scripts/make_diagram.py

# 3. 重新生成 manifest 后必须复跑 verify.py（数据与文档一致性兜底）
```

验证记录（真实运行命令、原始输出、环境版本）见 `evidence/verify_output.txt`。

## 数据与文档的一致性

- 所有名称、规则、层级关系的数据正源是 `data/manifest.json`；两份文档与架构图均由该数据核对。
- 架构图由 `scripts/make_diagram.py` 从 manifest 生成，非手工绘制，保证图与数据零漂移。

## 与其他工单的对接点

- 本单为纯设计交付，无运行时依赖，无外部接口依赖（依赖项=无，符合订单「可先用接口桩或 mock」的豁免前提）。
- 后续工单若要实现栏目/产品主数据表，可直接采用 `data/manifest.json` 的 `nodes` 字段结构（node_id/level/parent_id/name/role/naming_rule/relation_type）作为种子数据；表结构落库时按统一技术约定补 id(UUID)/org_id/site_id/created_at/created_by/updated_at/deleted_at。
- 命名规则的自动校验逻辑（`scripts/verify.py` GATE3/GATE4）可作为后续命名治理 CI 的参考实现。

## 修订边界

1 轮修订覆盖：模式对比、节点取舍与命名规则。范围外新增项另行计费。
