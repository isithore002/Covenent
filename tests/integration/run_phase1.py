"""Run the Phase 1 protocol and rollback checks on fresh loopback chains."""

import argparse
import io
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
from urllib.request import urlopen

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent / "feasibility"))
from run_phase0 import (  # Reuse the verified node lifecycle and signed CLI helpers.
    ADMIN, ADMIN_REALMS, CHAIN, COMMIT, DEVELOPER, DEV_REALMS, Devnet, EQUAL,
    FAULTY, HOST, LOCAL_KEYRING_PASSWORD, PURE, VERSION, contains, require, run,
)

BASELINE = "df00a089b54caa089a855a098f363508b2df1048"
REGISTRY = f"{ADMIN_REALMS}/registry"
GRANTS = f"{DEV_REALMS}/grants"
WEIGHTED = f"{DEV_REALMS}/strategies/weighted"
MILESTONE = f"{DEV_REALMS}/strategies/milestone"
PROBE = f"{DEV_REALMS}/test_probe"
CORE = [f"{PURE}/{name}" for name in ("types", "policy", "sdk", "host")] + [REGISTRY, HOST]
PROBE_SOURCE = HERE.parent / "adversarial"
CAPACITY = "ERR_CAPACITY_EXCEEDED"


class Phase1Devnet(Devnet):
    def tx(self, operation, options, key, *, error=None):
        output = run([
            "gnokey", "maketx", operation, "-home", self.keyring,
            "-insecure-password-stdin", "-remote", self.rpc, "-chainid", "dev",
            "-gas-fee", "1000000ugnot", "-gas-wanted", "500000000", "-simulate", "skip",
            *options, key,
        ], stdin=f"{LOCAL_KEYRING_PASSWORD}\n", fail=error is not None)
        require(re.search(r"TX HASH:\s+[A-Za-z0-9+/]{43}=", output), "Missing signed broadcast hash")
        contains(output, error or "OK!")
        return output


def mark(name):
    print(f"PASS CASE {name}", flush=True)


def tx_id(output):
    match = re.search(r"^\(([1-9][0-9]*) int\)$", output, re.M)
    require(match, "Missing positive ID from signed call")
    return int(match.group(1))


def deploy_core(node, workspace):
    for package in CORE:
        node.deploy(workspace, package, "admin")
    mark("host-and-dependencies-deployed")


def add_pair(node, host=HOST, admin="admin"):
    node.call(host, "AddContributor", ADMIN, 1, 3, key=admin)
    node.call(host, "AddContributor", DEVELOPER, 3, 1, key=admin)


def register(node, realm):
    node.call(REGISTRY, "Invite", realm)
    node.call(realm, "Register", key="developer")


def propose(node, realm, round_id, *args, function="Propose"):
    return tx_id(node.call(realm, function, round_id, *args, key="developer"))


def proposal(node, host, proposal_id):
    return node.render(host, f"proposal/{proposal_id}")


def protected_state(node, host, round_id):
    return tuple(node.render(host, view) for view in (
        f"round/{round_id}", f"balance/{ADMIN}", f"balance/{DEVELOPER}",
    ))


def balances(node, host, a, b):
    for who, value in ((ADMIN, a), (DEVELOPER, b)):
        contains(node.render(host, f"balance/{who}"), f"balance={value}")


def execute(node, round_id, pid, code="OK", host=HOST, admin="admin"):
    before = protected_state(node, host, round_id) if code != "OK" else None
    contains(node.call(host, "ExecuteProposal", round_id, pid, key=admin), f'("{code}" string)')
    result = proposal(node, host, pid)
    status = "COMMITTED" if code == "OK" else "REJECTED"
    contains(result, f"status={status} code={code}")
    if before is not None:
        require(protected_state(node, host, round_id) == before, f"{code} changed protected state")
        contains(result, "committed=0 execution_revision=0")
    return result


