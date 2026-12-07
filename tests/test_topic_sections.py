"""Section placement follows stable bank ownership and editorial ordering."""

from pathlib import Path

import pytest

import bioproblems_site.topic_sections as topic_sections


def test_group_banks_ignores_row_order_and_uses_specific_ownership(
	tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
	folder = tmp_path / "genetics" / "topic09"
	folder.mkdir(parents=True)
	first = folder / "bbq-family-one-questions.txt"
	second = folder / "bbq-family-two-questions.txt"
	other = folder / "bbq-unassigned-questions.txt"
	for bank in (first, second, other):
		bank.touch()
	tasks = [
		{
			"script": "/family.py", "output": "", "output_dir": str(folder),
			"section": "general", "task_file": "tasks.csv", "_csv_row_number": 2,
		},
		{
			"script": "/family.py", "output": str(second), "output_dir": str(folder),
			"section": "special", "task_file": "tasks.csv", "_csv_row_number": 3,
		},
	]
	monkeypatch.setattr(topic_sections, "get_topic_sections", lambda _folder: (
		("special", "Special"), ("general", "General"), ("unused", "Unused"),
	))
	monkeypatch.setattr(topic_sections.bbq_workflow, "load_scoped_tasks", lambda _scope: tasks)
	banks = [str(first), str(second), str(other)]
	expected = [
		("special", "Special", [str(second)]),
		("general", "General", [str(first)]),
		("other-problem-sets", "Other Problem Sets", [str(other)]),
	]
	assert topic_sections.group_banks(str(folder), banks) == expected
	tasks.reverse()
	assert topic_sections.group_banks(str(folder), banks) == expected
	tasks[0]["output"] = ""
	with pytest.raises(ValueError, match=r"conflicting section assignments: .*tasks.csv:3.*tasks.csv:2"):
		topic_sections.group_banks(str(folder), banks)
