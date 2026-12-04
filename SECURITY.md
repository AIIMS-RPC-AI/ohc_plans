# Security

AIIMS CARE handles clinical records. Treat any weakness as serious.

## Reporting a vulnerability

**Don't open a public issue or Discussion.** All our repos are public.

Report it privately through GitHub: **[Report a vulnerability](https://github.com/AIIMS-RPC-AI/ohc_plans/security/advisories/new)**
in `ohc_plans` (the Security tab → "Report a vulnerability"), whichever repo it concerns. Include what is
affected, how to reproduce it with synthetic data, and the impact you expect.

The owner acknowledges the report and agrees a fix and a disclosure date with you.

## If a secret or real patient data was committed

1. Tell the owner privately at once.
2. Treat the secret as leaked: it must be **revoked and replaced**, not just deleted. Removing a commit doesn't
   remove it from forks, clones or caches.
3. Real patient data: the owner decides on history rewriting and on any notification AIIMS requires.

## In scope

Our repos: `ohc_plans`, the `vg_*` plugs and plugins, and our changes in the `care`, `care_fe` and `careui`
forks. A problem in upstream CARE itself is also reported to [ohcnetwork](https://github.com/ohcnetwork) under
their security policy, once the owner agrees.
