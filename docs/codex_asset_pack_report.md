04 种子包已导入本机 `qiju-postgres`，重复执行后数据一致。OpenJDK 17 下的 **6 项后端测试全部通过**。

图谱标题写的是 60 套，但正文逐行列出 **64 个独立资产 code**，另有 1 个共用底座。本次按正文完整入库，测试也按 64 件断言。图谱未逐项注明流派的条目，沿用已有种子标签或按工艺、地域补充归类。

- **数据**：64 件资产均已补齐器物介绍、工艺说明和第一人称旁白。录入 12 套可拆解标本、60 个构件节点，其中 5 套设为闯关解锁。更新 5 套朝代样板，新增社区岛 5–8 和 25 个图谱节点、30 条关系。[04 种子包](/Users/zhouwei5/Documents/ChatGpt-MacPro/3D/deploy/sql/init/04_massive_asset_and_archipelago_pack.sql)
- **后端**：门冲、逆光、过道和夜灯诊断已覆盖新增资产。壁挂件、案头清供和水墨圆毯不触发地面碰撞报警。文创路由优先识别三星堆神树、青花音箱、斗拱猫爬架、点茶和博山炉等具体关键词。[空间规则](/Users/zhouwei5/Documents/ChatGpt-MacPro/3D/backend/src/main/java/com/qiju/service/SpatialRuleAnalyzer.java) · [文创路由](/Users/zhouwei5/Documents/ChatGpt-MacPro/3D/backend/src/main/java/com/qiju/service/CulturalPlatformService.java)

本次验收覆盖数据库回读、场景坐标和后端行为。实际 GLB 节点、贴墙与台面承托效果仍待前端联调。