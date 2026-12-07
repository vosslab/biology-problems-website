# Plan: Sections for topic pages

## Goal and context

Make long topic pages easier to browse and give students a place to start practicing.
Pilot the layout on Chromosomal Disorders, where 22 problem sets shared one list.

## Design philosophy

Give readers a compact numbered contents list and one practice question ready to
use. Let them open the sections they need and use chapter, section, and set numbers
to refer to individual problem sets.

## Scope

- Add an optional section key to each task row and store section titles and order
  with topic metadata. Keep CSV row order independent of page order.
- Group existing banks without changing their public links. Keep unassigned banks
  visible and report conflicting assignments with their source rows.
- Open the relevant section when following a saved link or advancing during practice.
  Open all sections in the absence of JavaScript.

## File scope

| Area | Change |
| --- | --- |
| Task inventory and topic metadata | Introduce optional assignments and pilot five sections. |
| Topic rendering and styles | Generate the contents list, section headings, and disclosures. |
| Browser behavior | Reveal link targets and advance across section boundaries. |
| Maintainer docs | Explain section assignment and index-only refresh. |

## Milestones

| M | Title | Summary | Goal |
| --- | --- | --- | --- |
| 1 | Map the banks | Resolve section ownership using the existing bank matcher. | CSV reordering preserves placement. |
| 2 | Render the pilot | Group the 22 banks and connect navigation and practice. | Existing bank URLs still reach their targets. |
| 3 | Verify the result | Run Python, MkDocs, and Chromium checks and review both themes. | Readers can browse, practice, and download from each group. |

*Plan created with `vosslab-skills:medium-plan-drafter`.*
