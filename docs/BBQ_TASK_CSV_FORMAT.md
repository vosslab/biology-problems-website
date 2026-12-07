# BBQ task CSV format

BBQ task CSV files under [task_files/](../task_files/) drive
`build_site.py`. Each row describes one generation task: which script to run,
which inputs to pass, and where the output belongs.

This document describes the column schema and how the `topic` column
resolves through the alias system defined in
[docs/TOPICS_METADATA_FORMAT.md](TOPICS_METADATA_FORMAT.md). For
operational usage of the runner, see
[BBQ_TASKS_USAGE.md](BBQ_TASKS_USAGE.md).

## Header row

CSVs use RFC 4180 fields with a header row and optional `#` comment lines.
The supported columns are:

| Column        | Required | Notes                                                              |
| ---           | ---      | ---                                                                |
| `subject`     | yes      | Canonical subject key (e.g. `biochemistry`).                       |
| `topic`       | yes      | Topic alias when defined; otherwise the canonical `topicNN`.       |
| `script`      | yes      | Path to the generator script, or a `script_aliases` key from settings. |
| `flags`       | no       | Extra CLI flags passed to the script (parsed with `shlex`).        |
| `input`       | no       | Path to the input YAML or other input file, if any.                |
| `notes`       | no       | Free-text comment; ignored by the runner.                          |
| `program`     | no       | Interpreter; defaults to `python3`.                                |
| `output`      | no       | Explicit output path; usually omitted (auto-derived).              |
| `output_file` | no       | Output basename; combined with the auto-derived output dir.        |
| `section`     | no       | ID of a section declared in the topic's metadata.                  |

The runner reads these columns in `load_tasks_csv` in
[bbq_config.py](../bioproblems_site/bbq_config.py); see the row loop near the
`csv.DictReader` block for the exact field handling.

The loader rejects missing or duplicate required columns, malformed active rows,
and files with no active task rows. Completely blank separator rows are ignored.
If an unrelated task file prevents repository-wide ownership checks, the build
skips orphan cleanup so uncertain configuration cannot remove generated content.

## Sections on topic pages

Set `section` to an ID from the topic's ordered `sections` list in
[TOPICS_METADATA_FORMAT.md](TOPICS_METADATA_FORMAT.md). Every bank produced by a
task row uses that section. Section order comes from the metadata, so you can
sort or move CSV rows freely. Blank cells leave those banks in **Other Problem
Sets** when the topic has assigned sections. If variants of the same generator
belong in different sections, supply their existing bank names in `output_file`
to distinguish their outputs.

Refresh assignments without regenerating banks:

```bash
source source_me.sh && python3 build_site.py -I -S genetics -T chromosomal_disorders --cli
```

## Subject and topic resolution

The `subject` column holds the canonical subject key. Subjects are not
aliased; the value must match a top-level key in
[topics_metadata.yml](../topics_metadata.yml).

The `topic` column holds the topic alias when the topic has one
defined. The runner calls
`bioproblems_site.topic_aliases.resolve_topic_key(subject, raw_topic, alias_map, source=csv_path, row_number=...)`
on every non-blank row. The resolver:

- Strips surrounding whitespace only (does not lowercase).
- Rejects empty cells, uppercase, and any character outside `[a-z0-9_]`.
- Looks the alias up under the row's `subject`. Returns the canonical
  `topicNN` on hit.
- For an aliased topic, raises if the author wrote the raw `topicNN`
  literal; the alias must be used instead.
- Raises with a precise message that names the CSV path, row number,
  subject, the offending cell, and (when possible) a suggestion or the
  list of available aliases for that subject.

Output paths use the resolved canonical id, not the alias:

```text
csv row:           biochemistry, amino_acids, ...
resolved topic:    topic03
output dir:        site_docs/biochemistry/topic03/
```

See [docs/TOPICS_METADATA_FORMAT.md](TOPICS_METADATA_FORMAT.md) for the
canonical-id vs alias rules and for the topic key contract.

## Path and script aliases from bbq_settings.yml

Cells in `script` and `input` may contain `{name}` placeholders that
expand against the `paths` and `script_aliases` maps in
  [bbq_settings.yml](../bbq_settings.yml).

Common path aliases:

