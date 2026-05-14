from __future__ import annotations

import json
import secrets
from dataclasses import dataclass
from typing import Any

from .crypto import HsmKeyManager, canonical_json, sm3_digest, sm4_decrypt, sm4_encrypt
from .ledger import ConsortiumLedger


@dataclass(frozen=True)
class AttestationReport:
    tee_id: str
    hardware: str
    measurement: str
    trust_root: str
    quote: str
    verified: bool


@dataclass(frozen=True)
class TeeResult:
    result_hash: str
    signed_result: str
    report: dict[str, Any]


class TeeEnclave:
    def __init__(self, tee_id: str, hardware: str, ledger: ConsortiumLedger, hsm: HsmKeyManager) -> None:
        self.tee_id = tee_id
        self.hardware = hardware
        self.ledger = ledger
        self.hsm = hsm
        self.keypair = hsm.generate_sm2_keypair(f"tee-{tee_id}")
        self.session_key = secrets.token_bytes(32)
        self._attested = False

    def attest(self, expected_measurement: str) -> AttestationReport:
        measurement = sm3_digest(f"{self.tee_id}:{self.hardware}:privacy-runtime-v1".encode("utf-8"))
        verified = measurement == expected_measurement
        report = AttestationReport(
            tee_id=self.tee_id,
            hardware=self.hardware,
            measurement=measurement,
            trust_root=sm3_digest(self.hardware.encode("utf-8"))[:32],
            quote=self.hsm.sign(self.keypair.key_id, canonical_json({"measurement": measurement, "tee_id": self.tee_id})),
            verified=verified,
        )
        self._attested = verified
        self.ledger.submit("TEE_ATTESTED", report.__dict__)
        return report

    def encrypt_for_enclave(self, payload: dict[str, Any]) -> str:
        return sm4_encrypt(self.session_key, canonical_json(payload))

    def run_private_job(self, encrypted_data: str, encrypted_model: str) -> TeeResult:
        if not self._attested:
            raise PermissionError("TEE must be attested before accepting encrypted injection")

        data = json.loads(sm4_decrypt(self.session_key, encrypted_data).decode("utf-8"))
        model = json.loads(sm4_decrypt(self.session_key, encrypted_model).decode("utf-8"))
        self.ledger.submit("TEE_INPUT_INJECTED", {"tee_id": self.tee_id, "data_hash": sm3_digest(canonical_json(data)), "model_hash": sm3_digest(canonical_json(model))})

        defect_scores = data["quality_samples"]
        threshold = model["parameters"]["defect_threshold"]
        defects = [score for score in defect_scores if score >= threshold]
        decision = "REJECT_BATCH" if defects else "PASS_BATCH"
        confidence = round(sum(defect_scores) / max(len(defect_scores), 1), 4)
        report = {
            "tee_id": self.tee_id,
            "model_name": model["name"],
            "decision": decision,
            "defect_count": len(defects),
            "confidence": confidence,
            "upgraded_model_parameters": {
                "defect_threshold": round((threshold + confidence) / 2, 4),
                "sample_count": len(defect_scores),
            },
        }

        for step in ("decrypt_inputs", "run_inference", "train_incremental_parameters", "destroy_plaintext"):
            self.ledger.submit("TEE_EXECUTION_LOG", {"tee_id": self.tee_id, "step": step, "report_hash": sm3_digest(canonical_json(report))})

        result_hash = sm3_digest(canonical_json(report))
        signature = self.hsm.sign(self.keypair.key_id, canonical_json({"result_hash": result_hash, "report": report}))
        self.ledger.submit("TEE_RESULT_SIGNED", {"tee_id": self.tee_id, "result_hash": result_hash, "signature": signature, "tee_key_id": self.keypair.key_id})
        return TeeResult(result_hash=result_hash, signed_result=signature, report=report)

    def verify_result(self, result: TeeResult) -> bool:
        return self.hsm.verify(self.keypair.key_id, canonical_json({"result_hash": result.result_hash, "report": result.report}), result.signed_result)

