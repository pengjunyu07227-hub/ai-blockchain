// ChainMaker Rust/WASM contract sketch for industrial AI asset NFTs.
// This is an interface blueprint; adapt imports and SDK calls to the target ChainMaker version.

use serde::{Deserialize, Serialize};

#[derive(Serialize, Deserialize)]
pub struct AssetMetadata {
    pub schema_version: String,
    pub name: String,
    pub description: String,
    pub category: String,
    pub creator_did: String,
    pub file_hash: String,
    pub cid: String,
    pub license: String,
}

#[derive(Serialize, Deserialize)]
pub struct AssetToken {
    pub token_id: String,
    pub owner_did: String,
    pub metadata_hash: String,
    pub metadata: AssetMetadata,
}

pub fn mint_asset_nft(owner_did: String, metadata: AssetMetadata) -> AssetToken {
    let metadata_hash = sm3_hex(&serde_json::to_vec(&metadata).unwrap());
    let token_id = format!("nft-{}", &metadata_hash[0..24]);

    let token = AssetToken {
        token_id,
        owner_did,
        metadata_hash,
        metadata,
    };

    // Production: put_state(token.token_id, serde_json::to_vec(&token)).
    // Production: emit_event("NFT_MINTED", token).
    token
}

pub fn transfer_asset_nft(token_id: String, new_owner_did: String) {
    // Production:
    // 1. get_state(token_id)
    // 2. verify caller DID and VC permission
    // 3. update owner_did
    // 4. emit_event("NFT_TRANSFERRED")
    let _ = (token_id, new_owner_did);
}

fn sm3_hex(_payload: &[u8]) -> String {
    // Placeholder. Production must call certified SM3 implementation or ChainMaker crypto SDK.
    "replace_with_sm3_hash".to_string()
}

