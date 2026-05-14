# 工业 AI 可信协同链总体架构

## 目标

本项目面向链主企业、工业软件/AI 技术供应商和第三方审计机构，构建一套“资产可信确权、数据可用不可见、算法可信不外泄、过程可审计、结果可结算”的协同基础设施。

## 一、基础设施与可信身份准入

底层链网采用联盟链架构，生产环境推荐长安链 ChainMaker，使用 TBFT 共识，由链主企业、核心技术供应商、审计机构共同作为共识节点。

身份准入采用 DID + VC：

- 每个参与方注册 DID 文档，绑定 SM2 公钥和组织角色。
- 审计/根机构签发 VC，声明角色、权限、有效期。
- 节点接入、合约调用、TEE 注入前均校验 VC。
- 密钥生成、冻结、解冻、撤销通过 HSM 接口完成。

## 二、工业软件与 AI 资产链上确权

工业资产包括 AI 视觉模型、控制算法包、CAD/工艺图纸、高价值数据集、软件组件等。

确权流程：

1. 原始资产加密并提交到 IPFS 或企业分布式存储网关。
2. 网关返回 CID，系统计算 SM3 摘要。
3. 资产元数据使用 JSON Schema 表达，字段包括名称、类别、创建者 DID、CID、文件哈希、许可策略等。
4. 智能合约铸造 NFT，建立链上唯一权属映射。

元数据设计参考 IEEE P3229 与 IEEE P3220 的资产边界表达思想，当前仓库使用 `schema_version=ieee-p3220/p3229-inspired-v1` 作为原型标识。

## 三、TEE 隐私计算沙箱部署与加密注入

TEE 节点上线前执行远程证明：

- 校验硬件信任根。
- 校验运行时 measurement。
- 将 quote、measurement、验证状态上链存证。

双向加密注入：

- 数据方将工厂生产数据、图纸摘要、质检样本加密注入 Enclave。
- 算法方将已确权 AI 模型加密注入 Enclave。
- 主机系统只能看到密文与审计摘要，不能读取明文。

## 四、链下协同计算与链上存证审计

TEE 内部完成模型推理、联合训练或参数更新。关键步骤同步上链：

- 输入注入摘要。
- 执行步骤日志。
- 推理决策摘要。
- 结果哈希和 TEE 签名。

这条证据链可供审计机构复核模型行为、资产使用边界和结算触发条件。

## 五、结果输出与智能合约自动化结算

计算完成后，TEE 销毁明文，仅输出结果报告或更新后的模型参数，并使用 TEE 内部 SM2 私钥签名。

链上结算合约负责：

- 验证 TEE 签名。
- 授予链主企业结果访问权限。
- 按预设规则转移升级模型 NFT 控制权。
- 记录结算交易与审计凭据。

## 原型模块对应关系

| 阶段 | 模块 |
| --- | --- |
| DID/VC 准入 | `industrial_trust_chain.identity` |
| HSM/国密接口 | `industrial_trust_chain.crypto` |
| 联盟链账本 | `industrial_trust_chain.ledger` |
| IPFS 映射 | `industrial_trust_chain.storage` |
| NFT 确权 | `industrial_trust_chain.assets` |
| TEE 计算 | `industrial_trust_chain.tee` |
| 自动结算 | `industrial_trust_chain.settlement` |
| 端到端编排 | `industrial_trust_chain.workflow` |

