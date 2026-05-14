from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Any

from .crypto import HsmKeyManager, canonical_json, sm3_digest
from .ledger import ConsortiumLedger


@dataclass(frozen=True)
class DidDocument:
    did: str
    subject_name: str
    role: str
    public_key: str
    key_id: str


@dataclass(frozen=True)
class VerifiableCredential:
    credential_id: str
    issuer: str
    subject: str
    claims: dict[str, Any]
    issued_at: float
    expires_at: float
    signature: str

    def unsigned_payload(self) -> dict[str, Any]:
        return {
            "credential_id": self.credential_id,
            "issuer": self.issuer,
            "subject": self.subject,
            "claims": self.claims,
            "issued_at": self.issued_at,
            "expires_at": self.expires_at,
        }


class IdentityRegistry:
    def __init__(self, ledger: ConsortiumLedger, hsm: HsmKeyManager, issuer_key_id: str) -> None:
        self.ledger = ledger
        self.hsm = hsm
        self.issuer_key_id = issuer_key_id
        self._documents: dict[str, DidDocument] = {}
        self._credentials: dict[str, VerifiableCredential] = {}

    def register_party(self, subject_name: str, role: str) -> DidDocument:
        keypair = self.hsm.generate_sm2_keypair(subject_name)
        did = f"did:itc:{sm3_digest((subject_name + role + keypair.public_key).encode())[:24]}"
        document = DidDocument(did=did, subject_name=subject_name, role=role, public_key=keypair.public_key, key_id=keypair.key_id)
        self._documents[did] = document
        self.ledger.submit("DID_REGISTERED", document.__dict__)
        return document

    def issue_vc(self, subject_did: str, claims: dict[str, Any], ttl_seconds: int = 86400) -> VerifiableCredential:
        if subject_did not in self._documents:
            raise ValueError(f"unknown DID: {subject_did}")
        issued_at = time.time()
        payload = {
            "credential_id": f"vc-{sm3_digest((subject_did + str(issued_at)).encode())[:24]}",
            "issuer": "did:itc:root-auditor",
            "subject": subject_did,
            "claims": claims,
            "issued_at": issued_at,
            "expires_at": issued_at + ttl_seconds,
        }
        signature = self.hsm.sign(self.issuer_key_id, canonical_json(payload))
        credential = VerifiableCredential(signature=signature, **payload)
        self._credentials[credential.credential_id] = credential
        self.ledger.submit("VC_ISSUED", {**credential.unsigned_payload(), "signature": signature})
        return credential

    def verify_access(self, credential_id: str, required_role: str | None = None) -> bool:
        credential = self._credentials.get(credential_id)
        if credential is None or credential.expires_at < time.time():
            return False
        if required_role and credential.claims.get("role") != required_role:
            return False
        signature_ok = self.hsm.verify(self.issuer_key_id, canonical_json(credential.unsigned_payload()), credential.signature)
        return signature_ok and credential.subject in self._documents

