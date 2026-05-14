from __future__ import annotations

from dataclasses import dataclass

from .assets import AssetRegistry
from .ledger import ConsortiumLedger
from .tee import TeeEnclave, TeeResult


@dataclass(frozen=True)
class SettlementReceipt:
    result_access_granted_to: str
    model_token_owner: str
    tx_id: str


class SettlementContract:
    def __init__(self, ledger: ConsortiumLedger, assets: AssetRegistry) -> None:
        self.ledger = ledger
        self.assets = assets

    def settle(self, tee: TeeEnclave, result: TeeResult, chain_owner_did: str, upgraded_model_token_id: str) -> SettlementReceipt:
        if not tee.verify_result(result):
            raise PermissionError("TEE result signature verification failed")

        updated_token = self.assets.transfer(upgraded_model_token_id, chain_owner_did)
        tx = self.ledger.submit(
            "SETTLEMENT_EXECUTED",
            {
                "result_hash": result.result_hash,
                "access_granted_to": chain_owner_did,
                "model_token_id": upgraded_model_token_id,
                "model_token_owner": updated_token.owner_did,
            },
        )
        return SettlementReceipt(result_access_granted_to=chain_owner_did, model_token_owner=updated_token.owner_did, tx_id=tx.tx_id)

