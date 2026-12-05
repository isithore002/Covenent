"""Run signed Phase 0 checks on two fresh, loopback-only Gnodev chains."""

import json
import os
from pathlib import Path
import re
import shlex
import shutil
import socket
import subprocess
import tempfile
import time
from urllib.error import URLError
from urllib.request import urlopen


HERE = Path(__file__).resolve().parent
CHAIN = HERE.parents[1] / "chain"
DYNAMIC = HERE / "dynamic-registration"
VERSION = "v1.8.1-rc.1"
COMMIT = "296f29ac3a70e2110bdc84c0975aa43625b31132"
ADMIN = "g1jg8mtutu9khhfwc4nxmuhcpftf0pajdhfvsqf5"
DEVELOPER = "g1kcdd3n0d472g2p5l8svyg9t0wq6h5857nq992f"
PURE = f"gno.land/p/{ADMIN}/covenant"
ADMIN_REALMS = f"gno.land/r/{ADMIN}/covenant"
DEV_REALMS = f"gno.land/r/{DEVELOPER}/covenant"
HOST = f"{ADMIN_REALMS}/rewards"
EQUAL = f"{DEV_REALMS}/strategies/equal"
FAULTY = f"{DEV_REALMS}/strategies/faulty"
INTERFACE_HOST = f"{ADMIN_REALMS}/interface_host"
INTERFACE_PROVIDER = f"{DEV_REALMS}/interface_provider"
# The keyring is temporary and contains only Gno's public development fixture.
LOCAL_KEYRING_PASSWORD = "covenant-local-dev-only"


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def contains(output, expected):
    require(expected in output, f"Expected {expected!r} in {output!r}")


def run(args, *, cwd=None, stdin=None, fail=False):
    print(f"$ {shlex.join(map(str, args))}", flush=True)
    result = subprocess.run(
        args, cwd=cwd, input=stdin, text=True, stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT, timeout=90,
    )
    print(result.stdout.rstrip(), flush=True)
    require((result.returncode != 0) == fail, f"Unexpected exit code {result.returncode}")
    return result.stdout


def free_port():
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        return listener.getsockname()[1]


class Devnet:
    def __init__(self, workdir, keyring):
        self.workdir = workdir
        self.keyring = keyring
        rpc_port, web_port = free_port(), free_port()
        while web_port == rpc_port:
            web_port = free_port()
        self.rpc = f"http://127.0.0.1:{rpc_port}"
        self.web = f"http://127.0.0.1:{web_port}"
        self.command = [
            "gnodev", "local", "-home", keyring, "-chain-id", "dev", "-no-watch",
            "-no-examples", "-extra-root", workdir, "-unsafe-api=false",
            "-node-rpc-listener", f"127.0.0.1:{rpc_port}",
            "-web-listener", f"127.0.0.1:{web_port}",
            "-add-account", f"{DEVELOPER}=100000000000ugnot",
        ]

    def __enter__(self):
        self.log = self.workdir / "node.log"
        print(f"$ {shlex.join(map(str, self.command))}", flush=True)
        with self.log.open("w") as output:
            self.process = subprocess.Popen(
                self.command, cwd=self.workdir, stdout=output, stderr=subprocess.STDOUT,
            )
        try:
            deadline = time.monotonic() + 90
            while time.monotonic() < deadline:
                require(self.process.poll() is None, "Gnodev exited during startup")
                try:
                    with urlopen(f"{self.rpc}/status", timeout=1) as response:
                        status = json.load(response)["result"]
                    require(status["node_info"]["network"] == "dev", "Unexpected local chain ID")
                    print(f"Local chain dev is ready at {self.rpc}", flush=True)
                    return self
                except (URLError, TimeoutError):
                    time.sleep(0.5)
            raise RuntimeError("Gnodev RPC did not become ready")
        except BaseException as error:
            self.__exit__(type(error), error, error.__traceback__)
            raise

    def __exit__(self, error_type, error, traceback):
        if self.process.poll() is None:
            self.process.terminate()
            try:
                self.process.wait(timeout=10)
            except subprocess.TimeoutExpired:
                self.process.kill()
                self.process.wait()
        if error_type:
            log = self.log.read_text()
            print(log if len(log) <= 11000 else f"{log[:5500]}\n...\n{log[-5500:]}", flush=True)

    def tx(self, operation, options, key, *, error=None):
        output = run([
            "gnokey", "maketx", operation, "-home", self.keyring,
            "-insecure-password-stdin", "-remote", self.rpc, "-chainid", "dev",
            "-gas-fee", "1000000ugnot", "-gas-wanted", "100000000",
            "-simulate", "skip", *options, key,
        ], stdin=f"{LOCAL_KEYRING_PASSWORD}\n", fail=error is not None)
        require(re.search(r"TX HASH:\s+[A-Za-z0-9+/]{43}=", output), "Missing broadcast hash")
        contains(output, error or "OK!")
        return output

    def deploy(self, workspace, realm, key):
        package = workspace / realm.removeprefix("gno.land/")
        return self.tx("addpkg", ["-pkgdir", package, "-pkgpath", realm], key)

    def call(self, realm, name, *args, key="admin", error=None):
        options = ["-pkgpath", realm, "-func", name]
        for value in args:
            options.extend(["-args", str(value)])
        return self.tx("call", options, key, error=error)

    def query(self, query, data, *, missing=False):
        output = run([
            "gnokey", "query", "-remote", self.rpc, "-data", data, query,
        ], fail=missing)
        if missing:
            contains(output.lower(), "is not available" if query == "vm/qfile" else "not found")
            return None
        require("\ndata: " in output, "Missing query data")
        return output.split("\ndata: ", 1)[1].removesuffix("\n")

    def render(self, realm, path=""):
        return self.query("vm/qrender", f"{realm}:{path}")


