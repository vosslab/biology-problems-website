"""Place existing question banks into editorial sections."""

from pathlib import Path

import bioproblems_site.bbq_outputs as bbq_outputs
import bioproblems_site.bbq_workflow as bbq_workflow
import bioproblems_site.git_paths as git_paths
import bioproblems_site.metadata as metadata
from bioproblems_site.build_contracts import BuildScope
from bioproblems_site.topic_metadata import get_topic_sections


def group_banks(topic_folder: str, bbq_files: list[str]) -> list[tuple[str, str, list[str]]]:
	"""Return nonempty sections in metadata order, or one flat group."""
	folder = Path(topic_folder)
	sections = get_topic_sections(topic_folder)
	tasks = bbq_workflow.load_scoped_tasks(BuildScope(subject=folder.parent.name, topic=folder.name))
	if not sections:
		return [("", "", bbq_files)]

	banks = {Path(file).resolve(): file for file in bbq_files}
	claims: dict[Path, list[tuple[tuple[bool, int], str, str]]] = {}
	for task in tasks:
		outputs = {path.resolve() for path in bbq_workflow.expected_output_paths(task)}
		prefixes, _suffixes = bbq_outputs.build_output_patterns(task)
		location = f"{git_paths.display_path(task['task_file'])}:{task['_csv_row_number']}"
		for path in outputs & banks.keys():
			specificity = max((len(prefix) for prefix in prefixes if path.name.startswith(prefix)), default=0)
			priority = (bool(task["output"]), specificity if not task["output"] else 0)
			claims.setdefault(path, []).append((priority, task["section"], location))

	groups: dict[str, list[str]] = {}
	for path, bank in banks.items():
		key = ""
		if path in claims:
			best = max(priority for priority, _, _ in claims[path])
			owners = [(section, row) for priority, section, row in claims[path] if priority == best]
			keys = {section for section, _ in owners}
			if len(keys) > 1:
				rows = ", ".join(f"{row} ({section or 'unassigned'})" for section, row in owners)
				raise ValueError(f"{path.name} has conflicting section assignments: {rows}")
			key = keys.pop()
		groups.setdefault(key, []).append(bank)

	if not any(groups):
		return [("", "", bbq_files)]
	result = []
	for section in sections:
		section_banks = groups.get(section.key)
		if not section_banks:
			continue
		if section.bank_order:
			positions = {name: position for position, name in enumerate(section.bank_order)}
			section_banks.sort(key=lambda bank: positions.get(Path(bank).name, len(positions)))
		result.append((section.key, section.title, section_banks))
	if "" in groups:
		result.append((metadata.OTHER_SECTION_ID, "Other Problem Sets", groups[""]))
	return result
