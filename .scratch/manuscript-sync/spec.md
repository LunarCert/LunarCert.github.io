# Synchronize the LunarCert project page

Update the standalone website from the current manuscript in `my_revision/ieee_manuscript.tex`.

- Match the abstract, interval-admission method, benchmark settings, main table, and statistical interpretation.
- Include the adapted external baseline and the current supporting studies and manuscript figures.
- Align existing replay cards with the frozen nonempty-plan reporting correction by case and seed.
- Keep source provenance, check local links/media and manuscript values, and verify desktop/mobile rendering and video behavior.
- Commit source and compact evidence after validation. Preview artifacts remain local.

## Comments

2026-11-23: The manuscript is the publication authority. Older playbook summary numbers and the package-local website contain superseded values. Historical experiment files are preserved.

2026-11-23: Completed. Abstract and both result tables match the current manuscript; ten replay cards use the frozen correction. The framework PNG beside the manuscript was stale, so all five web figures were exported directly from the PDF assets used by LaTeX at 200 dpi. Export hashes and sources are in sources.json.

Validation: run `python .scratch/manuscript-sync/check_content.py` from the website root with the recorded manuscript checkout available. No build step is needed for this static site. Content checks, desktop/mobile browser checks, local media loading, and replay playback passed. Source review and focused screenshots verified the updated layout. Preview captures are ignored under output/playwright/.

The manuscript and response letters are unchanged; their compilation and cumulative response-PDF workflow are outside this website-only update. Publication has not been pushed to the remote repository.

2026-12-11: The public repository and deployed page still used the 2026-09-02
version (1.93 plan adoptions and a 61% reduction), while the local page already
included the revised nonempty-plan counts, external baseline and interval rule.
The author explicitly requested the remaining content updates and publication.

The abstract now matches the current manuscript. Timing is explicitly limited
to the ten first-epoch tasks (seed 20260801); the supporting studies specify the
shared 72-h dwell inputs, separate resource settings and the 96-kWh reserve for
the 480-kWh budget. Method conditions and the upon-acceptance code release are
stated directly. Main and scale tables, ten replay cards, all five paper figures
and 21 videos retain their verified evidence.

The content checker now handles individual revision macros in the abstract and
checks the added scope statements. Source hashes and content evidence are
refreshed. Focused Playwright checks cover 1440-, 390- and 320-px viewports;
the independent timing paragraph and expanded mobile resource study show no
clipping or overlap. Existing media behavior checks remain applicable because
the stylesheet, JavaScript and video assets are unchanged.
