"""Signed regression, capacity, rollback and workload checks on loopback only."""

import argparse
from base64 import b32encode
import json
from pathlib import Path
import re
import shutil
import sys
import tempfile
from time import monotonic

sys.dont_write_bytecode = True
from run_phase1 import (
    ADMIN, CHAIN, DEVELOPER, EQUAL, GRANTS, HOST, PURE, REGISTRY, Phase1Devnet,
    add_pair, contains, deploy_core, execute, import_local_keys, mark, proposal,
    propose, protected_state, register, require, tx_id,
)

ALPHABET = "qpzry9x8gf2tvdw0s3jn54khce6mua7l"
GENERATORS = (0x3B6A57B2, 0x26508E6D, 0x1EA119FA, 0x3D4233DD, 0x2A1462B3)
DEFAULT_CYCLES = 24
CAPACITY = "ERR_CAPACITY_EXCEEDED"


def fixture_address(index):
    # Non-signing, deterministic addresses for accounting and capacity checks.
    words = b32encode((index + 1).to_bytes(20, "big")).decode().translate(
        str.maketrans("ABCDEFGHIJKLMNOPQRSTUVWXYZ234567", ALPHABET),
    )
    checksum = 1
    for digit in [3, 0, 7] + [ALPHABET.index(c) for c in words] + [0] * 6:
        top = checksum >> 25
        checksum = ((checksum & 0x1ffffff) << 5) ^ digit
        for bit, polynomial in enumerate(GENERATORS):
            if (top >> bit) & 1:
                checksum ^= polynomial
    checksum ^= 1
    return "g1" + words + "".join(ALPHABET[(checksum >> shift) & 31] for shift in range(25, -1, -5))


class MeasuredDevnet(Phase1Devnet):
    workload = None

    def tx(self, operation, options, key, *, error=None):
        start = monotonic()
        output = super().tx(operation, options, key, error=error)
        elapsed = monotonic() - start
        fields = dict(re.findall(
            r"(?m)^(TX HASH|GAS USED|HEIGHT|STORAGE DELTA):\s+([^\s]+)", output,
        ))
        if self.workload is not None:
            result = re.search(r'(?m)^\("([A-Z_]+)" string\)$', output)
            print("METRIC " + json.dumps({
                "cycle": self.workload,
                "operation": options[options.index("-func") + 1],
                "height": int(fields["HEIGHT"]),
                "gas_used": int(fields["GAS USED"]),
                "storage_delta_bytes": int(fields.get("STORAGE DELTA", "0")),
                "client_seconds": round(elapsed, 6),
                "result": error or (result[1] if result else "OK"),
                "hash": fields["TX HASH"],
            }, sort_keys=True), flush=True)
        return output


def deploy_rewards_and_strategy(node, workspace):
    deploy_core(node, workspace)
    node.deploy(workspace, EQUAL, "developer")
    register(node, EQUAL)
    node.call(HOST, "ApproveStrategy", EQUAL)


def read_balance(node, address):
    return int(node.render(HOST, f"balance/{address}").rsplit("=", 1)[1])


def read_balances(node, addresses):
    return {address: read_balance(node, address) for address in addresses}


def set_roster(node, existing, replacement):
    for address in existing:
        if address not in replacement:
            node.call(HOST, "RemoveContributor", address)
    for address in replacement:
        if address not in existing:
            node.call(HOST, "AddContributor", address, 1, 1)


def cycle_round(node, policy, budget, roster, expected, archive=True):
    rid = tx_id(node.call(HOST, "CreateRound", policy, budget))
    pid = propose(node, EQUAL, rid)
    result = execute(node, rid, pid)
    base, remainder = divmod(budget, len(roster))
    for i, address in enumerate(roster):
        amount = base + (1 if i < remainder else 0)
        contains(result, f"allocation={address}:{amount}\n")
        expected[address] += amount
    contains(result, f"status=COMMITTED code=OK committed={budget} ")
    snapshot = node.render(HOST, f"round/{rid}")
    contains(snapshot, f"remaining=0 committed_proposal={pid}\n")
    require(read_balances(node, roster) == {address: expected[address] for address in roster},
            f"Ledger deviated from independent integer accounting in round {rid}")
    if archive:
        node.call(HOST, "ArchiveRound", rid)
    return rid, pid


