---
id: demo-operations
order: 30.5
title: "Demo Operations"
status: drafting
authority: authoritative
depends_on: [operations-overview, tenancy-and-binding, evidence-and-lineage]
governing_sources:
  - Odoo Enterprise Subscription (operations)
  - Demo-Estate Simulator Requirements (implementation)
  - The Controller Operating Model, Demo section (development)
  - bc-demo README.md and ops/RUNBOOK.md (the estate's own authority, DEC-ec1991)
governing_adrs:
  - DEC-ec1991 (Demo documentation split: the estate's authority lives in bc-demo; bc-docs holds the platform's view and the rules on shared assets)
  - DEC-8b17b1 (D561 — Demo estates, not pilots: few deep flagships, Odoo base, one install per estate)
  - DEC-40b510 (D566 — Demo-estate simulator v2 as a product in bc-demo)
  - DEC-771baf (Tenant database architecture; platform-to-tenant one-way dependency)
  - DEC-1918d0 (Database rules; per-tenant SQL isolation)
errata_referenced: []
v2_sources: []
diagrams: []
---

# Demo Operations

The demo is BareCount's permanent sales surface. It is a demo tenant on the same rails as a paying customer. Its source is an Odoo Enterprise world that posts through Odoo's own application layer. BareCount is the product being shown; the Odoo world is only the evidence that BareCount's numbers come from a real operational system.

This chapter holds the rules that bind the platform and the operator whatever demo estate exists. It does not describe the estate. Under the placement rule of [DEC-ec1991](../governance/adrs/ADR-ec1991.md), a fact that changes when the estate changes lives in bc-demo, and this chapter names the bc-demo file that holds it.

The earlier version of this chapter described the `apex` tenant on a SAP S/4HANA reader chain ([DEC-076521](../governance/adrs/ADR-076521.md), superseded through the legacy-doctrine register [DEC-b390ef](../governance/adrs/ADR-b390ef.md)). That premise is retired; the chapter is kept, unchanged, as [Demo Operations (apex / SAP premise, archived)](../archive/operations/demo-operations-apex-sap.md).

## Where the demo's facts live

| What you need | Where it lives |
|---|---|
| The estate: worlds, hosts, containers, ports, build steps, gates | bc-demo `README.md` and `ops/RUNBOOK.md` |
| How a world is built: the Foundry model, the authority over every generated file ([DEC-39514f](../governance/adrs/ADR-39514f.md)) | bc-demo `sources/odoo19ee/foundry/worlds.py` and each world's package under `sources/odoo19ee/demos/` |
| Starting and stopping the demo box on AWS | bc-demo `ops/aws/U4-AWS-RUNBOOK.md`; on the Mac, `~/bc-stack/odoo.sh up`, `down` and `status` |
| The pinned Odoo image | bc-demo `ops/mac/source-image.lock.json` (see "One Odoo version across the estates" below) |
| The next world's design | Its folder under bc-demo `sources/odoo19ee/demos/`; bc-docs records only what the platform observes of it once it serves (DEC-ec1991, placement rule 4) |
| The one Enterprise licence and the database it is bound to | [Odoo Enterprise Subscription](odoo-enterprise-subscription.md) |
| What the simulator must do, and the disposition of each requirement | [Demo-Estate Simulator Requirements](../implementation/demo-estate-simulator-requirements.md) |
| The Demo controller's charter | [The Controller Operating Model](../development/the-controller-operating-model.md), Demo section |

## Hard contracts

These hold for every estate. A breach is a defect of the highest severity.

| Contract | Why |
|---|---|
| **No real client data, ever.** A demo world is built from generated data only. | The demo is shown to prospects. The tenant database architecture ([DEC-771baf](../governance/adrs/ADR-771baf.md), [DEC-1918d0](../governance/adrs/ADR-1918d0.md)) isolates every tenant, and marketing material is never drawn from a production tenant. |
| **The world posts through Odoo's own application layer.** No raw SQL writes into a world's database. | The numbers a prospect sees must be ones Odoo itself posted, so that BareCount's observation of them is the same as for a real customer. |
| **BareCount observes the world the way it observes a customer.** It reads through readers and admission. Nothing writes into a tenant's or the platform's evaluated objects from the demo side. | The chain shown in the demo must be the real chain, not a reconstruction (Invariant VI, evidence is emitted, not inferred). |
| **No reads across tenant boundaries.** No marketing or demo tool reads a tenant other than the demo tenant. | The permanent demo invariant: client data access is denied by design, not by policy. |
| **The licensed database is never dropped, recreated or copied into service.** | One subscription is bound to one database UUID. The rules are in [Odoo Enterprise Subscription](odoo-enterprise-subscription.md). |
| **At most one active internal user per world.** | Each further user is a billable seat once a database is activated (Odoo Enterprise Subscription). |
| **The demo box runs only on demand.** It is stopped when no step needs it. | Cost, and the licence rules above. |

## One Odoo version across the estates

Every demo estate runs the same pinned Odoo version. Today that is Odoo 19 Enterprise. The fleet doctrine ([DEC-8b17b1](../governance/adrs/ADR-8b17b1.md)) expects more than one flagship estate over time, one per domain and geography. If each estate drifted to its own Odoo build, every Odoo behaviour the Foundry and the readers account for would have to be tracked once per estate.

- **The pin.** The image identity (tag, config digest, ordered layer digests, architecture) is pinned once, in bc-demo `ops/mac/source-image.lock.json`. Every estate and every host runs that identity. The move tooling refuses an image whose identity does not match the lock. This chapter does not copy the values; the lock file is the authority.
- **An upgrade is a fleet act, never a per-estate act.** It covers Odoo's own version changes and its security advisories. It is one change in bc-demo that moves the pin. Every estate is then brought to the new image before any of them serves again.
- **What an upgrade keeps.** The licensed database keeps its `database.uuid` and its subscription through the upgrade. It is never dropped and recreated to get onto the new image (Odoo Enterprise Subscription, rule 1). The one-user rule and the on-demand rule hold through the upgrade.
- **What an upgrade proves.** Each estate's build gates run again on the new image before it serves. If a gate fails, the estate stays held on the old image, and no estate serves the new version until all of them have passed. bc-demo has no written upgrade procedure yet. Until it has one, an upgrade is prepared as a reviewed design in bc-demo before any step runs.
- **Who acts.** The Demo controller prepares the change. Starting the AWS box, any cloud change and the merge each need the operator's recorded go, as for any other demo act.

## Cross-references

- [Odoo Enterprise Subscription](odoo-enterprise-subscription.md): the licensed database and its rules
- [Demo-Estate Simulator Requirements](../implementation/demo-estate-simulator-requirements.md): the requirements and disposition registers
- [DEC-ec1991](../governance/adrs/ADR-ec1991.md): what lives in bc-demo and what lives in bc-docs
- [DEC-8b17b1](../governance/adrs/ADR-8b17b1.md): the demo-estates doctrine
- [Demo Operations (apex / SAP premise, archived)](../archive/operations/demo-operations-apex-sap.md): the earlier chapter, historical reference only
