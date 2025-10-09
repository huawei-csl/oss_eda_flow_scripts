#
#
#
#
#
#

"""This script reads the pickled file and remove the number added to the design top name by the svase utility."""

from pathlib import Path
from copy import copy
from argparse import ArgumentParser

if __name__ == "__main__":
    args_parser = ArgumentParser()
    args_parser.add_argument(
        "--top_name",
        type=str,
        default="mydesign_top",
        help="Name of the top design to search for and remove the number added by svase.",
    )
    args = args_parser.parse_args()

    pickle_filepath = Path("pickle/mydesign_sv2v.v")

    lines = pickle_filepath.read_text()

    new_lines = []
    top_number = None
    for line in lines.splitlines():
        new_line = copy(line)
        if f"module {args.top_name}__" in line:
            top_number = "".join(filter(str.isdigit, line))
            new_line = new_line.replace(f"__{top_number}", "")

        if top_number is not None and top_number in line:
            new_line = new_line.replace(f"__{top_number}", "")

        new_lines.append(new_line)

    new_text = "\n".join(new_lines)
    pickle_filepath.write_text(new_text)
