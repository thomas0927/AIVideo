# aivideo skill 拆分与四库 jsonl 迁移清单（2026-12-13，P2）

原文：custom-skills 与仓库 skills/ 两份 `aivideo-happiness-mode/SKILL.md`，33,091 字节（wc -m 按字节计）/ 27,571 字符 / 77 行，sha256 前 12 位 a1da288ef22d。审计建议 1 主+3 子与「每份 ≤5,000 字节 + 原文逐字迁移」算术冲突（4×5,000=20,000 < 33,091），故扩为 1 主+8 子；口径一条未改，新增文字仅主 skill 路由/优先级/硬门索引与各子 skill 头部指针。切分脚本逐行校验：每个非空原文行逐字出现在输出中，长行（原第 16、17、36 行）在句界切分、拼接还原原文。

## 迁移对照（原节/行 → 新位置）

| 原文 | 新位置 |
|---|---|
| 标题、Purpose、Source of truth、Output Contract | 主 aivideo-happiness-mode（+新增路由/事实源优先级/硬门索引） |
| Workflow 第 2 步幸福侧、第 3 步幸福侧、第 4 步、AI 搜索逻辑 | aivideo-happiness-structure |
| Workflow 第 2 步人物侧、第 3 步人物侧+性别硬门、预防性编译 v5、声音/服装锁 v6 | aivideo-person-mode |
| Workflow 第 1、6、7、8、9 步 | aivideo-production-qc |
| Workflow 第 5 步、人体结构门、服装-部位与效果证据 v3 | aivideo-visual-gate |
| 物理视觉规律清单、物料行为细则 | aivideo-physics-material |
| Outsourced generation 全节（接口/六段/续接/限制/工具登记）、节点图工作流前半 | aivideo-node-outsourcing |
| 节点图关键帧一致性后半、探针后管线 v2、手部加密帧检、背景音 v4、判定校准 | aivideo-probe-hand-qc |
| Operating Rules、Available connectors | aivideo-iron-rules |

每份字数（wc -m 字节）：主 4,994；happiness-structure 4,099；person-mode 4,047；production-qc 4,658；visual-gate 4,740；physics-material 4,827；node-outsourcing 4,898；probe-hand-qc 4,968；iron-rules 2,140。custom-skills 与仓库 skills/ 两份逐文件 diff 一致（脚本同步，禁手工双写）。

## 四库 jsonl（library/data/，原 .md 保留不删）

抽取脚本 `library/extract_jsonl.py`（可重跑）；召回 `library/query.py --place/--type/--grade/--person/--date/--grep` 只输出命中行，无条件拒绝整读。每行含 type/text/source/date/used_dates 与逐字 raw 原文；按库另有 place/section/scope/verified_date（history）、grade/grade_full/verify_source（quotes）、fact_base（golden）、birth/death/person（memo）。

| 库 | .md 条目 | jsonl 行 | 对照 |
|---|---|---|---|
| history-facts | 表格数据行 72（94 行含 11 表头+11 分隔）+ 注 10 | 82 | 72 history-fact + 10 history-note |
| quotes | H2 出处卡 9 | 9 | 原话 8 + 引用格言 1；4 卡原文无「出处」字段（信息在分级/核实源，raw 保留，source 留空） |
| golden-lines | 条目 10（另 1 为 HTML 注释模板，不抽） | 10 | 逐条对应 |
| memo-days | 表格 13 人 + 维护规则 2 | 15 | 13 memo-day + 2 memo-rule |
| regions-guangdong | 12 地种子 40 条 + 使用纪律 3 + 地点池段 1 | 44 | 40 region-seed + 3 region-rule + 1 region-pool |

注意：history-facts 末尾湛江红树林 4 行无独立 H2 节头，紧跟汕头节之后，jsonl section 按原文位置记为汕头节——回存时建议先给湛江补节头再重抽。jsonl 是召回镜像不是新事实源：.md 回存后必须重跑 extract_jsonl.py，否则两边漂移。

## 去重清单与唯一事实源建议（只建议，未改宪法/brief 正文）

同一口径现存四处复述：宪法、agent_brief、skill（本次迁移原文保留）、cron content-studio-daily 任务体。重复项：双模式结构公式、遗憾门、性别硬门、AI 搜索逻辑、画面常识门、人体结构门、物理视觉规律、节点图工作流、物料行为、手部加密帧检、字数/时长带、四库清单、发布纪律。建议唯一源分工：内容口径=宪法当日模式专章；执行契约与 job 字段=agent_brief；锁定参数=scripts/production.py；机械硬门=scripts/caps.py（报错即指引）；skill=路由索引+操作要点（后续修订时把复述段改为指针，不在本次逐字迁移中删）；cron=只留调度与流程骨架+指针（改 cron 须用户点头，本次未动）；四库=.md 为生产源、jsonl 为召回镜像。主 skill 已写明此优先级指针。

## 引用检查

- cron content-studio-daily 任务体：不引用 skill 名/节名，直读宪法、agent_brief、四库 .md——拆分不影响其运行；但它也不会自动改用 jsonl 召回，是否改任务体等用户定。
- agent_brief/宪法：不引用 skill 节名（grep 无 aivideo-happiness-mode 命中）；其内部节名（画面常识门、节点图工作流等）在 skill 子文件与主 skill 锚点索引中保留原名。
- scripts/caps.py 等代码：不引用 skill 文件，仅注释提及节点图口径；pipeline.sh 与 scripts 不读 library/（grep 无命中），四库 .md 由 agent 按 brief/cron 读取，故 .md 必须保留。
- 仓库内引用 skill 路径的仅 CHANGELOG.md（历史记录，不改）。
- 复用：tiktok pipeline/assetlib/query.py 是资产台账查询（index.json 槽位匹配），pipeline/jsonl_query.py 不存在，故新写 library/query.py（约 30 行）；参数与硬门继续引用 production.py/caps.py，未重复造。
