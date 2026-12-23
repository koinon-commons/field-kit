# Limitations and honesty

- **Not validated on a real field campaign.** All tests and figures use SYNTHETIC data. The conflict rates in the figures are properties of the generators, not estimates of real survey disagreement.
- **Order dependence.** With disagreeing surveys the kept value follows survey order ([Properties](theory/properties.md)). Conflicts are always reported, but the tool cannot say which source is more reliable.
- **A conflict is not a correction.** The tool records disagreement. It does not resolve it, rank surveyors or estimate error.
- **No uncertainty.** `Quantity.std_dev` and similar fields from a survey are carried only as part of the stored object when a value is written; the tool computes none and combines none.
- **Only six fields are merged** (`MERGEABLE_FIELDS`). Other `Building` fields in a survey are ignored.
- **A structural class entered on the form is a single class at probability 1.0.** Classification uncertainty has to be entered by another route.
- **Location precision is fixed at 10 m on the form.** It is a default stated in the exported object, not a measurement of GPS accuracy.
- **No photos, no personal data, no authentication.** The form is a plain file; anyone with it can fill it in. There is no signature or integrity check on the export.
- **Tags depend on the survey file.** An export edited by hand can claim any tag; the merge trusts it as written.
- **No verdicts.** The tool issues no safety, occupancy or structural judgement and must not be presented as one.
- **Requires a side-by-side `koinon-schema` checkout** until that package is published.
- **No real-data example is shipped.** The survey and inventory files in `examples/` are SYNTHETIC. A real public building dataset that carries the six mergeable fields, a clear open licence compatible with Apache-2.0, and a size under a few megabytes was not found and verified, and field-kit records what a surveyor enters, so a public dataset would not exercise the form-to-merge route. Rather than adapt data of unclear fitness, the tool is documented with synthetic inputs only. A real example will be added only with its source URL, licence and retrieval date recorded.
