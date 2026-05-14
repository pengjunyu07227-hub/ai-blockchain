// SPDX-License-Identifier: Apache-2.0
pragma solidity ^0.8.20;

contract TeeAuditContract {
    struct Attestation {
        string teeId;
        string hardware;
        string measurement;
        string trustRoot;
        string quote;
        bool verified;
    }

    struct ResultReceipt {
        string teeId;
        string resultHash;
        string signature;
        string teeKeyId;
    }

    mapping(string => Attestation) public attestations;
    mapping(string => ResultReceipt) public results;

    event TeeAttested(string indexed teeId, string measurement, bool verified);
    event ExecutionLogAnchored(string indexed teeId, string step, string reportHash);
    event TeeResultSigned(string indexed resultHash, string teeId, string teeKeyId);

    function submitAttestation(
        string memory teeId,
        string memory hardware,
        string memory measurement,
        string memory trustRoot,
        string memory quote,
        bool verified
    ) public {
        attestations[teeId] = Attestation(teeId, hardware, measurement, trustRoot, quote, verified);
        emit TeeAttested(teeId, measurement, verified);
    }

    function anchorExecutionLog(string memory teeId, string memory step, string memory reportHash) public {
        require(attestations[teeId].verified, "TEE is not verified");
        emit ExecutionLogAnchored(teeId, step, reportHash);
    }

    function submitSignedResult(
        string memory resultHash,
        string memory teeId,
        string memory signature,
        string memory teeKeyId
    ) public {
        require(attestations[teeId].verified, "TEE is not verified");
        results[resultHash] = ResultReceipt(teeId, resultHash, signature, teeKeyId);
        emit TeeResultSigned(resultHash, teeId, teeKeyId);
    }
}

