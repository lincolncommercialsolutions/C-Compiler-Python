import lin.ctypes as ctypes
from lin.errors import error_collector, CompilerError
import lin.parser.utils as p
import lin.token_kinds as token_kinds
import lin.tree.decl_nodes as decl_nodes
import lin.tree.general_nodes as general_nodes
from lin.parser.expression import parse_expression
from lin.parser.utils import (add_range, ParserError, match_token, token_is,
                                 raise_error, log_error, token_in)


@add_range
def parse_func_definition(index):







    Example:
        int *a, (*b)[], c




    A declarator is the part of a declaration that comes after the
    declaration specifiers (int, static, etc.) but before any initializers.
    For example, in `int extern func()` the declarator is `func()`.

    This function parses both declarators and abstract declarators. For
    abstract declarators, the Identifier node at the leaf of the generated
    tree has the identifier None. If you want to parse an abstract
    declarator only, and produce an error if the result is a non-abstract
    declarator, use the parse_abstract_declarator function instead.

    Returns a decl_nodes.Node and index.



    This function saves a CompilerError if the parsed entity is a declarator,
    rather than an abstract declarator.





    Ex:
       int a = 3, *b = &a;

    The decl_nodes node can be used by the caller to create a
    tree.nodes.Declaration node, and the decl_nodes node is traversed during
    the IL generation step to convert it into an appropriate ctype.

    If `parse_inits` is false, do not permit initializers. This is useful
    for parsing struct objects.

    Note that parse_declaration is simply a wrapper around this function. The
    reason this logic is not in parse_declaration directly is so that struct
    member list parsing can reuse this logic.











    Examples:
        int
        const char
        typedef int

    If _spec_qual=True, produces a CompilerError if given any specifiers
    that are neither type specifier nor type qualifier.

    The returned `specs` list may contain two types of elements: tokens and
    Node objects. A Node object will be included for a struct or union
    declaration, and a token for all other declaration specifiers.
















    This function saves a CompilerError if any declaration specifiers
    are provided that are not type specifiers or type qualifiers.



    Returns a list of decl_nodes arguments and the index right after the
    last argument token. This index should be the index of a closing
    parenthesis, but that check is left to the caller.

    index - index right past the opening parenthesis







    index - index right past the `struct` keyword



    index - index right past the `union` keyword



    index - index right past the open bracket starting the members list





    index - position to start search, should be of kind `open`
    open - token kind representing the open parenthesis
    close - token kind representing the close parenthesis
    mess - message for error on mismatch




    Same parameters as _find_pair_forward above.




    If a valid declarator starts at the given index, this function is
    guaranteed to return the correct end point. Returns an index one
    greater than the last index in this declarator.



    Expects the declarator to start at start and end at end-1 inclusive.
    Prefer to use the parse_declarator function externally over this function.














    If a function declarator is successfully parsed, returns the
    decl_node.Function object. Otherwise, returns None.





    Returns a tuple containing a boolean for whether any such `const`
    sequence exists and the first index that is not a `const`. If no
    `const` is found, returns the index passed in for the second argument.



    A struct/union specifier includes everything between the `struct`
    keyword to the end of the member list if one exists.

    index - index right past the type definition keyword.
    node_type - either decl_nodes.Struct or decl_nodes.Union.