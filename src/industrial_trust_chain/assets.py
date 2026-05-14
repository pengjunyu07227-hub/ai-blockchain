from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from .crypto import canonical_json, sm3_digest
from .ledger import ConsortiumLedger


REQUIRED_METADATA_FIELDS = {"name", "description", "category", "creator_did", "file_hash", "cid", "schema_version"}


@dataclass(frozen=True)
class IndustrialAssetNft:
    token_id: str
    owner_did: str
    metadata: dict[str, Any]
    metadata_hash: str


class AssetRegistry:
    def __init__(self, ledger: ConsortiumLedger) -> None:
        self.ledger = ledger
        self._tokens: dict[str, IndustrialAssetNft] = {}

    def mint(self, owner_did: str, metadata: dict[str, Any]) -> IndustrialAssetNft:
        missing = REQUIRED_METADATA_FIELDS - set(metadata)
        if missing:
            raise ValueError(f"missing metadata fields: {sorted(missing)}")
        metadata_hash = sm3_digest(canonical_json(metadata))
        token_id = f"nft-{metadata_hash[:24]}"
        token = IndustrialAssetNft(token_id=token_id, owner_did=owner_did, metadata=metadata, metadata_hash=metadata_hash)
        self._tokens[token_id] = token
        self.ledger.submit("NFT_MINTED", token.__dict__)
        return token

    def transfer(self, token_id: str, new_owner_did: str) -> IndustrialAssetNft:
        old = self._tokens[token_id]
        updated = IndustrialAssetNft(token_id=old.token_id, owner_did=new_owner_did, metadata=old.metadata, metadata_hash=old.metadata_hash)
        self._tokens[token_id] = updated
        self.ledger.submit("NFT_TRANSFERRED", {"token_id": token_id, "from": old.owner_did, "to": new_owner_did})
        return updated

    def get(self, token_id: str) -> IndustrialAssetNft:
        return self._tokens[token_id]