def run_rewards(node):
    node.query("vm/qrender", f"{HOST}:", missing=True)
    for package in (f"{PURE}/types", f"{PURE}/policy", HOST):
        node.deploy(CHAIN, package, "admin")
    contains(node.render(HOST), f"Admin: {ADMIN}")
    source = node.query("vm/qfile", f"{HOST}/rewards.gno")
    require(EQUAL not in source and FAULTY not in source, "Host source imports a strategy")
    node.query("vm/qfile", f"{EQUAL}/equal.gno", missing=True)
    node.query("vm/qfile", f"{FAULTY}/faulty.gno", missing=True)
    node.call(HOST, "OpenRound", 100, 6000, ADMIN, DEVELOPER)

    for realm in (EQUAL, FAULTY):
        node.deploy(CHAIN, realm, "developer")
    node.call(HOST, "Register", key="developer", error="AUTH_STRATEGY_REALM")
    node.call(EQUAL, "Register", key="developer")
    registration = node.render(HOST, f"strategy/{EQUAL}")
    contains(registration, f"strategy={EQUAL} identity=g1")
    contains(registration, "approved=false revision=1")
    require(f"identity={DEVELOPER}" not in registration, "EOA recorded as strategy identity")
    node.call(EQUAL, "Propose", 1, key="developer", error="UNAPPROVED_STRATEGY")
    node.call(FAULTY, "Register", key="developer")
    node.call(HOST, "SetApproval", EQUAL, "true", key="developer", error="AUTH_ADMIN")
    for realm in (EQUAL, FAULTY):
        node.call(HOST, "SetApproval", realm, "true")

    initial = node.render(HOST, "round/1")
    contains(initial, "open=true revision=1 policy=1 budget=100 remaining=100 max_bps=6000")
    contains(initial, "ledger=0,0")
    node.call(HOST, "SetShare", 1, 10000, key="developer", error="AUTH_ADMIN")
    node.call(FAULTY, "RequestPolicyChange", 1, 10000, error="AUTH_ADMIN")
    contains(node.call(FAULTY, "EditSnapshotCopy", 1, key="developer"), DEVELOPER)
    require(node.render(HOST, "round/1") == initial, "Direct calls or snapshot edit changed state")

    node.call(EQUAL, "Propose", 1, key="developer")
    node.call(HOST, "Execute", 1, 1, key="developer", error="AUTH_ADMIN")
    contains(node.render(HOST, "proposal/1/1"), "status=PENDING")
    require(node.render(HOST, "round/1") == initial, "Unauthorized execution changed state")
    node.call(HOST, "SetShare", 1, 6500)
    baseline = node.render(HOST, "round/1")
    contains(baseline, "open=true revision=2 policy=2 budget=100 remaining=100 max_bps=6500")

    def reject(proposal, code, previous_state):
        contains(node.call(HOST, "Execute", 1, proposal), code)
        receipt = node.render(HOST, f"proposal/1/{proposal}")
        contains(receipt, f"status=REJECTED reason={code} committed=0 execution_revision=0")
        require(node.render(HOST, "round/1") == previous_state, f"{code} changed protected state")

    reject(1, "STALE_POLICY", baseline)
    node.call(FAULTY, "Propose", 1, key="developer")
    contains(node.render(HOST, "proposal/1/2"), f"allocations={ADMIN}:40,{DEVELOPER}:61 status=PENDING")
    reject(2, "BUDGET_EXCEEDED", baseline)

    for _ in range(2):
        node.call(EQUAL, "Propose", 1, key="developer")
    node.call(HOST, "SetApproval", EQUAL, "false")
    reject(3, "STRATEGY_REVOKED", baseline)
    node.call(HOST, "SetApproval", EQUAL, "true")
    reject(4, "STALE_REGISTRATION", baseline)

    for _ in range(2):
        node.call(EQUAL, "Propose", 1, key="developer")
    pending = node.render(HOST, "proposal/1/5")
    contains(pending, f"allocations={ADMIN}:50,{DEVELOPER}:50 status=PENDING")
    contains(node.call(HOST, "Execute", 1, 5), '("OK" string)')
    receipt = node.render(HOST, "proposal/1/5")
    contains(receipt, "status=COMMITTED reason=OK committed=100 execution_revision=3")
    require(pending.split(" status=")[0] == receipt.split(" status=")[0], "Committed proposal changed")
    committed = node.render(HOST, "round/1")
    contains(committed, "open=false revision=3 policy=2 budget=100 remaining=0")
    contains(committed, "ledger=50,50")
    node.call(HOST, "Execute", 1, 5, error="PROPOSAL_FINALIZED")
    reject(6, "ROUND_CLOSED", committed)
    node.call(EQUAL, "Propose", 1, key="developer", error="ROUND_CLOSED")
    require(node.render(HOST, "proposal/1/5") == receipt, "Replay modified committed receipt")
    require(node.render(HOST, "round/1") == committed, "Replay modified protected state")
    require(node.query("vm/qfile", f"{HOST}/rewards.gno") == source, "Host source changed")
    url = f"{node.web}/{HOST.removeprefix('gno.land/')}:round/1"
    print(f"GET {url}", flush=True)
    with urlopen(url, timeout=10) as response:
        contains(response.read().decode(), "ledger=50,50")
    print("PASS: signed rewards feasibility checks", flush=True)


