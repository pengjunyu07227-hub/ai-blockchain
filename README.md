# 工业 AI 可信协同链项目

这是一个围绕“区块链 + DID/VC + 工业软件 NFT 确权 + TEE 隐私计算 + 链上审计结算”的完整项目骨架。当前仓库提供可运行的本地原型，模拟长安链、国密、IPFS、TEE 和智能合约的关键业务闭环，便于后续替换为生产级组件。

## 项目覆盖范围

- 基础设施与身份准入：DID 注册、VC 签发、节点准入校验。
- 工业资产确权：AI 模型、算法包、数据集的元数据标准化、哈希映射与 NFT 铸造。
- TEE 隐私计算：远程证明、双向加密注入、隔离执行、结果签名。
- 链上审计：执行状态、推理日志、交互记录上链存证。
- 自动化结算：智能合约式权限分发、模型 NFT 控制权转移、结果验签。

## 快速运行

最简单的运行方式：

```bash
cd /Volumes/MCQUEST/ai+blockchain
sh run_demo.sh
```

或者使用 Python 模块方式：

```bash
python3 -m industrial_trust_chain.main
```

如果未安装为包，可直接指定源码路径：

```bash
PYTHONPATH=src python3 -m industrial_trust_chain.main
```

运行后会在控制台输出一条完整业务流水线，并在本地生成内容寻址存储目录 `.local_ipfs/`。

也可以启动零依赖 HTTP API：

```bash
cd /Volumes/MCQUEST/ai+blockchain
sh run_api.sh
```

启动后浏览器打开：

```text
http://127.0.0.1:8080/
```

或者：

```bash
PYTHONPATH=src python3 -m industrial_trust_chain.api
```

接口：

- `GET /`：工业 AI 可信协同链可视化控制台。
- `GET /health`：服务健康检查。
- `GET /demo`：触发 DID 准入、NFT 确权、TEE 审计和结算的完整演示流程。

## 目录结构

```text
src/industrial_trust_chain/
  crypto.py          # 国密/HSM 接口抽象与演示实现
  identity.py        # DID 与 VC 准入
  storage.py         # 本地 IPFS 风格内容寻址存储
  ledger.py          # 联盟链账本与合约事件模拟
  assets.py          # 工业 AI 资产元数据与 NFT 铸造
  tee.py             # TEE 远程证明、加密注入与隔离计算
  settlement.py      # 链上验证与自动化结算
  workflow.py        # 五阶段端到端编排
  main.py            # CLI 入口
  api.py             # HTTP API 入口
web/
  index.html         # 可视化控制台
  styles.css         # 页面样式
  app.js             # 前端数据渲染
contracts/chainmaker/
  asset_nft_contract.rs      # 长安链 Rust/WASM 合约示意
  tee_audit_contract.sol     # EVM 合约示意
docs/
  architecture.md            # 总体架构与阶段设计
  production-mapping.md      # 原型到生产组件映射
config/
  project.example.yaml       # 部署参数示例
```

## 生产替换建议

本原型中的密码学、链和 TEE 均为接口级模拟，不能直接用于生产加密安全。生产落地时建议：

- 区块链替换为长安链 ChainMaker，使用 TBFT 共识和隐私计算网关。
- 密码学替换为真实国密库、商密 HSM、SM2/SM3/SM4 与证书体系。
- 存储替换为 IPFS 集群或企业级分布式对象存储网关。
- TEE 替换为 Intel SGX、飞腾 TrustZone 或 SecretFlow TEE 后端。
- 工业数据接入替换为 MQTT / OPC-UA 网关与边缘侧加密采集代理。

## 验证

```bash
PYTHONPATH=src python3 -m unittest discover -s tests
```
