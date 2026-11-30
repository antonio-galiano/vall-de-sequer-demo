import argparse
import csv
import sys
from urllib.parse import urlsplit


def to_path(value):
    value = (value or "").strip()
    if not value:
        return ""
    if "://" in value:
        parts = urlsplit(value)
        path = parts.path or "/"
        if parts.query:
            path = f"{path}?{parts.query}"
    else:
        path = value
    if not path.startswith("/"):
        path = "/" + path
    if len(path) > 1 and path.endswith("/"):
        path = path.rstrip("/")
    return path


def read_rows(input_path):
    with open(input_path, newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        fields = {name.lower(): name for name in (reader.fieldnames or [])}
        source_key = fields.get("source") or fields.get("from") or fields.get("old_url") or fields.get("url")
        target_key = fields.get("target") or fields.get("to") or fields.get("new_url") or fields.get("handle")
        if not source_key or not target_key:
            raise SystemExit("input needs a source column and a target column")
        for row in reader:
            yield row.get(source_key, ""), row.get(target_key, "")


def build_redirects(rows):
    seen = set()
    result = []
    skipped = 0
    for raw_source, raw_target in rows:
        source = to_path(raw_source)
        target = to_path(raw_target)
        if not source or not target:
            skipped += 1
            continue
        if source == target:
            skipped += 1
            continue
        if source in seen:
            skipped += 1
            continue
        seen.add(source)
        result.append((source, target))
    result.sort(key=lambda pair: pair[0])
    return result, skipped


def write_redirects(redirects, output):
    writer = csv.writer(output)
    writer.writerow(["Redirect from", "Redirect to"])
    for source, target in redirects:
        writer.writerow([source, target])


def main():
    parser = argparse.ArgumentParser(description="Build a Shopify 301 redirect import CSV from a source URL export.")
    parser.add_argument("input", help="source export CSV with a source and a target column")
    parser.add_argument("-o", "--output", help="output CSV path, defaults to stdout")
    args = parser.parse_args()

    redirects, skipped = build_redirects(read_rows(args.input))

    if args.output:
        with open(args.output, "w", newline="", encoding="utf-8") as handle:
            write_redirects(redirects, handle)
        target_label = args.output
    else:
        write_redirects(redirects, sys.stdout)
        target_label = "stdout"

    print(f"{len(redirects)} redirects written to {target_label}, {skipped} rows skipped", file=sys.stderr)


if __name__ == "__main__":
    main()
