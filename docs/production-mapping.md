# 原型到生产环境映射

## 区块链与智能合约

原型使用 `ConsortiumLedger` 模拟长安链账本、TBFT 出块和事件上链。生产环境替换为：

- ChainMaker 多组织链。
- TBFT 共识。
- Rust/WASM 或 Solidity/EVM 合约。
- 隐私计算网关调度 TEE 合约。

建议合约拆分：

- `IdentityAccessContract`：DID 文档、VC 状态、准入策略。
- `IndustrialAssetNftContract`：资产元数据、NFT 铸造、转移、授权。
- `TeeAttestationContract`：TEE quote、measurement、trust root 和验证结果。
- `AuditLogContract`：模型推理、训练步骤、组件调用日志。
- `SettlementContract`：结果验签、权限分发、NFT 控制权转移。

## 国密与 HSM

原型中的 `crypto.py` 仅提供接口形态：

- `sm3_digest`
- `sm4_encrypt` / `sm4_decrypt`
- `HsmKeyManager.sign` / `verify`

生产环境必须替换为经认证的商用密码设备和真实国密算法：

- SM2：身份鉴权、数字签名、资产上链签名。
- SM3：模型文件、数据集、TEE 日志摘要。
- SM4：大规模工业数据集传输和落盘加密。
- HSM：主密钥、用户秘密值密钥对、TEE 私钥的全生命周期管理。

## TEE 与隐私计算

原型中的 `TeeEnclave` 模拟了远程证明和密文注入。生产环境可选择：

- Intel SGX。
- 飞腾 TrustZone。
- SecretFlow 的 TEE/MPC 抽象层。
- ChainMaker 隐私计算网关。

落地时需要补齐：

- DCAP 或厂商证明服务。
- Enclave 镜像 measurement 白名单。
- Enclave 内密钥派生和安全擦除。
- 训练任务容器镜像签名。

## 工业边缘接入

生产接入建议：

- MQTT：质检图像、传感器状态、边缘事件流。
- OPC-UA：PLC、SCADA、MES 工艺数据。
- 边缘网关：完成数据清洗、SM4 加密、SM3 摘要、链上锚定。

## AI 推理与训练

原型使用简单阈值推理模拟工业视觉缺陷检测。生产环境可替换为：

- PyTorch。
- YOLO / ResNet / ViT 变体。
- TEE 内模型加载和增量训练。
- 模型输出报告签名与可解释日志。

## 推荐实施里程碑

1. 本地原型跑通端到端流程。
2. 对接真实 IPFS 或对象存储网关。
3. 替换真实国密 SDK 与 HSM。
4. 上长安链测试网，部署 DID、NFT、TEE 审计合约。
5. 接入单个 TEE 节点，完成远程证明。
6. 接入 MQTT/OPC-UA 边缘数据源。
7. 引入 SecretFlow 编排复杂联合训练任务。
8. 做审计报告、权限分发和商业结算闭环。

