#!/usr/bin/env python3
"""
add_questions.py -- Ingest new practice questions (e.g. from Udemy) into the
SAA-C03 question bank, keeping both content_data.py (backend) and
aws-saa-study.html (standalone app) in sync.

Usage:
    python add_questions.py questions_incoming/example.json
    python add_questions.py questions_incoming/my_batch.json --dry-run

Input format: a JSON file containing a list of objects shaped like:
{
    "question": "...",                 # required, non-empty string
    "options": ["...", "...", "...", "..."],  # required, 4+ non-empty strings
    "correct_index": 0,                 # required if multiple=false, 0-based index into options
    "correct_indices": [0, 2],          # required if multiple=true, list of 2+ 0-based indices
    "explanation_en": "...",            # required, non-empty string
    "explanation_es": "...",            # required, non-empty string
    "domain": "SEC",                    # required, one of SEC/RES/PERF/COST
    "module": "udemy-import",           # optional, defaults to "udemy-import"
    "why": "...",                       # optional, markdown bullet explanation
    "refs": "...",                      # optional, reference link/text
    "multiple": false                   # optional, defaults to false. Set true for "select N" questions
}

See questions_incoming/example.json for a working sample.

The script:
  1. Validates every entry and reports clear errors for malformed ones
     (rejected entries are skipped, valid ones are still added).
  2. Assigns new sequential IDs in the "UDEMY-Q<n>" namespace, continuing
     after the highest existing UDEMY-Q number found in content_data.py
     (or starting at 1 if none exist yet).
  3. Appends the new questions to QUESTIONS_DATA in content_data.py AND to
     the matching `const QUIZ=[...]` array in aws-saa-study.html, in one run.
  4. Prints a summary: how many were added, the final total count in each
     file, and any rejected entries with reasons.

Run with --dry-run to validate and preview without writing any files.
"""

import argparse
import ast
import json
import re
import sys
from pathlib import Path

VALID_DOMAINS = {"SEC", "RES", "PERF", "COST"}
OPTION_LETTERS = "ABCDEFGHIJ"

BACKEND_DIR = Path(__file__).resolve().parent
CONTENT_DATA_PATH = BACKEND_DIR / "content_data.py"
HTML_PATH = BACKEND_DIR.parent / "aws-saa-study.html"

ID_PREFIX = "UDEMY-Q"
DEFAULT_SOURCE_PY = "udemy"
DEFAULT_SOURCE_JS = "udemy"
DEFAULT_MODULE = "udemy-import"


class ValidationError(Exception):
    pass


def validate_entry(entry, index):
    """Validate one raw incoming entry. Raises ValidationError with a clear
    message on the first problem found."""
    if not isinstance(entry, dict):
        raise ValidationError(f"entry #{index}: expected a JSON object, got {type(entry).__name__}")

    question = entry.get("question")
    if not isinstance(question, str) or not question.strip():
        raise ValidationError(f"entry #{index}: 'question' must be a non-empty string")

    options = entry.get("options")
    if not isinstance(options, list) or len(options) < 4:
        raise ValidationError(f"entry #{index}: 'options' must be a list with 4 or more entries")
    for i, opt in enumerate(options):
        if not isinstance(opt, str) or not opt.strip():
            raise ValidationError(f"entry #{index}: option #{i} must be a non-empty string")
    if len(options) > len(OPTION_LETTERS):
        raise ValidationError(f"entry #{index}: too many options (max {len(OPTION_LETTERS)})")

    multiple = entry.get("multiple", False)
    if not isinstance(multiple, bool):
        raise ValidationError(f"entry #{index}: 'multiple' must be a boolean if provided")

    if multiple:
        correct_indices = entry.get("correct_indices")
        if not isinstance(correct_indices, list) or len(correct_indices) < 2:
            raise ValidationError(
                f"entry #{index}: 'correct_indices' must be a list of 2+ integers when 'multiple' is true"
            )
        for ci in correct_indices:
            if not isinstance(ci, int) or isinstance(ci, bool):
                raise ValidationError(f"entry #{index}: every entry in 'correct_indices' must be an integer")
            if not (0 <= ci < len(options)):
                raise ValidationError(
                    f"entry #{index}: 'correct_indices' value {ci} out of range for {len(options)} options"
                )
        if len(set(correct_indices)) != len(correct_indices):
            raise ValidationError(f"entry #{index}: 'correct_indices' must not contain duplicates")
        correct_index_list = sorted(set(correct_indices))
    else:
        correct_index = entry.get("correct_index")
        if not isinstance(correct_index, int) or isinstance(correct_index, bool):
            raise ValidationError(f"entry #{index}: 'correct_index' must be an integer")
        if not (0 <= correct_index < len(options)):
            raise ValidationError(
                f"entry #{index}: 'correct_index' {correct_index} out of range for {len(options)} options"
            )
        correct_index_list = [correct_index]

    explanation_en = entry.get("explanation_en")
    if not isinstance(explanation_en, str) or not explanation_en.strip():
        raise ValidationError(f"entry #{index}: 'explanation_en' must be a non-empty string")

    explanation_es = entry.get("explanation_es")
    if not isinstance(explanation_es, str) or not explanation_es.strip():
        raise ValidationError(f"entry #{index}: 'explanation_es' must be a non-empty string")

    domain = entry.get("domain")
    if domain not in VALID_DOMAINS:
        raise ValidationError(
            f"entry #{index}: 'domain' must be one of {sorted(VALID_DOMAINS)}, got {domain!r}"
        )

    module = entry.get("module", DEFAULT_MODULE)
    if not isinstance(module, str) or not module.strip():
        raise ValidationError(f"entry #{index}: 'module' must be a non-empty string if provided")

    why = entry.get("why")
    if why is not None and not isinstance(why, str):
        raise ValidationError(f"entry #{index}: 'why' must be a string or null if provided")

    refs = entry.get("refs")
    if refs is not None and not isinstance(refs, str):
        raise ValidationError(f"entry #{index}: 'refs' must be a string or null if provided")

    source = entry.get("source", DEFAULT_SOURCE_PY)
    if not isinstance(source, str) or not source.strip():
        raise ValidationError(f"entry #{index}: 'source' must be a non-empty string if provided")

    return {
        "question": question.strip(),
        "options": [o.strip() for o in options],
        "correct_index_list": correct_index_list,
        "explanation_en": explanation_en.strip(),
        "explanation_es": explanation_es.strip(),
        "domain": domain,
        "module": module.strip(),
        "multiple": multiple,
        "why": why.strip() if why else None,
        "refs": refs.strip() if refs else None,
        "source": source.strip(),
    }


