#!/usr/bin/env python3
"""校验个人翻译偏好 JSONL 数据集。

此脚本只检查结构和明显的数据问题，不判断译文质量，也不替代人工标注复核。
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

REQUIRED = ("id", "source_text", "scope", "chosen_translation", "rejected_translation")
VALID_SCOPES = {"sentence", "paragraph", "work"}
TEXT_FIELDS = (
    "id",
    "source_text",
    "context",
    "genre",
    "chosen_translation",
    "rejected_translation",
    "final_translation",
    "source_id",
    "work_id",
    "notes",
    "language_pair",
)


def validate(path: Path) -> tuple[int, list[str], list[str]]:
    """返回记录数、错误列表和警告列表。"""
    errors: list[str] = []
    warnings: list[str] = []
    seen_ids: set[str] = set()
    count = 0

    with path.open("r", encoding="utf-8") as stream:
        for line_number, raw_line in enumerate(stream, start=1):
            if not raw_line.strip():
                warnings.append(f"第 {line_number} 行为空，已忽略。")
                continue

            try:
                row: Any = json.loads(raw_line)
            except json.JSONDecodeError as exc:
                errors.append(f"第 {line_number} 行不是合法 JSON：{exc}")
                continue

            if not isinstance(row, dict):
                errors.append(f"第 {line_number} 行必须是 JSON 对象。")
                continue

            count += 1
            for key in REQUIRED:
                if not isinstance(row.get(key), str) or not row[key].strip():
                    errors.append(f"第 {line_number} 行缺少非空字符串字段：{key}")

            for key in TEXT_FIELDS:
                if key in row and row[key] is not None and not isinstance(row[key], str):
                    errors.append(f"第 {line_number} 行字段 {key} 必须是字符串。")

            record_id = row.get("id")
            if isinstance(record_id, str) and record_id:
                if record_id in seen_ids:
                    errors.append(f"第 {line_number} 行 id 重复：{record_id}")
                seen_ids.add(record_id)

            if row.get("scope") not in VALID_SCOPES:
                errors.append(
                    f"第 {line_number} 行 scope 必须是 {', '.join(sorted(VALID_SCOPES))}。"
                )

            chosen = row.get("chosen_translation")
            rejected = row.get("rejected_translation")
            if isinstance(chosen, str) and isinstance(rejected, str):
                if chosen.strip() == rejected.strip():
                    errors.append(f"第 {line_number} 行 chosen 与 rejected 完全相同。")

            if not row.get("final_translation"):
                warnings.append(
                    f"第 {line_number} 行没有 final_translation：该记录不会用于 SFT。"
                )
            if not row.get("work_id"):
                warnings.append(
                    f"第 {line_number} 行没有 work_id：请补充，以便按作品隔离训练集和盲测集。"
                )

    return count, errors, warnings


def main() -> int:
    parser = argparse.ArgumentParser(description="校验文学翻译偏好 JSONL 数据集")
    parser.add_argument("file", type=Path, help="JSONL 文件路径")
    args = parser.parse_args()

    if not args.file.is_file():
        print(f"文件不存在：{args.file}", file=sys.stderr)
        return 2

    count, errors, warnings = validate(args.file)
    print(f"读取记录：{count}")
    for warning in warnings:
        print(f"警告：{warning}")
    for error in errors:
        print(f"错误：{error}")

    if errors:
        print(f"校验失败：{len(errors)} 个错误，{len(warnings)} 个警告。")
        return 1

    print(f"校验通过：{len(warnings)} 个警告。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