def run_boundary_and_workload(node, cycles):
    deploy_rewards_and_strategy(node, CHAIN)
    # Canonical address ingress. A decoder-normalized value would already exist.
    node.call(HOST, "AddContributor", ADMIN, 1, 1)
    node.call(HOST, "AddContributor", ADMIN.upper(), 1, 1, error="ERR_PARTICIPANT_BOUNDS")
    node.call(HOST, "RemoveContributor", ADMIN)
    mark("canonical-address-ingress")

    for index in range(4):
        returned = tx_id(node.call(HOST, "CreatePolicy", 1_000_000_000, 10000, "true"))
        require(returned == index + 1, "Unexpected policy slot")
    node.call(HOST, "CreatePolicy", 1_000_000_000, 10000, "true", error=CAPACITY)
    node.call(HOST, "UpdatePolicy", 4, 1_000_000_000, 9999, "false")
    contains(node.render(HOST, "policy/4"), "policy_revision=2")
    mark("policy-capacity-and-in-place-update")

    people = [fixture_address(index) for index in range(17)]
    ledger = dict.fromkeys(people, 0)
    roster = []
    for start in range(0, 16, 4):
        new_roster = people[start:start + 4]
        set_roster(node, roster, new_roster)
        roster = new_roster
        if start == 0:
            node.call(HOST, "AddContributor", people[-1], 1, 1, error=CAPACITY)
        cycle_round(node, 1, 100, roster, ledger)
    require(read_balances(node, people) == ledger, "Ledger mismatch when balance table filled")
    mark("participant-capacity-and-lifetime-balance-table-full")

    # A new recipient sorts last in the roster, after three existing balances.
    replacement = roster[:3] + people[-1:]
    set_roster(node, roster, replacement)
    rid = tx_id(node.call(HOST, "CreateRound", 1, 100))
    pid = propose(node, EQUAL, rid)
    before_round = node.render(HOST, f"round/{rid}")
    result = execute(node, rid, pid, CAPACITY)
    contains(result, "status=REJECTED code=ERR_CAPACITY_EXCEEDED committed=0 ")
    require(read_balances(node, people) == ledger, "Capacity rejection changed prior balances")
    require(node.render(HOST, f"round/{rid}") == before_round, "Capacity rejection completed the round")
    node.call(HOST, "CloseRound", rid)
    node.call(HOST, "ArchiveRound", rid)
    set_roster(node, replacement, roster)
    mark("balance-capacity-atomic-rejection-and-existing-account-recovery")

    node.call(REGISTRY, "Update", EQUAL, "2.0.0", "Boundary certification", key="developer")
    approval_path = f"approval/{EQUAL}"
    contains(node.render(HOST, approval_path), "approved=false")
    node.call(HOST, "ApproveStrategy", EQUAL)
    contains(node.render(HOST, approval_path), "approved=true")
    node.deploy(CHAIN, GRANTS, "developer")
    contains(node.render(GRANTS, approval_path), "approved=false")
    node.call(GRANTS, "ApproveStrategy", EQUAL, key="developer")
    contains(node.render(GRANTS, approval_path), "approved=true")
    node.call(REGISTRY, "Retire", EQUAL)
    contains(node.render(HOST, approval_path), "approved=false")
    contains(node.render(GRANTS, approval_path), "approved=false")
    register(node, EQUAL)
    node.call(HOST, "ApproveStrategy", EQUAL)
    contains(node.render(HOST, approval_path), "approved=true")
    contains(node.render(GRANTS, approval_path), "approved=false")
    mark("effective-approval-view-across-update-retirement-and-two-hosts")

    last_round, last_proposal = rid, pid
    start_time = monotonic()
    for index in range(1, cycles + 1):
        node.workload = index
        round_id, proposal_id = cycle_round(node, 1, 101, roster, ledger)
        require(round_id == last_round + 1 and proposal_id == last_proposal + 1,
                "Successful archival reused or skipped an issued ID")
        last_round, last_proposal = round_id, proposal_id
    node.workload = None
    require(read_balances(node, people) == ledger, "Sustained run altered an inactive balance")
    require(sum(ledger.values()) == 400 + 101 * cycles, "Credit conservation oracle failed")
    view = node.render(HOST)
    rounds = view.split("## Rounds\n", 1)[1].split("## Policies", 1)[0]
    proposals = view.split("## Proposals\n", 1)[1]
    require(not rounds.strip(), "Archived round records remain in host view")
    require(not proposals.strip(), "Archived proposal records remain in host view")
    print("WORKLOAD " + json.dumps({
        "cycles": cycles, "signed_transactions": 4 * cycles,
        "credits_committed": sum(ledger.values()), "elapsed_seconds": round(monotonic() - start_time, 6),
    }, sort_keys=True), flush=True)
    mark("sustained-full-ledger-workload")