def run_protocol(node):
    deploy_core(node, CHAIN)
    source = node.query("vm/qfile", f"{HOST}/rewards.gno")
    require("/strategies/" not in source, "Protected host imports a strategy")
    node.query("vm/qfile", f"{EQUAL}/equal.gno", missing=True)
    node.deploy(CHAIN, GRANTS, "developer")
    for realm in (EQUAL, WEIGHTED, MILESTONE, FAULTY):
        node.deploy(CHAIN, realm, "developer")
    node.deploy(PROBE_SOURCE, PROBE, "developer")
    mark("independent-strategies-deployed-after-host")

    add_pair(node)
    policy = tx_id(node.call(HOST, "CreatePolicy", 100, 10000, "true"))
    limited = tx_id(node.call(HOST, "CreatePolicy", 100, 5000, "true"))
    first = tx_id(node.call(HOST, "CreateRound", limited, 100))
    node.call(REGISTRY, "Invite", EQUAL, key="developer", error="AUTH_ADMIN")
    node.call(REGISTRY, "Register", "1.0", "fake", key="developer", error="AUTH_STRATEGY_REALM")
    node.call(EQUAL, "Propose", first, key="developer", error="ERR_UNREGISTERED_STRATEGY")
    register(node, EQUAL)
    metadata = node.render(REGISTRY, EQUAL)
    contains(metadata, f" owner={DEVELOPER} status=ACTIVE")
    require(f"identity={DEVELOPER}" not in metadata, "Registry trusted the transaction signer")
    node.call(EQUAL, "Propose", first, key="developer", error="ERR_UNAPPROVED_STRATEGY")
    node.call(HOST, "ApproveStrategy", EQUAL, key="developer", error="AUTH_ADMIN")
    for realm in (WEIGHTED, MILESTONE, FAULTY, PROBE):
        register(node, realm)
    for realm in (EQUAL, WEIGHTED, MILESTONE, FAULTY):
        node.call(HOST, "ApproveStrategy", realm)
    node.call(HOST, "ApproveStrategy", PROBE, error=CAPACITY)
    node.call(HOST, "RevokeStrategy", EQUAL, key="developer", error="AUTH_ADMIN")
    node.call(HOST, "RemoveContributor", ADMIN, key="developer", error="AUTH_ADMIN")
    node.call(PROBE, "RequestRemoval", ADMIN, error="AUTH_ADMIN")
    mark("identity-and-direct-administrator-guards")

    add_pair(node, GRANTS, "developer")
    grant_policy = tx_id(node.call(GRANTS, "CreatePolicy", 100, 4000, "false", key="developer"))
    grant = tx_id(node.call(GRANTS, "CreateRound", grant_policy, 100, key="developer"))
    node.call(FAULTY, "ProposeGrant", grant, "fixed", key="developer", error="ERR_UNAPPROVED_STRATEGY")
    node.call(GRANTS, "ApproveStrategy", FAULTY, error="AUTH_ADMIN")
    node.call(GRANTS, "ApproveStrategy", FAULTY, key="developer")
    rejected = propose(node, FAULTY, grant, "fixed", function="ProposeGrant")
    rejected_result = execute(node, grant, rejected, "ERR_RECIPIENT_LIMIT", GRANTS, "developer")
    mark("independent-host-approval-and-policy-rejection")

    for case, code in (
        ("over_budget", "ERR_BUDGET_EXCEEDED"), ("over_limit", "ERR_RECIPIENT_LIMIT"),
        ("unknown", "ERR_INELIGIBLE_RECIPIENT"), ("invalid_recipient", "ERR_INVALID_RECIPIENT"),
        ("duplicate", "ERR_DUPLICATE_RECIPIENT"), ("negative", "ERR_INVALID_AMOUNT"),
        ("zero", "ERR_INVALID_AMOUNT"), ("empty", "ERR_EMPTY_PROPOSAL"),
        ("oversized", "ERR_PROPOSAL_SIZE"), ("max_integer", "ERR_BUDGET_EXCEEDED"),
    ):
        pid = propose(node, FAULTY, first, case)
        execute(node, first, pid, code)
        node.call(HOST, "PruneProposal", pid)
        mark(f"invalid-{case}")

    stale = propose(node, EQUAL, first)
    node.call(HOST, "UpdateContributor", ADMIN, 2, 3)
    execute(node, first, stale, "ERR_STALE_REVISION")
    node.call(HOST, "UpdateContributor", ADMIN, 1, 3)
    stale = propose(node, EQUAL, first)
    node.call(HOST, "UpdatePolicy", limited, 100, 6000, "true")
    execute(node, first, stale, "ERR_STALE_POLICY")
    node.call(HOST, "UpdatePolicy", limited, 100, 5000, "true")
    mark("round-and-policy-revisions")

    revoked, old_approval = propose(node, EQUAL, first), propose(node, EQUAL, first)
    node.call(HOST, "RevokeStrategy", EQUAL)
    execute(node, first, revoked, "ERR_STRATEGY_REVOKED")
    node.call(HOST, "ApproveStrategy", EQUAL)
    execute(node, first, old_approval, "ERR_STALE_APPROVAL")
    revision = propose(node, EQUAL, first)
    node.call(REGISTRY, "Update", EQUAL, "1.1.0", "Updated equal", error="AUTH_REGISTRATION_OWNER")
    node.call(REGISTRY, "Update", EQUAL, "1.1.0", "Updated equal", key="developer")
    execute(node, first, revision, "ERR_STALE_REGISTRATION")
    node.call(EQUAL, "Propose", first, key="developer", error="ERR_UNAPPROVED_STRATEGY")
    node.call(HOST, "ApproveStrategy", EQUAL)
    mark("revocation-and-approval-and-registration-revisions")

    # Read-copy and candidate-copy probes use a separately deployed local fixture.
    node.call(HOST, "RevokeStrategy", MILESTONE)
    node.call(HOST, "ApproveStrategy", PROBE)
    candidate = propose(node, PROBE, first, function="SubmitThenEdit")
    unmodified = proposal(node, HOST, candidate)
    contains(unmodified, f"allocation={ADMIN}:50")
    before = protected_state(node, HOST, first)
    contains(node.call(PROBE, "EditReadbacks", first, candidate, key="developer"), "(777 int64)")
    require(protected_state(node, HOST, first) == before, "Snapshot copy altered host state")
    require(proposal(node, HOST, candidate) == unmodified, "Proposal copy altered stored data")
    node.call(HOST, "CancelProposal", candidate)
    node.call(HOST, "PruneProposal", candidate)
    node.call(HOST, "RevokeStrategy", PROBE)
    node.call(HOST, "ApproveStrategy", MILESTONE)
    mark("proposal-input-and-snapshot-and-proposal-output-copy")

    equal = propose(node, EQUAL, first)
    competitor = propose(node, FAULTY, first, "fixed")
    node.call(HOST, "ExecuteProposal", first + 1, equal, error="ERR_WRONG_ROUND")
    node.call(HOST, "ExecuteProposal", first, equal, key="developer", error="AUTH_ADMIN")
    accepted = execute(node, first, equal)
    allocations = lambda payload: [line for line in payload.splitlines() if line.startswith("allocation=")]
    require(allocations(accepted) == allocations(rejected_result), "Hosts did not receive the same allocations")
    before_replay = protected_state(node, HOST, first)
    node.call(HOST, "ExecuteProposal", first, equal, error="ERR_REPLAY")
    execute(node, first, competitor, "ERR_ROUND_CLOSED")
    require(protected_state(node, HOST, first) == before_replay, "Replay altered the ledger")
    balances(node, HOST, 50, 50)
    balances(node, GRANTS, 0, 0)
    mark("equal-commit-replay-competing-proposal-and-consumer-isolation")

    second = tx_id(node.call(HOST, "CreateRound", policy, 100))
    weighted = propose(node, WEIGHTED, second)
    executed = execute(node, second, weighted)
    contains(executed, f"allocation={ADMIN}:25\nallocation={DEVELOPER}:75")
    third = tx_id(node.call(HOST, "CreateRound", policy, 100))
    milestone = propose(node, MILESTONE, third)
    executed = execute(node, third, milestone)
    contains(executed, f"allocation={ADMIN}:75\nallocation={DEVELOPER}:25")
    balances(node, HOST, 150, 150)
    mark("weighted-and-milestone-commit")
    approved_grant = propose(node, FAULTY, grant, "within_policy", function="ProposeGrant")
    contains(execute(node, grant, approved_grant, host=GRANTS, admin="developer"), "committed=80")
    balances(node, GRANTS, 40, 40)
    balances(node, HOST, 150, 150)
    mark("grant-commit-keeps-rewards-ledger-independent")

    fourth = tx_id(node.call(HOST, "CreateRound", policy, 100))
    node.call(HOST, "CreateRound", policy, 100, error=CAPACITY)
    a, b = propose(node, EQUAL, fourth), propose(node, EQUAL, fourth)
    node.call(EQUAL, "Propose", fourth, key="developer", error=CAPACITY)
    node.call(HOST, "PruneProposal", a, error="ERR_PROPOSAL_PENDING")
    node.call(HOST, "CancelProposal", a)
    node.call(HOST, "PruneProposal", a)
    c = propose(node, EQUAL, fourth)
    require(a < b < c, "Proposal ID reused after pruning")
    node.call(HOST, "ExecuteProposal", fourth, a, error="ERR_UNKNOWN_PROPOSAL")
    node.call(HOST, "CloseRound", fourth)
    execute(node, fourth, c, "ERR_ROUND_CLOSED")
    node.call(HOST, "ArchiveRound", first)
    fifth = tx_id(node.call(HOST, "CreateRound", policy, 100))
    require(fifth > fourth, "Round ID reused after archival")
    node.call(HOST, "ExecuteProposal", first, equal, error="ERR_UNKNOWN_PROPOSAL")
    balances(node, HOST, 150, 150)
    mark("capacity-recovery-cancellation-and-archival-replay")

    # Fill registry slots with administrator-issued invitations, then reclaim one.
    spare = [f"{DEV_REALMS}/spare{i}" for i in range(4)]
    for path in spare[:3]:
        node.call(REGISTRY, "Invite", path)
    node.call(REGISTRY, "Invite", spare[3], error=CAPACITY)
    node.call(REGISTRY, "Retire", spare[0])
    node.call(REGISTRY, "Invite", spare[3])
    contains(node.render(REGISTRY, spare[3]), "status=INVITED")
    mark("registry-capacity-recovery")
    node.call(REGISTRY, "Retire", EQUAL)
    register(node, EQUAL)
    node.call(EQUAL, "Propose", fifth, key="developer", error="ERR_UNAPPROVED_STRATEGY")
    node.call(HOST, "ApproveStrategy", EQUAL)
    propose(node, EQUAL, fifth)
    mark("reregistration-requires-fresh-host-approval")

    require(node.query("vm/qfile", f"{HOST}/rewards.gno") == source, "Host source changed")
    path = f"{node.web}/{HOST.removeprefix('gno.land/')}:round/{second}"
    print(f"GET {path}", flush=True)
    with urlopen(path, timeout=10) as response:
        contains(response.read().decode(), "balance=150")
    mark("native-gnoweb-state")


