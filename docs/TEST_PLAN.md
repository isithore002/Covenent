# Test plan

Run the pinned Gno formatting, lint, unit, and filetests from `chain/`. The unit suites cover policy boundaries, deterministic allocation generation, copied input/output values, balance overflow, and proposal record recovery. The SDK filetest asserts the VM’s deterministic rounding output.

Run `tests/integration/run_phase1.py protocol` for signed development-chain deployment and operation. It deploys the host before strategies, probes immediate caller and copy boundaries, runs accepted and rejected proposals, and checks both host ledgers and native Gnoweb. The controlled faulty strategy and the separate `tests/adversarial` probe are local demonstration fixtures.

Run `tests/integration/run_phase1.py rollback` for a fresh chain with a generated post-write fault in a temporary copy of the host engine. Run the `baseline` suite to replay Phase 0 directly from the Git checkpoint.

Log and report Gno test functions, filetests, named signed check groups, generated cases, and transaction totals separately. The next testing phase should exercise saturation of every lifetime table, policy and eligibility churn at scale, resource limits and upgrades, more Gno crossing shapes, and the full authenticated public deployment run. [Phase 1 matrix](../reports/phase1/TEST_MATRIX.md)
