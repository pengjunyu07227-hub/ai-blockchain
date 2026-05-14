import tempfile
import unittest
from pathlib import Path

from industrial_trust_chain.workflow import run_demo


class WorkflowTest(unittest.TestCase):
    def test_end_to_end_workflow(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            result = run_demo(Path(tmpdir) / "ipfs")

        self.assertTrue(result["ledger_integrity"])
        self.assertTrue(result["tee"]["attestation_verified"])
        self.assertEqual(result["settlement"]["result_access_granted_to"], result["participants"]["chain_owner"]["did"])
        self.assertEqual(result["asset_nft"]["owner_after_settlement"], result["participants"]["chain_owner"]["did"])
        self.assertEqual(len(result["audit_events"]), result["audit_event_count"])
        self.assertIn("NFT_MINTED", result["audit_event_types"])
        self.assertIn("TEE_RESULT_SIGNED", result["audit_event_types"])
        self.assertIn("SETTLEMENT_EXECUTED", result["audit_event_types"])


if __name__ == "__main__":
    unittest.main()
