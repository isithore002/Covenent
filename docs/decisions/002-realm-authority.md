# ADR 002 — Immediate caller identity and value boundaries

**Status:** Accepted for Phase 0.

Gno crossing entry points accept `cur realm`. A strategy crosses explicitly with `cross(cur)`. The host uses `cur.Previous()` to identify the immediate caller, verifies the exact realm path at strategy operations, and requires the stored administrator’s direct user call for protected operations. The host uses package initialization context to capture the deployer once.

The ABI exchanges bounded values. The host retains ledger handles and keeps all proposal and round references private. Using a runtime interface with a benign concrete implementation can demonstrate dispatch mechanics. Authority for arbitrary registered implementations still depends on VM rules about declaration-site borrowing, storage-site borrowing, and callbacks. [Gno security guide](https://docs.gno.land/resources/gno-security-guide/)
