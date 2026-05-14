from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Any

from .crypto import canonical_json, sm3_digest


@dataclass(frozen=True)
class Transaction:
    tx_type: str
    payload: dict[str, Any]
    timestamp: float = field(default_factory=time.time)

    @property
    def tx_id(self) -> str:
        return sm3_digest(canonical_json({"type": self.tx_type, "payload": self.payload, "ts": self.timestamp}))[:32]


@dataclass(frozen=True)
class Block:
    height: int
    previous_hash: str
    transactions: list[Transaction]
    timestamp: float = field(default_factory=time.time)

    @property
    def block_hash(self) -> str:
        return sm3_digest(
            canonical_json(
                {
                    "height": self.height,
                    "previous_hash": self.previous_hash,
                    "tx": [tx.tx_id for tx in self.transactions],
                    "timestamp": self.timestamp,
                }
            )
        )


class ConsortiumLedger:
    """ChainMaker-like ledger facade for deterministic local demos."""

    def __init__(self, consensus: str = "TBFT") -> None:
        self.consensus = consensus
        self._blocks: list[Block] = [Block(height=0, previous_hash="GENESIS", transactions=[])]
        self._events: list[Transaction] = []

    @property
    def latest_hash(self) -> str:
        return self._blocks[-1].block_hash

    @property
    def height(self) -> int:
        return self._blocks[-1].height

    def submit(self, tx_type: str, payload: dict[str, Any]) -> Transaction:
        tx = Transaction(tx_type=tx_type, payload=payload)
        block = Block(height=self.height + 1, previous_hash=self.latest_hash, transactions=[tx])
        self._blocks.append(block)
        self._events.append(tx)
        return tx

    def events(self, tx_type: str | None = None) -> list[Transaction]:
        if tx_type is None:
            return list(self._events)
        return [event for event in self._events if event.tx_type == tx_type]

    def verify_integrity(self) -> bool:
        for index, block in enumerate(self._blocks[1:], start=1):
            if block.previous_hash != self._blocks[index - 1].block_hash:
                return False
        return True

