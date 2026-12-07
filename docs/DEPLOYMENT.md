# Onyx deployment prerequisites

The target is `onyx-1` at `https://rpc.onyx.testnets.gno.land:443`. Read-only status on 5 December 2026 (IST) returned `onyx-1` and Gno `v1.8.1-rc.1` at height 1,644,336. The verified `gnokey maketx addpkg --help` lists `-pkgdir`, `-pkgpath`, `-chainid`, `-remote`, `-gas-fee`, `-gas-wanted`, `-max-deposit`, and `-simulate` with `test`, `only` and `skip` modes. [Network reference](https://docs.gno.land/resources/gnoland-networks/) · [Onyx web status](https://onyx.testnets.gno.land/status.json)

## Stage unsigned source

Choose distinct real Onyx address-based namespaces for the registry and rewards administrator, and for the strategy developer and grants administrator. The local fixture addresses are publicly recoverable and the staging script rejects them. Namespace ownership for the actual release candidate must be confirmed with the signer. The source bundle remaps module names and imports together and includes an ordered manifest. Fault injection, the copy probe, and the faulty strategy are excluded.

```sh
python3 scripts/prepare_onyx.py --admin <admin-address> --developer <developer-address> --output .local/onyx-source
(cd .local/onyx-source && gno lint -auto-gnomod=false ./...)
```

The manifest orders types, policy, SDK, host engine, registry, rewards, grants, and the three strategies. Each package is a separate AddPackage. Validate existing package-path availability before signing. Any upgrade of a deployed path requires a separate design review.

## Public gate

The authorized signers need test `ugnot` for both transaction fees and storage deposits. Use the official faucet for that network and check balances for both deployers. Confirm any chain-specific account or CLA requirements and simulate the exact staged packages with the chosen fee and deposit caps. Set `-max-deposit` and estimate gas using the candidate’s own package sizes and current network conditions. Local storage figures are measured evidence for the fixtures. [Official deployment and funding guide](https://docs.gno.land/builders/getting-started/) · [Storage deposits](https://docs.gno.land/resources/storage-deposit/)

User authorization and real testnet signer addresses are pending. Actual funding, signer permissions, public simulation, public package availability, broadcasts, and public receipt verification are certification gates. Phase 1 evidence includes signed loopback transactions only.