def run_rollback(node, workspace):
    deploy_core(node, workspace)
    node.deploy(workspace, EQUAL, "developer")
    register(node, EQUAL)
    node.call(HOST, "ApproveStrategy", EQUAL)
    add_pair(node)
    policy = tx_id(node.call(HOST, "CreatePolicy", 100, 10000, "true"))
    first = tx_id(node.call(HOST, "CreateRound", policy, 100))
    pid = propose(node, EQUAL, first)
    before = protected_state(node, HOST, first)
    receipt_before = proposal(node, HOST, pid)
    contains(receipt_before, "status=PENDING code= committed=0 execution_revision=0")
    output = node.call(HOST, "ExecuteProposal", first, pid, error="TEST_MID_WRITE_AFTER_BALANCE_50")
    require("OK!" not in output, "Fault injection returned success")
    require(protected_state(node, HOST, first) == before, "Aborted write changed protected data")
    require(proposal(node, HOST, pid) == receipt_before, "An aborted commit left a receipt or changed the proposal")
    mark("actual-mid-write-rollback")


def inject_after_first_write(workspace):
    target = workspace / PURE.removeprefix("gno.land/") / "host/execution.gno"
    source = target.read_text()
    assignment = "s.balances[i] = entry"
    require(source.count(assignment) == 1, "Reviewed ledger-write location changed")
    fault = '''s.balances[i] = entry
			if s.balances[i].credits == 50 {
				panic("TEST_MID_WRITE_AFTER_BALANCE_50")
			}'''
    target.write_text(source.replace(assignment, fault))