def load_current_questions():
    """Parse content_data.py safely (ast + exec of its own AST) to get the
    current QUESTIONS_DATA list without re-executing arbitrary file I/O."""
    source = CONTENT_DATA_PATH.read_text(encoding="utf-8")
    tree = ast.parse(source, filename=str(CONTENT_DATA_PATH))
    namespace = {}
    exec(compile(tree, str(CONTENT_DATA_PATH), "exec"), namespace)
    return namespace["QUESTIONS_DATA"], source


def next_ids(current_questions, count):
    max_n = 0
    pattern = re.compile(rf"^{re.escape(ID_PREFIX)}(\d+)$")
    for q in current_questions:
        m = pattern.match(q.get("id", ""))
        if m:
            max_n = max(max_n, int(m.group(1)))
    return [f"{ID_PREFIX}{max_n + i}" for i in range(1, count + 1)]


def build_py_dict_literal(new_id, entry):
    letters = OPTION_LETTERS[: len(entry["options"])]
    options = [{"id": letters[i], "text": entry["options"][i]} for i in range(len(entry["options"]))]
    correct = [letters[i] for i in entry["correct_index_list"]]
    record = {
        "id": new_id,
        "domain": entry["domain"],
        "module": entry["module"],
        "source": entry.get("source", DEFAULT_SOURCE_PY),
        "question": entry["question"],
        "options": options,
        "correct": correct,
        "multiple": entry["multiple"],
        "explanation": entry["explanation_en"],
        "explanation_es": entry["explanation_es"],
        "why": entry["why"],
        "refs": entry["refs"],
    }
    return repr(record)


def js_template_literal(text):
    # Mirrors the JS template-literal strings already used in the HTML file:
    # escape backslashes, backticks and ${ interpolation markers.
    escaped = text.replace("\\", "\\\\").replace("`", "\\`").replace("${", "\\${")
    return f"`{escaped}`"


def js_string_or_null(text):
    if text is None:
        return "null"
    return js_template_literal(text)


def build_js_object_literal(new_id, entry):
    opts_js = ",".join(js_template_literal(o) for o in entry["options"])
    parts = [
        f"id:{js_template_literal(new_id)}",
        f"mod:{js_template_literal(entry['module'])}",
        f"d:{js_template_literal(entry['domain'])}",
        f"src:{js_template_literal(entry.get('source', DEFAULT_SOURCE_JS))}",
        f"q:{js_template_literal(entry['question'])}",
        f"opts:[{opts_js}]",
        f"c:[{','.join(str(i) for i in entry['correct_index_list'])}]",
        f"multiple:{'true' if entry['multiple'] else 'false'}",
        f"expEn:{js_template_literal(entry['explanation_en'])}",
        f"expEs:{js_template_literal(entry['explanation_es'])}",
        f"why:{js_string_or_null(entry['why'])}",
        f"refs:{js_string_or_null(entry['refs'])}",
    ]
    return "{" + ",".join(parts) + "}"


