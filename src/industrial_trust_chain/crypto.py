from __future__ import annotations

import base64
import hashlib
import hmac
import json
import secrets
from dataclasses import dataclass
from typing import Any


def canonical_json(value: Any) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def sm3_digest(data: bytes) -> str:
    """Demo SM3-compatible interface.

    Production should replace this with a certified SM3 implementation.
    """

    return hashlib.sha256(data).hexdigest()


def derive_stream(key: bytes, length: int) -> bytes:
    stream = bytearray()
    counter = 0
    while len(stream) < length:
        counter_bytes = counter.to_bytes(8, "big")
        stream.extend(hmac.new(key, counter_bytes, hashlib.sha256).digest())
        counter += 1
    return bytes(stream[:length])


def sm4_encrypt(key: bytes, plaintext: bytes) -> str:
    """Demo SM4 envelope using a keyed stream.

    This preserves the interface needed by the architecture while keeping the
    prototype dependency-free. It is not a production cipher.
    """

    nonce = secrets.token_bytes(16)
    stream_key = hmac.new(key, nonce, hashlib.sha256).digest()
    ciphertext = bytes(a ^ b for a, b in zip(plaintext, derive_stream(stream_key, len(plaintext))))
    return base64.b64encode(nonce + ciphertext).decode("ascii")


def sm4_decrypt(key: bytes, envelope: str) -> bytes:
    raw = base64.b64decode(envelope.encode("ascii"))
    nonce, ciphertext = raw[:16], raw[16:]
    stream_key = hmac.new(key, nonce, hashlib.sha256).digest()
    return bytes(a ^ b for a, b in zip(ciphertext, derive_stream(stream_key, len(ciphertext))))


@dataclass(frozen=True)
class KeyPair:
    key_id: str
    public_key: str
    private_key: bytes
    status: str = "ACTIVE"


class HsmKeyManager:
    """Small HSM facade for SM2-style identities and signatures."""

    def __init__(self, master_secret: bytes | None = None) -> None:
        self._master_secret = master_secret or secrets.token_bytes(32)
        self._keys: dict[str, KeyPair] = {}

    def generate_sm2_keypair(self, owner: str) -> KeyPair:
        key_id = f"sm2-{owner}-{secrets.token_hex(4)}"
        private_key = hmac.new(self._master_secret, key_id.encode("utf-8"), hashlib.sha256).digest()
        public_key = sm3_digest(private_key)[:48]
        keypair = KeyPair(key_id=key_id, public_key=public_key, private_key=private_key)
        self._keys[key_id] = keypair
        return keypair

    def rotate_keypair(self, key_id: str) -> KeyPair:
        old_key = self.require_active_key(key_id)
        return self.generate_sm2_keypair(old_key.key_id)

    def freeze_key(self, key_id: str) -> None:
        self._update_status(key_id, "FROZEN")

    def revoke_key(self, key_id: str) -> None:
        self._update_status(key_id, "REVOKED")

    def unfreeze_key(self, key_id: str) -> None:
        self._update_status(key_id, "ACTIVE")

    def sign(self, key_id: str, payload: bytes) -> str:
        keypair = self.require_active_key(key_id)
        return hmac.new(keypair.private_key, payload, hashlib.sha256).hexdigest()

    def verify(self, key_id: str, payload: bytes, signature: str) -> bool:
        expected = self.sign(key_id, payload)
        return hmac.compare_digest(expected, signature)

    def require_active_key(self, key_id: str) -> KeyPair:
        keypair = self._keys[key_id]
        if keypair.status != "ACTIVE":
            raise PermissionError(f"key {key_id} is {keypair.status}")
        return keypair

    def _update_status(self, key_id: str, status: str) -> None:
        keypair = self._keys[key_id]
        self._keys[key_id] = KeyPair(
            key_id=keypair.key_id,
            public_key=keypair.public_key,
            private_key=keypair.private_key,
            status=status,
        )

