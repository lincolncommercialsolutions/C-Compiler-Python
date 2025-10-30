import pathlib

import lin.lexer as lexer
import lin.token_kinds as token_kinds

from lin.errors import error_collector, CompilerError


def process(tokens, this_file):

    processed = []
    i = 0
    while i < len(tokens) - 2:
        if (tokens[i].kind == token_kinds.pound
                and tokens[i + 1].kind == token_kinds.identifier
                and tokens[i + 1].content == "include"
                and tokens[i + 2].kind == token_kinds.include_file):

            try:
                file, filename = read_file(tokens[i + 2].content, this_file)
                new_tokens = process(lexer.tokenize(file, filename), filename)
                processed += new_tokens

            except IOError:
                error_collector.add(CompilerError(
                    "unable to read included file",
                    tokens[i + 2].r
                ))

            i += 3

        else:
            processed.append(tokens[i])
            i += 1

    return processed + tokens[i:]


def read_file(include_file, this_file):


    if include_file[0] == '"':
        path = pathlib.Path(this_file).parent.joinpath(include_file[1:-1])
    else:
        path = pathlib.Path(__file__).parent\
            .joinpath("include").joinpath(include_file[1:-1])

    with open(str(path)) as file:
        return file.read(), str(path)