def _find_matching_bracket(text, open_pos):
    """Given the index of an opening '[' in `text`, return the index of its
    matching closing ']', respecting quoted strings (so brackets inside
    string literals are ignored). Uses a plain character scan, since ast
    column offsets are UTF-8 byte offsets and this file contains non-ASCII
    text, which would misalign with Python string indices."""
    depth = 0
    i = open_pos
    in_str = None
    escape = False
    n = len(text)
    while i < n:
        ch = text[i]
        if in_str is not None:
            if escape:
                escape = False
            elif ch == "\\":
                escape = True
            elif ch == in_str:
                in_str = None
        else:
            if ch in ("'", '"'):
                in_str = ch
            elif ch == "[":
                depth += 1
            elif ch == "]":
                depth -= 1
                if depth == 0:
                    return i
        i += 1
    raise RuntimeError("unbalanced brackets while scanning for QUESTIONS_DATA's closing ']'")


def append_to_content_data(source_text, new_records_literals):
    """Insert new dict literals at the end of the QUESTIONS_DATA list, right
    before its closing ']'. content_data.py may contain other top-level
    assignments after QUESTIONS_DATA (e.g. FLASHCARDS_DATA), so the exact
    closing bracket of QUESTIONS_DATA's list is located with a bracket-depth
    scan rather than assumed to be end-of-file."""
    marker = "QUESTIONS_DATA = ["
    start = source_text.index(marker)
    open_pos = start + len(marker) - 1  # index of the '[' itself
    close_bracket_pos = _find_matching_bracket(source_text, open_pos)

    insertion = "".join(f", {lit}" for lit in new_records_literals)
    new_text = source_text[:close_bracket_pos] + insertion + source_text[close_bracket_pos:]
    return new_text


def append_to_html(html_text, new_object_literals):
    start = html_text.index("const QUIZ=[")
    end = html_text.index("];", start)
    insertion = "".join(f",\n{lit}" for lit in new_object_literals)
    new_text = html_text[:end] + insertion + html_text[end:]
    return new_text


def count_py_questions(text):
    tree = ast.parse(text)
    namespace = {}
    exec(compile(tree, "content_data.py", "exec"), namespace)
    return len(namespace["QUESTIONS_DATA"])


def count_js_questions(text):
    start = text.index("const QUIZ=[")
    end = text.index("];", start)
    quiz_text = text[start:end]
    return len(re.findall(r"id:`", quiz_text))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("input_file", help="Path to a JSON file with a list of question entries")
    parser.add_argument("--dry-run", action="store_true", help="Validate and preview only; do not write files")
    args = parser.parse_args()

    input_path = Path(args.input_file)
    if not input_path.exists():
        print(f"ERROR: input file not found: {input_path}", file=sys.stderr)
        sys.exit(1)

    try:
        raw_entries = json.loads(input_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        print(f"ERROR: invalid JSON in {input_path}: {e}", file=sys.stderr)
        sys.exit(1)

    if not isinstance(raw_entries, list):
        print("ERROR: input JSON must be a list of question objects", file=sys.stderr)
        sys.exit(1)

    valid_entries = []
    rejected = []
    for i, raw in enumerate(raw_entries):
        try:
            valid_entries.append(validate_entry(raw, i))
        except ValidationError as e:
            rejected.append(str(e))

    current_questions, py_source = load_current_questions()
    html_source = HTML_PATH.read_text(encoding="utf-8")

    before_py_count = len(current_questions)
    before_js_count = count_js_questions(html_source)

    if not valid_entries:
        print("No valid entries to add.")
        if rejected:
            print(f"\nRejected ({len(rejected)}):")
            for r in rejected:
                print(f"  - {r}")
        sys.exit(1 if rejected else 0)

    new_ids = next_ids(current_questions, len(valid_entries))

    py_literals = [build_py_dict_literal(nid, e) for nid, e in zip(new_ids, valid_entries)]
    js_literals = [build_js_object_literal(nid, e) for nid, e in zip(new_ids, valid_entries)]

    new_py_source = append_to_content_data(py_source, py_literals)
    new_html_source = append_to_html(html_source, js_literals)

    # Sanity-check the generated Python/JS before touching disk.
    after_py_count = count_py_questions(new_py_source)
    after_js_count = count_js_questions(new_html_source)

    if args.dry_run:
        print("DRY RUN -- no files written.")
    else:
        CONTENT_DATA_PATH.write_text(new_py_source, encoding="utf-8")
        HTML_PATH.write_text(new_html_source, encoding="utf-8")

    print(f"Added: {len(valid_entries)} question(s) -> ids {new_ids[0]}..{new_ids[-1]}")
    print(f"content_data.py total: {before_py_count} -> {after_py_count}")
    print(f"aws-saa-study.html QUIZ total: {before_js_count} -> {after_js_count}")
    if rejected:
        print(f"\nRejected ({len(rejected)}):")
        for r in rejected:
            print(f"  - {r}")
    else:
        print("\nNo rejected entries.")


if __name__ == "__main__":
    main()
