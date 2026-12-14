"""Compares the structure trees of two tagged PDFs.

Usage: python3 structure.py with.pdf without.pdf

Reads them with show-pdf-tags (TeX Live). Only the elements, their order
and their nesting are compared, with the first words of the text they hold:
where the lines break, so how the text is cut, differs between the two.
"""

import re
import subprocess
import sys


def tree(pdf: str) -> list[str]:
    """The elements of the tree, one a line, indented by their depth."""
    run = subprocess.run(["show-pdf-tags", "--xml", pdf], capture_output=True, text=True)
    lines, depth, text = [], 0, False
    pattern = r"<(/?)([\w:-]+)([^<>]*?)(/?)>|<\?MarkedContent[^>]*\?>([^<]*)"
    for close, name, _, empty, content in re.findall(pattern, run.stdout):
        if not name:
            if not text and content.strip():
                lines.append("  " * depth + '"' + " ".join(content.split())[:12] + '"')
                text = True
            continue
        text = False
        if close:
            depth -= 1
            continue
        lines.append("  " * depth + name)
        depth += not empty
    return lines


def main() -> None:
    """Prints `same structure`, or the first lines that differ."""
    one, two = tree(sys.argv[1]), tree(sys.argv[2])
    if not one or not two:
        print("no structure read")
    elif one == two:
        print(f"same structure with and without the package ({len(one)} lines)")
    else:
        first = next((i for i, (a, b) in enumerate(zip(one, two)) if a != b), min(len(one), len(two)))
        print(f"structures differ at line {first + 1} ({len(one)} and {len(two)} lines)")
        for label, lines in (("with", one), ("without", two)):
            print(f"--- {label}", *lines[max(0, first - 4):first + 6], sep="\n")


if __name__ == "__main__":
    main()
