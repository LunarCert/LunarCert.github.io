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
