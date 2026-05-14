from __future__ import annotations

from pathlib import Path
from typing import Any

from .assets import AssetRegistry
from .crypto import HsmKeyManager, sm3_digest
from .identity import IdentityRegistry
from .ledger import ConsortiumLedger
from .settlement import SettlementContract
from .storage import LocalIpfsGateway
from .tee import TeeEnclave


def run_demo(ipfs_root: str | Path = ".local_ipfs") -> dict[str, Any]:
    ledger = ConsortiumLedger(consensus="TBFT")
    hsm = HsmKeyManager()
    root_key = hsm.generate_sm2_keypair("root-auditor")
    identities = IdentityRegistry(ledger, hsm, issuer_key_id=root_key.key_id)
    storage = LocalIpfsGateway(ipfs_root)
    assets = AssetRegistry(ledger)

    chain_owner = identities.register_party("链主企业A", "CHAIN_OWNER")
    algorithm_vendor = identities.register_party("视觉算法供应商B", "ALGORITHM_VENDOR")
    auditor = identities.register_party("第三方审计机构C", "AUDITOR")
    chain_owner_vc = identities.issue_vc(chain_owner.did, {"role": "CHAIN_OWNER", "permission": ["DATA_PROVIDER", "RESULT_ACCESS"]})
    vendor_vc = identities.issue_vc(algorithm_vendor.did, {"role": "ALGORITHM_VENDOR", "permission": ["MODEL_PROVIDER", "NFT_MINT"]})
    identities.issue_vc(auditor.did, {"role": "AUDITOR", "permission": ["ATTESTATION_REVIEW"]})

    if not identities.verify_access(chain_owner_vc.credential_id, "CHAIN_OWNER"):
        raise PermissionError("chain owner credential rejected")
    if not identities.verify_access(vendor_vc.credential_id, "ALGORITHM_VENDOR"):
        raise PermissionError("algorithm vendor credential rejected")

    model_payload = {
        "name": "YOLO-Defect-Vision-v1",
        "framework": "PyTorch",
        "parameters": {"defect_threshold": 0.72, "classes": ["scratch", "crack", "stain"]},
    }
    model_bytes = repr(model_payload).encode("utf-8")
    cid, file_hash = storage.add_bytes(model_bytes)
    nft = assets.mint(
        algorithm_vendor.did,
        {
            "schema_version": "ieee-p3220/p3229-inspired-v1",
            "name": model_payload["name"],
            "description": "工业视觉缺陷检测模型，用于 TEE 内联合训练和推理。",
            "category": "AI_MODEL",
            "creator_did": algorithm_vendor.did,
            "file_hash": file_hash,
            "cid": cid,
            "license": "authorized-computing-only",
        },
    )

    tee = TeeEnclave("tee-node-shanghai-01", "Intel SGX / 飞腾 TrustZone compatible", ledger, hsm)
    expected_measurement = sm3_digest(f"{tee.tee_id}:{tee.hardware}:privacy-runtime-v1".encode("utf-8"))
    attestation = tee.attest(expected_measurement)
    if not attestation.verified:
        raise PermissionError("TEE attestation failed")

    factory_data = {
        "data_owner": chain_owner.did,
        "dataset": "真实工厂A-产线3-质检批次202605",
        "quality_samples": [0.41, 0.83, 0.67, 0.91, 0.32, 0.75],
        "drawing_hash": sm3_digest(b"confidential-cad-drawing"),
    }
    encrypted_data = tee.encrypt_for_enclave(factory_data)
    encrypted_model = tee.encrypt_for_enclave(model_payload)
    tee_result = tee.run_private_job(encrypted_data, encrypted_model)

    settlement = SettlementContract(ledger, assets)
    receipt = settlement.settle(tee, tee_result, chain_owner.did, nft.token_id)

    return {
        "ledger_height": ledger.height,
        "ledger_integrity": ledger.verify_integrity(),
        "consensus": ledger.consensus,
        "network": {
            "framework": "ChainMaker-compatible prototype",
            "consensus": ledger.consensus,
            "node_count": 3,
            "privacy_runtime": "TEE confidential computing sandbox",
        },
        "participants": {
            "chain_owner": {"name": chain_owner.subject_name, "role": chain_owner.role, "did": chain_owner.did, "key_id": chain_owner.key_id},
            "algorithm_vendor": {
                "name": algorithm_vendor.subject_name,
                "role": algorithm_vendor.role,
                "did": algorithm_vendor.did,
                "key_id": algorithm_vendor.key_id,
            },
            "auditor": {"name": auditor.subject_name, "role": auditor.role, "did": auditor.did, "key_id": auditor.key_id},
        },
        "credentials": {
            "chain_owner_vc": {
                "credential_id": chain_owner_vc.credential_id,
                "subject": chain_owner_vc.subject,
                "claims": chain_owner_vc.claims,
                "status": "VERIFIED",
            },
            "vendor_vc": {
                "credential_id": vendor_vc.credential_id,
                "subject": vendor_vc.subject,
                "claims": vendor_vc.claims,
                "status": "VERIFIED",
            },
        },
        "asset_nft": {
            "token_id": nft.token_id,
            "cid": cid,
            "metadata_hash": nft.metadata_hash,
            "owner_after_settlement": assets.get(nft.token_id).owner_did,
            "metadata": nft.metadata,
        },
        "tee": {
            "tee_id": tee.tee_id,
            "hardware": tee.hardware,
            "attestation_verified": attestation.verified,
            "measurement": attestation.measurement,
            "result_hash": tee_result.result_hash,
            "decision": tee_result.report["decision"],
            "defect_count": tee_result.report["defect_count"],
            "confidence": tee_result.report["confidence"],
            "report": tee_result.report,
        },
        "settlement": receipt.__dict__,
        "audit_event_count": len(ledger.events()),
        "audit_event_types": [event.tx_type for event in ledger.events()],
        "audit_events": [
            {"tx_id": event.tx_id, "type": event.tx_type, "timestamp": event.timestamp, "payload": event.payload}
            for event in ledger.events()
        ],
    }