def import_local_keys(keyring):
    root = Path(os.environ["GNOROOT"])
    require(run(["git", "-C", root, "rev-parse", "HEAD"]).strip() == COMMIT, "Unexpected GNOROOT commit")
    for tool in ("gno", "gnokey"):
        contains(run([tool, "version"]), VERSION)
    seed = re.search(r'DefaultAccount_Seed\s*= "([^"]+)"',
                     (root / "gno.land/pkg/integration/node_testing.go").read_text()).group(1)
    for key, index in (("admin", 0), ("developer", 1)):
        run(["gnokey", "add", "-home", keyring, "-recover", "-index", str(index),
             "-insecure-password-stdin", key],
            stdin=f"{seed}\n{LOCAL_KEYRING_PASSWORD}\n{LOCAL_KEYRING_PASSWORD}\n")


def run_baseline(workspace):
    print(f"$ git archive {BASELINE}", flush=True)
    data = subprocess.check_output(["git", "archive", BASELINE], cwd=ROOT)
    with tarfile.open(fileobj=io.BytesIO(data)) as archive:
        archive.extractall(workspace, filter="data")
    run(["gno", "lint", "-auto-gnomod=false", "./..."], cwd=workspace / "chain")
    run(["gno", "test", "-v", "./..."], cwd=workspace / "chain")
    run([sys.executable, "tests/feasibility/run_phase0.py"], cwd=workspace)
    mark("phase-zero-checkpoint-regression")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("suite", choices=("protocol", "rollback", "baseline"))
    suite = parser.parse_args().suite
    with tempfile.TemporaryDirectory(prefix="covenant-phase1-") as temp:
        sandbox = Path(temp)
        if suite == "baseline":
            run_baseline(sandbox)
            return
        keyring = sandbox / "keys"
        import_local_keys(keyring)
        node_root = sandbox / "node"
        node_root.mkdir()
        with Phase1Devnet(node_root, keyring) as node:
            if suite == "protocol":
                run_protocol(node)
            else:
                workspace = sandbox / "chain"
                shutil.copytree(CHAIN, workspace)
                inject_after_first_write(workspace)
                run_rollback(node, workspace)


if __name__ == "__main__":
    main()
