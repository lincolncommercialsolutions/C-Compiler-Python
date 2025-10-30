import lin.parser.utils as p
import lin.tree.general_nodes as general_nodes

from lin.errors import error_collector
from lin.parser.utils import (add_range, log_error, ParserError,
                                 raise_error)
from lin.parser.declaration import parse_declaration, parse_func_definition


def parse(tokens_to_parse):

    p.best_error = None
    p.tokens = tokens_to_parse

    with log_error():
        return parse_root(0)[0]

    error_collector.add(p.best_error)
    return None


@add_range
def parse_root(index):
    items = []
    while True:
        with log_error():
            item, index = parse_func_definition(index)
            items.append(item)
            continue

        with log_error():
            item, index = parse_declaration(index)
            items.append(item)
            continue

        break

    if not p.tokens[index:]:
        return general_nodes.Root(items), index
    else:
        raise_error("unexpected token", index, ParserError.AT)