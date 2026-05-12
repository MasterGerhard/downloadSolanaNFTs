#!/usr/bin/env python3
"""
Solana NFT Image Downloader
Downloads all NFT images owned by a given Solana wallet address.
Requires: pip install requests

Usage:
  python download_nfts.py <WALLET_ADDRESS> [--rpc <RPC_URL>] [--out <OUTPUT_DIR>]
"""

import argparse
import requests
import os
import time
from urllib.parse import urlparse

# ── Defaults ──────────────────────────────────────────────────────────────────
DEFAULT_RPC_URL = "https://api.mainnet-beta.solana.com"
DEFAULT_OUTPUT_DIR = "nft_images"
# ─────────────────────────────────────────────────────────────────────────────


def get_nfts_via_rpc(wallet: str, rpc_url: str):
    """Fetch NFTs via Solana RPC getAssetsByOwner (DAS-compatible nodes)."""
    payload = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "getAssetsByOwner",
        "params": {
            "ownerAddress": wallet,
            "page": 1,
            "limit": 1000,
            "displayOptions": {"showFungible": False, "showNativeBalance": False},
        },
    }
    print(f"Fetching NFTs via RPC: {rpc_url}")
    resp = requests.post(rpc_url, json=payload, timeout=30)
    resp.raise_for_status()
    data = resp.json()
    return data.get("result", {}).get("items", [])


def extract_image_url(item: dict) -> str | None:
    """Pull the image URL out of various metadata shapes."""
    # Helius shape
    if "offChainMetadata" in item:
        img = item.get("offChainMetadata", {}).get("metadata", {}).get("image")
        if img:
            return img
    # DAS shape
    content = item.get("content", {})
    links = content.get("links", {})
    if links.get("image"):
        return links["image"]
    files = content.get("files", [])
    for f in files:
        if f.get("mime", "").startswith("image/"):
            return f.get("uri") or f.get("cdn_uri")
    # metadata.json shape
    meta = content.get("metadata", {})
    if meta.get("image"):
        return meta["image"]
    return None


def extract_name(item: dict, index: int) -> str:
    """Get a safe filename from the NFT name."""
    name = (
        item.get("content", {}).get("metadata", {}).get("name")
        or item.get("offChainMetadata", {}).get("metadata", {}).get("name")
        or item.get("name")
        or f"nft_{index}"
    )
    # Sanitise for filesystem
    safe = "".join(c if c.isalnum() or c in " _-" else "_" for c in name).strip()
    return safe or f"nft_{index}"


def download_image(url: str, dest_path: str) -> bool:
    """Download a single image, following IPFS/Arweave redirects."""
    # Convert IPFS URIs to HTTP gateway
    if url.startswith("ipfs://"):
        url = url.replace("ipfs://", "https://ipfs.io/ipfs/", 1)
    if url.startswith("ar://"):
        url = url.replace("ar://", "https://arweave.net/", 1)

    try:
        resp = requests.get(url, timeout=30, stream=True)
        resp.raise_for_status()
        content_type = resp.headers.get("Content-Type", "")
        ext = dest_path.rsplit(".", 1)[-1] if "." in dest_path else ""
        if not ext:
            if "png" in content_type:
                dest_path += ".png"
            elif "gif" in content_type:
                dest_path += ".gif"
            elif "webp" in content_type:
                dest_path += ".webp"
            else:
                dest_path += ".jpg"
        with open(dest_path, "wb") as f:
            for chunk in resp.iter_content(8192):
                f.write(chunk)
        return True
    except Exception as e:
        print(f"    ✗ Failed: {e}")
        return False


def guess_extension(url: str) -> str:
    path = urlparse(url).path
    if "." in path:
        ext = path.rsplit(".", 1)[-1].lower().split("?")[0]
        if ext in {"png", "jpg", "jpeg", "gif", "webp", "svg"}:
            return f".{ext}"
    return ".jpg"


def main():
    parser = argparse.ArgumentParser(
        description="Download all NFT images owned by a Solana wallet address."
    )
    parser.add_argument("wallet", help="Solana wallet address (base58)")
    parser.add_argument(
        "--rpc",
        default=DEFAULT_RPC_URL,
        metavar="URL",
        help=f"Solana RPC endpoint (default: {DEFAULT_RPC_URL})",
    )
    parser.add_argument(
        "--out",
        default=DEFAULT_OUTPUT_DIR,
        metavar="DIR",
        help=f"Output directory for images (default: {DEFAULT_OUTPUT_DIR})",
    )
    args = parser.parse_args()

    os.makedirs(args.out, exist_ok=True)

    # 1. Get NFT list
    items = get_nfts_via_rpc(args.wallet, args.rpc)
    if not items:
        print("No NFTs found (or RPC doesn't support getAssetsByOwner).")
        print("Try setting --rpc to a Helius or QuickNode endpoint.")
        return

    print(f"\nFound {len(items)} NFT(s). Downloading images...\n")

    success, skip = 0, 0
    for i, item in enumerate(items, 1):
        name = extract_name(item, i)
        img_url = extract_image_url(item)

        if not img_url:
            print(f"[{i}/{len(items)}] {name} — no image URL found, skipping")
            skip += 1
            continue

        ext = guess_extension(img_url)
        filename = f"{i:04d}_{name}{ext}"
        dest = os.path.join(args.out, filename)

        if os.path.exists(dest):
            print(f"[{i}/{len(items)}] {name} — already downloaded, skipping")
            success += 1
            continue

        print(f"[{i}/{len(items)}] {name}")
        print(f"    URL: {img_url}")
        ok = download_image(img_url, dest)
        if ok:
            print(f"    ✓ Saved to {dest}")
            success += 1
        else:
            skip += 1

        time.sleep(0.3)  # be polite to servers

    print(f"\nDone! {success} downloaded, {skip} skipped.")
    print(f"Images saved to: {os.path.abspath(args.out)}/")


if __name__ == "__main__":
    main()
