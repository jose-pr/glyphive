"""Help must print on a console limited to cp1252, as a Windows console can be."""

from __future__ import annotations

import duho
import pytest
from duho.parsers import find_subparsers

from glyphive.cli import Glyphive


def _parsers(parser):
    """Yield ``parser`` and every subcommand parser below it."""
    yield parser
    subparsers = find_subparsers(parser)
    if subparsers is not None:
        # Aliases map to the same parser object.
        for child in dict.fromkeys(subparsers.choices.values()):
            yield from _parsers(child)


_PARSERS = {parser.prog: parser for parser in _parsers(duho.parser(Glyphive))}


def test_help_discovery_reaches_the_subcommands():
    assert "glyphive create" in _PARSERS


@pytest.mark.parametrize("prog", sorted(_PARSERS))
def test_help_encodes_to_cp1252(prog):
    parser = _PARSERS[prog]
    texts = {"--help output": parser.format_help()}
    # The printed help cuts a long option text short, so check each one whole.
    for action in parser._actions:
        if action.help:
            texts[" ".join(action.option_strings) or action.dest] = action.help

    unencodable = {
        source: ascii("".join(sorted(chars)))
        for source, text in texts.items()
        for chars in [{c for c in text if not c.encode("cp1252", "ignore")}]
        if chars
    }
    assert not unencodable
