# Solana NFT Image Downloader

A command-line script that downloads all NFT images owned by a given Solana wallet address. Images are saved locally, with filenames derived from each NFT's on-chain name.

---

## Requirements

- **Python 3.10+**
- [`requests`](https://pypi.org/project/requests/) library

Install the dependency:

```bash
pip install requests
```

---

## Usage

```bash
python download_nfts.py <WALLET_ADDRESS> [--rpc <RPC_URL>] [--out <OUTPUT_DIR>]
```

### Parameters

| Parameter | Required | Default | Description |
|---|---|---|---|
| `WALLET_ADDRESS` | ✅ | — | Base58-encoded Solana wallet address |
| `--rpc` | ❌ | `https://api.mainnet-beta.solana.com` | Solana RPC endpoint URL |
| `--out` | ❌ | `nft_images` | Directory to save downloaded images |

### Examples

```bash
# Basic usage with public RPC
python download_nfts.py 41ekimDUWs3fcF6DWEivq2wkhbPW8oCDnv95Lf6Gn9D9

# Custom RPC endpoint (recommended for large wallets)
python download_nfts.py 41ekimDUWs3fcF6DWEivq2wkhbPW8oCDnv95Lf6Gn9D9 \
  --rpc https://mainnet.helius-rpc.com/?api-key=YOUR_KEY

# Custom output directory
python download_nfts.py 41ekimDUWs3fcF6DWEivq2wkhbPW8oCDnv95Lf6Gn9D9 --out my_nfts
```

---

## Notes

- **IPFS and Arweave** URIs (`ipfs://`, `ar://`) are resolved automatically via public gateways.
- Re-running the script is safe — already-downloaded images are skipped.
- The public RPC endpoint has rate limits. For wallets with many NFTs, use a dedicated RPC provider (see below).

---

## Solana Resources

- **Get started with Solana** — https://solana.com/developers
- **Solana RPC API docs** — https://docs.solana.com/api/http
- **Helius** (free RPC + DAS API, recommended) — https://helius.dev
- **QuickNode** (alternative RPC provider) — https://quicknode.com
- **Explorer: Solscan** — https://solscan.io
- **NFT Marketplace: Tensor** — https://tensor.trade
- **Phantom Wallet** — https://phantom.app
