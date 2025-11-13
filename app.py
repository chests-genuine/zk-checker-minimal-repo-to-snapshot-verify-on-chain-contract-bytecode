# app.py
"""
zk-checker: tiny repo to snapshot & verify on-chain contract bytecode (web3.py).
Usage examples:
  - export RPC_URL="https://your-rpc.node"
  - python3 app.py 0xContractAddress --algo=keccak --expect-hash=<hex>
"""
import os
import sys
import time
import argparse
import hashlib
import random
from web3 import Web3

DEFAULT_CONTRACT = "0x5A98FcBEA516Cf06857215779Fd812CA3beF1B32"

def get_rpc_url():
    if os.getenv("RPC_URL"):
        return os.getenv("RPC_URL")
    if os.getenv("INFURA_API_KEY"):
        return f"https://mainnet.infura.io/v3/{os.getenv('INFURA_API_KEY')}"
    return "https://mainnet.infura.io/v3/"

def short_rpc(rpc_url):
    try:
        host = rpc_url.split("//", 1)[1].split("/", 1)[0]
        return host
    except Exception:
        return rpc_url

def compute_sha256(b):
    return hashlib.sha256(b).hexdigest()

def compute_keccak(b, w3):
    return w3.keccak(b).hex()

def verify_zk_contract(address, rpc_url, expect_hash=None, algo="sha256", retries=2, save_log=True):
    start = time.time()
    w3 = Web3(Web3.HTTPProvider(rpc_url))
    # retry simple connectivity
    for attempt in range(retries + 1):
        if w3.is_connected():
            break
        time.sleep(0.8)
    if not w3.is_connected():
        print("❌ RPC connection failed. Check RPC_URL / INFURA_API_KEY.")
        sys.exit(1)

    print(f"🔗 Connected to {short_rpc(rpc_url)} | chain_id={w3.eth.chain_id} | block={w3.eth.block_number}")
    if not Web3.is_address(address):
        print("❌ Invalid Ethereum address format.")
        sys.exit(1)
    checksum = Web3.to_checksum_address(address)

    code = w3.eth.get_code(checksum)
    print(f"🧩 Bytecode length: {len(code)} bytes")
    if not code:
        print("⚠️ No bytecode found — address may be an EOA or not deployed on this chain.")
        return {"address": checksum, "hash": None, "len": 0, "ok": False}

    if algo == "sha256":
        code_hash = compute_sha256(code)
    elif algo == "keccak":
        code_hash = compute_keccak(code, w3)
    else:
        raise ValueError("unsupported algo")

    print(f"🔎 Contract: {checksum}")
    print(f"🛡️ Code {algo.upper()}: {code_hash}")

    ok = True
    if expect_hash:
        ok = (code_hash.lower().lstrip("0x") == expect_hash.lower().lstrip("0x"))
        if ok:
            print("\033[92m✅ Hash matches expected value.\033[0m")
        else:
            print("❌ Hash does NOT match expected value.")

    # small heuristic warning for very large contracts (typical for proxies or zk cores)
    if len(code) > 50000:
        print("⚠️ Large contract detected — might be a proxy or zk-rollup core.")

    # append to log
    if save_log:
        try:
            ts = time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime())
            with open("verification_log.txt", "a") as f:
                f.write(f"{ts} | {checksum} | {algo}:{code_hash} | chain:{w3.eth.chain_id} | len:{len(code)}\n")
            print(f"🗂️ Logged to verification_log.txt (size: {os.path.getsize('verification_log.txt')} bytes)")
        except Exception:
            pass

    emoji = random.choice(["🛡️","🔒","🔎","💫"])
    print(f"{emoji} Verification finished in {time.time() - start:.2f}s")
    return {"address": checksum, "hash": code_hash, "len": len(code), "ok": ok}

def main():
    parser = argparse.ArgumentParser(description="Lightweight zk-related contract bytecode verifier")
    parser.add_argument("address", nargs="?", default=DEFAULT_CONTRACT, help="Contract address to check")
    parser.add_argument("--expect-hash", dest="expect_hash", help="Expected hex hash to compare against")
    parser.add_argument("--algo", dest="algo", default="sha256", choices=["sha256","keccak"], help="Hash algorithm")
    parser.add_argument("--no-log", dest="nolog", action="store_true", help="Do not append to verification_log.txt")
    args = parser.parse_args()

    rpc_url = get_rpc_url()
    print(f"🌐 RPC endpoint: {short_rpc(rpc_url)} (length {len(rpc_url)} chars)")
    verify_zk_contract(args.address, rpc_url, expect_hash=args.expect_hash, algo=args.algo, save_log=not args.nolog)

if __name__ == "__main__":
    main()
if time.time() - start > 5: print("🐢 RPC response seems slow — consider another endpoint.")
