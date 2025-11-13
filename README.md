# README.md
zk-checker — minimal repo to snapshot & verify on-chain contract bytecode

Overview
A tiny Python utility that fetches a contract's deployed bytecode and computes a hash (SHA-256 or Keccak) so you can quickly snapshot and verify contract integrity. Useful when auditing or tracking contracts used in ZK ecosystems (Aztec, Zama, zk-rollups) or general web3 soundness checks.

Files
- app.py — main script (requires web3.py)
- verification_log.txt — created after first run (appends timestamp | address | algo:hash | chain | len)

Requirements
- Python 3.10+
- Install dependency:
  pip install web3

Configuration
- Provide RPC endpoint via environment variable RPC_URL, e.g.:
  export RPC_URL="https://your-rpc.node"
- Or set INFURA_API_KEY to build an Infura mainnet URL:
  export INFURA_API_KEY="your_infura_project_id"
- If neither is set, the script uses a default Infura base URL (may fail without a valid key).

Usage examples
- Run with default example contract:
  python3 app.py
- Check a specific address:
  python3 app.py 0xYourContractAddress
- Compare against expected hash:
  python3 app.py 0xYourContractAddress --expect-hash=<hex>
- Use Keccak (web3.keccak) instead of SHA-256:
  python3 app.py 0xYourContractAddress --algo=keccak
- Prevent log append:
  python3 app.py 0xYourContractAddress --no-log

What the script prints
- RPC endpoint short name, chain id, current block
- Bytecode length and a warning for empty code
- Computed hash (SHA-256 or Keccak)
- Optional match/mismatch against expected hash
- Appends a timestamped line to verification_log.txt (unless --no-log)

Notes & next steps
- Point RPC_URL to Aztec/Zama or other zk-enabled nodes to inspect contracts on those networks.
- For CI/adversarial checks, store canonical expected hashes and fail pipelines on mismatch.
- This tool snapshots bytecode only; it does not verify ABI, runtime logic, or ZK proofs. Integrate with project-specific proof verifiers for deeper soundness guarantees.
