

import atexit
import readline
import os
from typing import NoReturn

from .parser import Parser
from .scanner import Scanner
from .command import execute_commands
from .autocomplete import Autocompleter


class Shell:
    def __init__(self, prompt: str = "$ ") -> None:
        self._prompt = prompt
        self._autocompleter = Autocompleter()
        self._scanner = Scanner()
        self._parser = Parser()

    def start(self) -> NoReturn:
        readline.parse_and_bind("tab: complete")
        readline.set_completer(self._autocompleter.complete)

        readline.set_auto_history(True)
        readline.parse_and_bind("\"\\C-p\": previous-history")
        readline.parse_and_bind("\"\\C-n\": next-history")

        if (histfile := os.environ.get("HISTFILE")) is not None:
            try:
                readline.read_history_file(histfile)
            except OSError:
                pass
            atexit.register(readline.write_history_file, histfile)

        # Start the main shell loop
        self.shell_loop()

    def shell_loop(self) -> NoReturn:
        while True:
            line = input(self._prompt)
            tokens = self._scanner.scan_tokens(line)
            commands = self._parser.parse(tokens)
            
            # if PRINT_TOKENS env is set, print the tokens
            if os.environ.get("PRINT_TOKENS") == "1":
                for token_count, token in enumerate(tokens):
                    print(f"Token {token_count}) {token.type} : {token.lexeme}")
            
            # if PRINT_COMMANDS env is set, print the commands
            if os.environ.get("PRINT_COMMANDS") == "1":
                for command_count, command in enumerate(commands):
                    print(f"Command {command_count}) {command}")

            execute_commands(commands)


'''
Some executions with quotes and spaces:
    (For Tokens and Commands printed, set env PRINT_TOKENS=1 and PRINT_COMMANDS=1
    $ PRINT_TOKENS=1 PRINT_COMMANDS=1 python3 -m app.main
    )
---------
$ ls codecrafters.yml
Token 0) TokenType.WORD : ls
Token 1) TokenType.WORD : codecrafters.yml
Token 2) TokenType.EOF : 
Command 0) Command(arguments=['ls', 'codecrafters.yml'], redir_stdout=None, redir_stderr=None)
codecrafters.yml
$ 
---------

$ echo "hello'script'\\n'world"
Token 0) TokenType.WORD : echo
Token 1) TokenType.WORD : "hello'script'\\n'world"
Token 2) TokenType.EOF : 
Command 0) Command(arguments=['echo', "hello'script'\\n'world"], redir_stdout=None, redir_stderr=None)
hello'script'\n'world
---------

$ echo "hello\"insidequotes"script\"
Token 0) TokenType.WORD : echo
Token 1) TokenType.WORD : "hello\"insidequotes"script\"
Token 2) TokenType.EOF : 
Command 0) Command(arguments=['echo', 'hello"insidequotesscript"'], redir_stdout=None, redir_stderr=None)
hello"insidequotesscript"
$ 
---------
$ echo "hello\"insidequotes"script\"abc"def"
hello"insidequotesscript"abcdef

'''