| Placeholder    | Meaning                                              |
| ---            | ---                                                  |
| `{bp_root}`    | Root of the `biology-problems` problems tree.        |
| `{bp_order}`   | `{bp_root}/ordering`.                               |
| `{bp_match}`   | `{bp_root}/matching_sets`.                           |
| `{bp_mcs}`     | `{bp_root}/multiple_choice_statements`.              |

Common script aliases:

| Alias    | Resolves to                                                    |
| ---      | ---                                                            |
| `YMATCH` | A pair of YAML-to-BBQ scripts under `{bp_match}` (one row in, two scripts run). |
| `YORDER` | A pair of YAML-to-BBQ scripts under `{bp_order}`: native ordering and Sequence MC. |
| `YMCORDER` | `{bp_order}/yaml_mc_order_to_bbq.py` for Sequence MC only.     |
| `YMCS`   | `{bp_mcs}/yaml_mc_statements_to_bbq.py`.                       |
| `YMMS`   | `{bp_match}/yaml_make_match_sets.py`.                          |

A `script` cell that exactly matches a `script_aliases` key (for
example `YMATCH`) expands to the configured script (or list of
scripts). Otherwise the cell is treated as a path with `{...}`
expansion. This is implemented by `resolve_script_alias` and
  `apply_aliases` in [bbq_config.py](../bioproblems_site/bbq_config.py).

## Blank-row separator

A row whose `script` and `flags` cells are both empty is treated as a
visual separator and skipped at parse time. Use blank rows to group
related tasks (typically per topic) and keep the CSV scannable. The
resolver is never asked to validate the topic cell on a separator row.

## Comment lines

The task loader ignores any line starting with `#`. Add a standalone note or
prepend `#` to disable a task row. Existing `# comment` lines remain supported:

```csv
# Temporarily disabled while revising this question
subject,topic,script,flags,input,notes
#biochemistry,amino_acids,disabled.py,,,
biochemistry,amino_acids,active.py,,,
```

Comment lines may appear before the header, between tasks, or at the end of the file.
They do not need CSV fields or balanced quotes. Error messages and task row numbers
still refer to the original file lines. Put the prefix at the beginning of the line,
with no leading spaces. Text within a field is handled as ordinary CSV content.
Files must still contain a valid header and at least one active task row.

## Examples

The examples below mirror real rows in
[task_files/biochem_tasks1.csv](../task_files/biochem_tasks1.csv).

```csv
subject,topic,script,flags,input,notes
biochemistry,biomolecules,{bp_root}/biochemistry-problems/PUBCHEM/MACROMOLECULE_CATEGORIZE/which_macromolecule.py,,{bp_root}/biochemistry-problems/PUBCHEM/MACROMOLECULE_CATEGORIZE/simple_macromolecules.yml,
biochemistry,biomolecules,YMATCH,,{bp_match}/biochemistry/macromolecules.yml,
,,,,,
biochemistry,ph_buffers,{bp_root}/biochemistry-problems/buffers/Henderson-Hasselbalch.py,--mc --pH,,
biochemistry,ph_buffers,{bp_root}/biochemistry-problems/buffers/optimal_buffering_range.py,,,
,,,,,
biochemistry,amino_acids,{bp_root}/biochemistry-problems/PUBCHEM/AMINO_ACIDS/alanine_protonation_states.py,,,
```

Things to notice:

- The `topic` column uses aliases (`biomolecules`, `ph_buffers`,
  `amino_acids`), not `topic01`/`topic02`/`topic03`.
- `YMATCH` in the `script` column is a script alias from
  `bbq_settings.yml`; it expands into two scripts and the runner
  emits one task per expanded entry.
- `{bp_root}` and `{bp_match}` expand against the path aliases.
- Blank rows separate topic blocks for readability.

## CLI cross-reference

Task CSV aliases resolve to canonical `subject` plus `topicNN` keys. The unified
build uses that pair directly for downstream stages because `topicNN` repeats
across subjects.

## See also

- [docs/TOPICS_METADATA_FORMAT.md](TOPICS_METADATA_FORMAT.md) -- alias
  rules, topic key contract, hidden topics.
- [BBQ_TASKS_USAGE.md](BBQ_TASKS_USAGE.md) -- how to run the
  BBQ task runner end-to-end.
- [bbq_settings.yml](../bbq_settings.yml) --
  path and script alias definitions.
- [bbq_config.py](../bioproblems_site/bbq_config.py) -- CSV row loop and
  resolver wiring.
