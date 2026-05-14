from __future__ import annotations

from pathlib import Path

from .crypto import sm3_digest


class LocalIpfsGateway:
    """Content-addressed storage with IPFS-like CIDs."""

    def __init__(self, root: Path | str = ".local_ipfs") -> None:
        self.root = Path(root)
        self.root.mkdir(parents=True, exist_ok=True)

    def add_bytes(self, data: bytes) -> tuple[str, str]:
        digest = sm3_digest(data)
        cid = f"bafy-itc-{digest[:46]}"
        path = self.root / cid
        path.write_bytes(data)
        return cid, digest

    def read(self, cid: str) -> bytes:
        return (self.root / cid).read_bytes()

