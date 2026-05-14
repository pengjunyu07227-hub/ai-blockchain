const stages = [
  ["基础设施与身份准入", "DID 注册、VC 签发、联盟链节点准入"],
  ["工业资产链上确权", "模型文件加密存储，CID 与元数据铸造成 NFT"],
  ["TEE 部署与注入", "远程证明通过后，数据与算法密文进入飞地"],
  ["链下计算与链上审计", "隔离推理训练，关键日志锚定到账本"],
  ["输出与自动结算", "TEE 签名验真，权限分发和 NFT 控制权转移"],
];

const roleLabels = {
  CHAIN_OWNER: "链主企业",
  ALGORITHM_VENDOR: "算法供应商",
  AUDITOR: "审计机构",
};

const $ = (id) => document.getElementById(id);

function short(value, left = 12, right = 8) {
  if (!value) return "--";
  const text = String(value);
  return text.length > left + right + 3 ? `${text.slice(0, left)}...${text.slice(-right)}` : text;
}

function setText(id, value) {
  $(id).textContent = value ?? "--";
}

function renderStages() {
  $("stageRail").innerHTML = stages
    .map(([title, body], index) => `<article class="stage"><b>${index + 1}. ${title}</b><small>${body}</small></article>`)
    .join("");
}

function renderParticipants(data) {
  const credentials = Object.values(data.credentials);
  $("participants").innerHTML = Object.values(data.participants)
    .map((party) => {
      const vc = credentials.find((item) => item.subject === party.did);
      return `
        <article class="party">
          <div class="party-row">
            <strong>${party.name}</strong>
            <span class="role">${roleLabels[party.role] || party.role}</span>
          </div>
          <div class="mono">${party.did}</div>
          <small>VC：${vc ? `${vc.credential_id} / ${vc.status}` : "审计凭证已签发"}</small>
        </article>
      `;
    })
    .join("");
}

function summarizeEvent(event) {
  const payload = event.payload || {};
  if (payload.subject_name) return `${payload.subject_name} 注册 ${payload.role} 身份`;
  if (payload.claims) return `${payload.subject} 获得 ${payload.claims.role} 凭证`;
  if (payload.token_id) return `资产 ${payload.token_id} 权属/状态更新`;
  if (payload.step) return `${payload.tee_id} 执行 ${payload.step}`;
  if (payload.result_hash) return `结果哈希 ${short(payload.result_hash)} 已锚定`;
  if (payload.measurement) return `TEE measurement ${short(payload.measurement)} 验证 ${payload.verified ? "通过" : "失败"}`;
  return JSON.stringify(payload).slice(0, 120);
}

function renderTimeline(events) {
  $("timeline").innerHTML = events
    .map(
      (event) => `
        <article class="event">
          <span class="event-type">${event.type}</span>
          <span class="event-summary">${summarizeEvent(event)}</span>
          <span class="event-id">${short(event.tx_id, 10, 6)}</span>
        </article>
      `
    )
    .join("");
}

function render(data) {
  setText("ledgerHeight", data.ledger_height);
  setText("eventCount", data.audit_event_count);
  setText("consensus", `${data.network.framework} / ${data.consensus}`);
  setText("attestation", data.tee.attestation_verified ? "已验证" : "未通过");
  setText("teeHardware", data.tee.hardware);
  setText("decision", data.tee.decision);
  setText("defectCount", `${data.tee.defect_count} 个缺陷样本`);

  const statusPill = $("statusPill");
  statusPill.textContent = "演示流程已完成";
  statusPill.className = "status-pill ok";

  const integrityBadge = $("integrityBadge");
  integrityBadge.textContent = data.ledger_integrity ? "账本哈希链完整" : "账本完整性异常";
  integrityBadge.className = data.ledger_integrity ? "ok" : "";

  renderParticipants(data);

  setText("tokenId", data.asset_nft.token_id);
  setText("assetName", data.asset_nft.metadata.name);
  setText("assetCid", data.asset_nft.cid);
  setText("metadataHash", data.asset_nft.metadata_hash);
  setText("assetOwner", data.asset_nft.owner_after_settlement);

  setText("teeId", data.tee.tee_id);
  setText("measurement", data.tee.measurement);
  setText("resultHash", data.tee.result_hash);
  const confidence = Math.round((data.tee.confidence || 0) * 100);
  $("confidenceRing").style.background = `conic-gradient(var(--green) ${confidence * 3.6}deg, #e7edf4 0deg)`;
  $("confidenceRing").querySelector("span").textContent = `${confidence}%`;

  setText("accessGranted", data.settlement.result_access_granted_to);
  setText("settlementTx", data.settlement.tx_id);
  renderTimeline(data.audit_events);
}

async function loadDemo() {
  const button = $("refreshButton");
  button.disabled = true;
  $("statusPill").textContent = "正在运行演示";
  $("statusPill").className = "status-pill";
  try {
    const response = await fetch("/demo", { cache: "no-store" });
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    render(await response.json());
  } catch (error) {
    $("statusPill").textContent = `加载失败：${error.message}`;
    $("statusPill").className = "status-pill error";
  } finally {
    button.disabled = false;
  }
}

renderStages();
$("refreshButton").addEventListener("click", loadDemo);
loadDemo();

