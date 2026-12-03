# Standalone collaborator pair-review survey

Date: 2026-12-03. State: offline package prepared and validated; no distribution or scientific adoption performed.

The user requested a standalone survey that collaborators can complete on their own computers. [Distributable ZIP](../../../outputs/extra4-pair-survey-v1.zip), [local survey](../../../outputs/extra4-pair-survey-v1/index.html), [instructions](../../../outputs/extra4-pair-survey-v1/START_HERE.txt).

The approximately 65 MB ZIP contains 290 files, including 283 byte-identical evidence images. It preserves all 113 pair assessments, 133 participating unit records and the 16 held clusters outside those comparisons. It embeds the data and uses relative local asset links, with no web-server, Python, Phy, Kilosort or network dependency. The original survey and frozen scientific results are unchanged. The original shank0 fallback HTML evidence links are replaced with the corresponding accepted-unit images; no project-dependent report links remain.

Recipients extract the entire archive, open `index.html` in a current desktop browser, enter their name or unique initials, review and download decisions JSON. They return only that small JSON file to Yuchang through their agreed communication channel. No responses are transmitted automatically. Downloaded JSON can be reloaded to resume; browser storage is best-effort. Partial assessments are allowed, with untouched entries remaining unanswered.

## Independent-review behavior

Prior recommendations, reasons and current dispositions are hidden initially. A deliberate Reveal prior judgments action records a timestamp in the response. This is **not a formally blinded study**: historical figures may contain earlier context, and supporting JSON/CSV files retain prior judgments. The page cannot track viewing those files outside the interface. Reviewers should record/export their initial assessment before revealing judgments if maintaining an independent first assessment is important.

Exports retain the source report ID, package ID, reviewer, unique review-session ID and reveal timestamp, alongside pair/unit decisions, notes and reconciliation warnings. Filenames include reviewer and session identity. Start a new reviewer resets choices, identity and reveal state after a confirmation; first export the previous review. The package contains no existing responses. Do not combine reviewers by loading one person's JSON as another's starting point.

Merges, new unit acceptance and exposure policy remain separate decisions. The survey changes no source labels/events and applies no scientific adoption. Returned files should be preserved individually, then compared for agreement and unresolved pair/group conflicts before changes to a versioned release.

## Validation and provenance

`scripts/package_pair_survey.py` builds the package from the validated survey. It refuses an existing completed package/archive, while allowing recovery of an incomplete asset-only copy. `scripts/validate_packaged_pair_survey.py` extracted the final ZIP into a new location and checked every manifest entry, all 387 dynamic evidence references, static HTML links and CSV spatial links, ZIP integrity and source-image hashes. No external runtime dependencies were found. [Checks](../../../results/extra4/pair-package-validation02/checks.json).

`scripts/test_packaged_pair_survey.cjs` reuses the original isolated survey contracts and additionally tests required reviewer identity, reviewer-qualified download filenames, session identity, persisted reveal timestamp, blank new-reviewer reset and package mismatch rejection. Export/import, invalid-file rejection, merge-chain conflicts and storage-denied fallback passed. These are JavaScript/DOM-contract tests; actual browser rendering/download integration was not verified because local-file browser preview was previously blocked. [Provenance](../../../configs/extra4_collaborator_survey.v1.json).

Next: distribute the ZIP, collect each reviewer's JSON independently, then reconcile responses. HR3–HR5 and the broader held-unit roadmap remain pending. No commit/push or messages to collaborators were performed. Generated ZIP/assets are ignored by Git and require separate preservation.