def run_dynamic(node):
    node.deploy(DYNAMIC, INTERFACE_HOST, "admin")
    node.query("vm/qfile", f"{INTERFACE_PROVIDER}/provider.gno", missing=True)
    node.deploy(DYNAMIC, INTERFACE_PROVIDER, "developer")
    node.call(INTERFACE_PROVIDER, "Register", key="developer")
    require(node.render(INTERFACE_HOST) == INTERFACE_PROVIDER, "Provider registration unavailable")
    result = node.call(INTERFACE_HOST, "ReadQuote")
    contains(result, "(7 int64)")
    # The foreign non-crossing method reports the host identity on this release.
    expected_context = f'("{INTERFACE_HOST}" string)'
    require(result.splitlines().count(expected_context) == 2,
            "Callback and host should both report the interface host identity")
    print("PASS: isolated dispatch worked and reported host realm identity", flush=True)


def main():
    for tool in ("gno", "gnokey", "gnodev", "git"):
        require(shutil.which(tool), f"{tool} is missing from PATH")
    root = Path(os.environ["GNOROOT"])
    require(run(["git", "-C", root, "rev-parse", "HEAD"]).strip() == COMMIT, "Unexpected GNOROOT commit")
    for tool in ("gno", "gnokey"):
        contains(run([tool, "version"]), VERSION)
    seed_source = root / "gno.land/pkg/integration/node_testing.go"
    seed = re.search(r'DefaultAccount_Seed\s*= "([^"]+)"', seed_source.read_text()).group(1)
    with tempfile.TemporaryDirectory(prefix="covenant-phase0-") as temp:
        sandbox = Path(temp)
        keyring = sandbox / "keys"
        for key, index, expected in (("admin", 0, ADMIN), ("developer", 1, DEVELOPER)):
            run(["gnokey", "add", "-home", keyring, "-recover", "-index", str(index),
                 "-insecure-password-stdin", key],
                stdin=f"{seed}\n{LOCAL_KEYRING_PASSWORD}\n{LOCAL_KEYRING_PASSWORD}\n")
            contains(run(["gnokey", "list", "-home", keyring]), expected)
        for name, check in (("rewards-node", run_rewards), ("interface-node", run_dynamic)):
            workdir = sandbox / name
            workdir.mkdir()
            with Devnet(workdir, keyring) as node:
                check(node)


if __name__ == "__main__":
    main()