FAULTS = {
    "all-balances": (
        "\tr.Remaining -= result.Total",
        "\tif s.GetBalance(snapshot.Participants[0].Address) == 50 && "
        "s.GetBalance(snapshot.Participants[1].Address) == 50 {\n"
        '\t\tpanic("TEST_AFTER_ALL_BALANCE_WRITES")\n\t}\n',
        "TEST_AFTER_ALL_BALANCE_WRITES",
    ),
    "round-marker": (
        "\treturn s.finish(record, operator, types.Committed, types.OK, result.Total, revision)",
        "\tif r.Status == types.Committed && r.CommittedProposalID == p.ID {\n"
        '\t\tpanic("TEST_AFTER_ROUND_MARKER")\n\t}\n',
        "TEST_AFTER_ROUND_MARKER",
    ),
    "receipt": (
        "\treturn code\n}",
        "\tif record.receipt.Status == types.Committed && record.receipt.CommittedCredits == 100 {\n"
        '\t\tpanic("TEST_AFTER_RECEIPT_WRITE")\n\t}\n',
        "TEST_AFTER_RECEIPT_WRITE",
    ),
}


def instrument(workspace, site):
    target = workspace / PURE.removeprefix("gno.land/") / "host/execution.gno"
    source = target.read_text(encoding="utf8")
    anchor, injection, reason = FAULTS[site]
    require(source.count(anchor) == 1, f"Reviewed {site} write anchor changed")
    target.write_text(source.replace(anchor, injection + anchor), encoding="utf8")
    return reason


def run_rollback(node, workspace, site):
    reason = instrument(workspace, site)
    deploy_rewards_and_strategy(node, workspace)
    add_pair(node)
    policy = tx_id(node.call(HOST, "CreatePolicy", 100, 10000, "true"))
    rid = tx_id(node.call(HOST, "CreateRound", policy, 100))
    pid = propose(node, EQUAL, rid)
    before = protected_state(node, HOST, rid)
    before_proposal = proposal(node, HOST, pid)
    contains(before[0], "status=OPEN revision=1 budget=100 remaining=100 committed_proposal=0")
    contains(before_proposal, "status=PENDING code= committed=0 execution_revision=0")
    node.call(HOST, "ExecuteProposal", rid, pid, error=reason)
    require(protected_state(node, HOST, rid) == before, f"{site} abort changed round or ledger")
    require(proposal(node, HOST, pid) == before_proposal, f"{site} abort changed proposal or receipt")
    mark(f"rollback-{site}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("suite", choices=("workload", *FAULTS))
    parser.add_argument("--cycles", type=int, default=DEFAULT_CYCLES)
    args = parser.parse_args()
    if not 1 <= args.cycles <= 100:
        parser.error("--cycles must be between 1 and 100")
    with tempfile.TemporaryDirectory(prefix="covenant-phase2-") as temp:
        sandbox = Path(temp)
        keyring = sandbox / "keys"
        import_local_keys(keyring)
        node_root = sandbox / "node"
        node_root.mkdir()
        with MeasuredDevnet(node_root, keyring) as node:
            if args.suite == "workload":
                run_boundary_and_workload(node, args.cycles)
            else:
                workspace = sandbox / "chain"
                shutil.copytree(CHAIN, workspace)
                run_rollback(node, workspace, args.suite)


if __name__ == "__main__":
    main()
