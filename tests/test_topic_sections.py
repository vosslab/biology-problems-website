"""Section placement follows stable bank ownership and editorial ordering."""

from pathlib import Path

import pytest

import bioproblems_site.metadata as metadata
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
		metadata.TopicSection("special", "Special"),
		metadata.TopicSection("general", "General"),
		metadata.TopicSection("unused", "Unused"),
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


def test_group_banks_places_listed_banks_first(
	tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
	folder = tmp_path / "genetics" / "topic09"
	folder.mkdir(parents=True)
	banks = [folder / f"bbq-family-{name}-questions.txt" for name in ("a", "b", "c", "d")]
	for bank in banks:
		bank.touch()
	settings = tmp_path / "topics.yml"
	settings.write_text(
		"genetics:\n"
		"  title: Genetics\n"
		"  description: Practice\n"
		"  topics:\n"
		"    topic09:\n"
		"      title: Chromosomal Disorders\n"
		"      description: Practice\n"
		"      sections:\n"
		"        - id: general\n"
		"          title: General\n"
		"          bank_order: [bbq-family-d-questions.txt, bbq-family-b-questions.txt]\n",
		encoding="utf-8",
	)
	topic = metadata.load_metadata_file(str(settings))["genetics"].topics[0]
	tasks = [{
		"script": "/family.py", "output": "", "output_dir": str(folder),
		"section": "general", "task_file": "tasks.csv", "_csv_row_number": 2,
	}]
	monkeypatch.setattr(topic_sections, "get_topic_sections", lambda _folder: topic.sections)
	monkeypatch.setattr(topic_sections.bbq_workflow, "load_scoped_tasks", lambda _scope: tasks)
	expected_banks = [str(banks[index]) for index in (3, 1, 0, 2)]
	assert topic_sections.group_banks(str(folder), [str(bank) for bank in banks]) == [
		("general", "General", expected_banks),
	]
