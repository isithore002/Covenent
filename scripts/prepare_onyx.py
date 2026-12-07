"""Stage an unsigned Onyx source bundle for two address-based namespaces."""

import argparse
import json
from pathlib import Path
import re

ADMIN_FIXTURE = "g1jg8mtutu9khhfwc4nxmuhcpftf0pajdhfvsqf5"
DEVELOPER_FIXTURE = "g1kcdd3n0d472g2p5l8svyg9t0wq6h5857nq992f"
CHAIN = Path(__file__).resolve().parents[1] / "chain"
ALPHABET = "qpzry9x8gf2tvdw0s3jn54khce6mua7l"
GENERATORS = (0x3B6A57B2, 0x26508E6D, 0x1EA119FA, 0x3D4233DD, 0x2A1462B3)
PACKAGES = [
    *(f"p/{ADMIN_FIXTURE}/covenant/{name}" for name in ("types", "policy", "sdk", "host")),
    f"r/{ADMIN_FIXTURE}/covenant/registry",
    f"r/{ADMIN_FIXTURE}/covenant/rewards",
    f"r/{DEVELOPER_FIXTURE}/covenant/grants",
    *(f"r/{DEVELOPER_FIXTURE}/covenant/strategies/{name}" for name in ("equal", "weighted", "milestone")),
]


def address(value):
    if not re.fullmatch("g1[" + ALPHABET + "]{38}", value):
        raise argparse.ArgumentTypeError("expected a lowercase 20-byte Gno address")
    checksum = 1
    for digit in [3, 0, 7] + [ALPHABET.index(c) for c in value[2:]]:
        top = checksum >> 25
        checksum = ((checksum & 0x1ffffff) << 5) ^ digit
        for i, poly in enumerate(GENERATORS):
            if (top >> i) & 1:
                checksum ^= poly
    if checksum != 1 or value in (ADMIN_FIXTURE, DEVELOPER_FIXTURE):
        raise argparse.ArgumentTypeError("expected a valid non-fixture Gno address")
    return value


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--admin", required=True, type=address)
    parser.add_argument("--developer", required=True, type=address)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    if args.admin == args.developer:
        parser.error("use two distinct namespace owners")
    if args.output.exists():
        parser.error("choose a new output directory")
    substitution = re.compile(f"{ADMIN_FIXTURE}|{DEVELOPER_FIXTURE}")
    mapping = {ADMIN_FIXTURE: args.admin, DEVELOPER_FIXTURE: args.developer}

    def remap(value):
        return substitution.sub(lambda match: mapping[match.group()], value)

    args.output.mkdir(parents=True)
    (args.output / "gnowork.toml").write_text("# Covenant Onyx source workspace\n", encoding="utf8")
    packages = []
    for path in PACKAGES:
        relative = remap(path)
        destination = args.output / relative
        destination.mkdir(parents=True)
        for file in (CHAIN / path).iterdir():
            if file.name.endswith(("_test.gno", "_filetest.gno")):
                continue
            if file.suffix == ".gno" or file.name == "gnomod.toml":
                (destination / file.name).write_text(remap(file.read_text(encoding="utf8")), encoding="utf8")
        signer = args.admin if path.split("/")[1] == ADMIN_FIXTURE else args.developer
        packages.append({"pkgpath": "gno.land/" + relative, "pkgdir": relative, "signer": signer})
    manifest = {
        "status": "unsigned-source-bundle",
        "chain_id": "onyx-1",
        "rpc": "https://rpc.onyx.testnets.gno.land:443",
        "gno": "v1.8.1-rc.1",
        "packages_in_order": packages,
    }
    (args.output / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf8")
    print(args.output / "manifest.json")


if __name__ == "__main__":
    main()
