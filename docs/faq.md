# FAQ

**Does it need internet?** No. The form is one offline file and the CLI reads and writes local files.

**Can I use it on a phone?** The form is designed for phone browsers (large inputs, no install). The merge runs on a computer with Python 3.12.

**What happens if two people survey the same building?** The first merged value becomes the `MEASURED` one; the second, if it differs, is recorded as a conflict. If it is equal, nothing happens.

**Why did my value not replace the inventory value?** The inventory field was `MEASURED` and yours differed. Check `--conflicts-out`.

**Can I force an overwrite?** Not through the tool. Edit the inventory JSON deliberately, then re-merge.

**Why is my survey value tagged `SYNTHETIC`/`ASSUMED` and not `MEASURED`?** The survey file carried that tag, and tags are never upgraded.

**Does it store photos or names?** No. Both are out of scope.

**Where did the old value go when it was replaced?** `field_history[field]` on the building.

**Does re-running a merge duplicate anything?** No; merging the same survey twice is a no-op (criterion F3).

**Can it tell me if a building is safe?** No. It issues no verdicts.

**Why is the figure data SYNTHETIC?** There is no public real survey campaign shipped with the repo, and inventing real-looking data would mislead. Figures show the behaviour of the code only.
