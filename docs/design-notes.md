# Design notes

Why the tool is shaped the way it is.

- **The form's field list is generated from `Building.model_fields`**, excluding the bookkeeping fields `field_provenance` and `field_history`, so the form and the schema stay synchronised. A test fails if they drift.
- **Conflicts go to a separate `conflicts.json`** next to the merged inventory. The conflicting inventory value is left unchanged until a human resolves it, because choosing silently would hide exactly the information a survey campaign exists to find.
- **No averaging and no scoring.** Merging two numbers into a mean would manufacture a value nobody observed and would need an uncertainty model the tool does not have.
- **Tags are never upgraded** (see [Provenance](theory/provenance.md)): a merge cannot make a simulated value look measured.
- **One HTML file with inline script** rather than an app: it installs nowhere, works offline, and can be audited by reading it.
- **Photos and personal data are out of scope** for this version, which keeps the form a data-minimal instrument.
- **Empty fields are omitted, not zero.** Zero storeys would be invalid and zero occupancy would be a claim.
- **Alpha-tag history.** Tags `v0.1.0-alpha.1`, `v0.1.0-alpha.2` and `v0.1.0` mark the form generator, the last pre-gate code commit and the first gated release; see the [changelog](changelog.md).
