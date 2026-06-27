import os
import re
import subprocess
import tempfile

EXPORT_DIR = os.path.join(os.path.dirname(__file__), "flomo_export.md")
FILENAME_PATTERN = re.compile(r"^(\d{4}-\d{2}-\d{2})_\d{2}-\d{2}-\d{2}\.md$")


def get_md_files():
    files = []
    for name in os.listdir(EXPORT_DIR):
        m = FILENAME_PATTERN.match(name)
        if m:
            files.append((m.group(1), name))
    files.sort()
    return files


def append_to_journal(date: str, content: str):
    with tempfile.NamedTemporaryFile(
        mode="w", encoding="utf-8", suffix=".md", delete=False
    ) as f:
        f.write(content)
        tmp_path = f.name

    try:
        result = subprocess.run(
            ["heptabase", "journal", "append", date, "-f", tmp_path],
            capture_output=True,
            text=True,
            shell=True,
        )
        if result.returncode != 0:
            print(f"  ERROR: {result.stderr.strip() or result.stdout.strip()}")
        else:
            print(f"  OK: {result.stdout.strip()}")
    finally:
        os.unlink(tmp_path)


def main():
    files = get_md_files()
    if not files:
        print("No matching files found.")
        return

    for date, filename in files:
        filepath = os.path.join(EXPORT_DIR, filename)
        with open(filepath, encoding="utf-8") as f:
            body = f.read()

        content = f"\n\n{body}"
        print(f"Appending {filename} → journal {date}")
        append_to_journal(date, content)


if __name__ == "__main__":
    main()
