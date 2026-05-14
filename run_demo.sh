#!/usr/bin/env sh
set -eu

cd "$(dirname "$0")"
PYTHONPATH=src python3 -m industrial_trust_chain.main

