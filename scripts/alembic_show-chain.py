#!/usr/bin/env python3.12

import re
import sys
from pathlib import Path


class Colors:
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'


def print_status(msg):
    print(f"{Colors.OKBLUE}{Colors.BOLD}[INFO]{Colors.ENDC} {msg}")


def print_error(msg):
    print(f"{Colors.FAIL}{Colors.BOLD}[ERROR]{Colors.ENDC} {msg}")


def parse_revisions(versions_dir: Path) -> dict:
    revisions = {}
    for path in sorted(versions_dir.glob("*.py")):
        content = path.read_text()
        rev = re.search(r'^revision\s*(?::[^=]*)?\s*=\s*["\'](\w+)["\']', content, re.MULTILINE)
        down = re.search(r'^down_revision\s*(?::[^=]*)?\s*=\s*(?:["\'](\w+)["\']|None)', content, re.MULTILINE)
        desc = re.search(r'^"""(.+)', content, re.MULTILINE)
        if not rev:
            continue
        revisions[rev.group(1)] = {
            "down": down.group(1) if down and down.group(1) else None,
            "desc": desc.group(1).strip().rstrip('"').strip() if desc else path.stem,
            "file": path.name,
        }
    return revisions


def build_chain(revisions: dict) -> list:
    all_downs = {v["down"] for v in revisions.values()}
    heads = [r for r in revisions if r not in all_downs]

    chain = []
    for head in heads:
        current = head
        while current:
            node = revisions.get(current)
            if not node:
                print_error(f"Révision référencée introuvable : {current}")
                break
            chain.append((current, node))
            current = node["down"]
    return chain


def main():
    versions_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("alembic/versions")

    if not versions_dir.exists():
        print_error(f"Répertoire introuvable : {versions_dir}")
        sys.exit(1)

    print_status(f"=== Chaîne de migrations Alembic : {versions_dir} ===\n")

    revisions = parse_revisions(versions_dir)
    if not revisions:
        print_error("Aucun fichier de migration trouvé.")
        sys.exit(1)

    chain = build_chain(revisions)

    width_rev = 14
    width_desc = 55
    print(f"  {'#':<4}  {'revision':<{width_rev}}  {'down_revision':<{width_rev}}  {'description':<{width_desc}}  fichier")
    print(f"  {'-'*4}  {'-'*width_rev}  {'-'*width_rev}  {'-'*width_desc}  {'-'*40}")

    for i, (rev_id, node) in enumerate(reversed(chain), start=1):
        down = node["down"] or "(base)"
        desc = node["desc"][:width_desc]
        print(f"  {i:<4}  {rev_id:<{width_rev}}  {down:<{width_rev}}  {desc:<{width_desc}}  {node['file']}")

    print(f"\n  {Colors.OKGREEN}{Colors.BOLD}HEAD :{Colors.ENDC} {chain[0][0]}  ({chain[0][1]['desc'][:60]})")
    print(f"  Total : {len(chain)} migration(s)\n")


if __name__ == "__main__":
    main()
