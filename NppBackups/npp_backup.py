#!/usr/bin/env python3
"""Notepad++ 백업 파일 정리 도구."""

import argparse
import json
import os
import re
import shutil
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

BACKUP_DIR = os.getenv("BACKUP_DIR", "")
NEW_FILE_PREFIXES = [p.strip() for p in os.getenv("NEW_FILE_PREFIXES", "New,새로운").split(",")]
OPENAI_SECRET = os.getenv("OPENAI_SECRET", "")
MAX_SIZE_TO_READ = int(os.getenv("MAX_SIZE_TO_READ", "8192"))

TODAY = datetime.now().strftime("%y%m%d")


def parse_backup_filename(filename):
    """Parse 'name@YYYY-MM-DD_HHMMSS' into (name, YYMMDD).

    Returns (original_name, yymmdd) or None if pattern doesn't match.
    """
    match = re.match(r"^(.+)@(\d{4})-(\d{2})-(\d{2})_\d{6}$", filename)
    if not match:
        return None
    name = match.group(1)
    year = match.group(2)[2:]  # last 2 digits
    month = match.group(3)
    day = match.group(4)
    return name, f"{year}{month}{day}"


def build_new_filename(name, yymmdd):
    """Build new filename: YYMMDD_name."""
    return f"{yymmdd}_{name}"


def task1():
    """파일 분류 및 query_input JSON 생성."""
    backup_path = Path(BACKUP_DIR)
    if not backup_path.is_dir():
        print(f"Error: BACKUP_DIR not found: {BACKUP_DIR}")
        return

    base_dir = Path(".")
    large_dir = base_dir / f"out_{TODAY}_large"
    read_dir = base_dir / f"out_{TODAY}_read"
    large_dir.mkdir(exist_ok=True)
    read_dir.mkdir(exist_ok=True)

    query_input = []
    file_count = 0

    for entry in sorted(backup_path.iterdir()):
        if not entry.is_file():
            continue

        parsed = parse_backup_filename(entry.name)
        if parsed is None:
            print(f"  Skip (unrecognized format): {entry.name}")
            continue

        name, yymmdd = parsed
        new_name = build_new_filename(name, yymmdd)
        file_size = entry.stat().st_size

        if file_size > MAX_SIZE_TO_READ:
            dest = large_dir / new_name
            shutil.move(str(entry), str(dest))
            print(f"  [large] {entry.name} -> {dest}")
        else:
            # move 전에 내용을 먼저 읽는다
            try:
                content = entry.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                content = entry.read_text(encoding="cp949", errors="replace")

            dest = read_dir / new_name
            shutil.move(str(entry), str(dest))
            print(f"  [read]  {entry.name} -> {dest}")

            query_input.append({
                "filename": new_name,
                "content": content,
            })

        file_count += 1

    contents_path = base_dir / f"contents_{TODAY}_read.json"
    with open(contents_path, "w", encoding="utf-8") as f:
        json.dump(query_input, f, ensure_ascii=False, indent=2)

    print(f"\nDone: {file_count} files processed.")
    print(f"  Large files -> {large_dir}")
    print(f"  Readable files -> {read_dir}")
    print(f"  Contents JSON -> {contents_path}")


def extract_json_from_response(text):
    """응답 텍스트에서 JSON 내용을 추출한다.

    직접 JSON 파싱을 시도하고, 실패 시 코드블록 내 JSON을 추출한다.
    """
    # 직접 파싱 시도
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    # 코드블록(```json ... ```) 내 JSON 추출 시도
    match = re.search(r"```(?:json)?\s*\n([\s\S]*?)\n```", text)
    if match:
        try:
            return json.loads(match.group(1))
        except json.JSONDecodeError:
            pass

    # 파싱 실패 시 raw_response로 감싸서 반환
    return {"raw_response": text}


def task2():
    """OpenAI API를 통한 파일명/카테고리 제안."""
    base_dir = Path(".")
    contents_path = base_dir / f"contents_{TODAY}_read.json"
    prompt_path = base_dir / "query_prompt.json"

    if not contents_path.exists():
        print(f"Error: {contents_path} not found. Run task1 first.")
        return

    if not prompt_path.exists():
        print(f"Error: {prompt_path} not found.")
        return

    if not OPENAI_SECRET:
        print("Error: OPENAI_SECRET is not set in .env")
        return

    with open(contents_path, "r", encoding="utf-8") as f:
        contents = json.load(f)

    with open(prompt_path, "r", encoding="utf-8") as f:
        prompt_config = json.load(f)

    if not contents:
        print("No files to process in contents.")
        return

    contents_text = json.dumps(contents, ensure_ascii=False, indent=2)
    user_prompt = prompt_config["user_prompt_template"].replace("{contents}", contents_text)

    print(f"Calling OpenAI API ({prompt_config['model']})...")

    from openai import OpenAI

    client = OpenAI(api_key=OPENAI_SECRET)
    response = client.chat.completions.create(
        model=prompt_config["model"],
        messages=[
            {"role": "system", "content": prompt_config["system_prompt"]},
            {"role": "user", "content": user_prompt},
        ],
        temperature=prompt_config.get("temperature", 0.3),
    )

    result_text = response.choices[0].message.content
    print(f"Response received ({response.usage.total_tokens} tokens used).")

    # raw_response 안의 JSON 내용을 추출하여 저장
    result_json = extract_json_from_response(result_text)

    output_path = base_dir / f"query_output_{TODAY}.json"
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(result_json, f, ensure_ascii=False, indent=2)

    print(f"Result saved to {output_path}")


def main():
    parser = argparse.ArgumentParser(description="Notepad++ 백업 파일 정리 도구")
    parser.add_argument(
        "command",
        choices=["task1", "task2", "all"],
        help="task1: 파일 분류, task2: OpenAI 질의, all: 순차 실행",
    )
    args = parser.parse_args()

    if args.command in ("task1", "all"):
        print("=== Task 1: 파일 분류 및 정리 ===")
        task1()

    if args.command in ("task2", "all"):
        print("=== Task 2: OpenAI 파일명/카테고리 제안 ===")
        task2()


if __name__ == "__main__":
    main()
