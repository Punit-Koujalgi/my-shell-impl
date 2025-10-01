
import enum
from dataclasses import dataclass


@enum.unique
class TokenType(enum.Enum):
    EOF = "End Of Command"
    DGREAT = ">>"
    GREAT = ">"
    IO_NUMBER = "0, 1 or 2" # int that appears before GREAT or DGREAT 
    OR = "|"
    WORD = "Any Word!" # can be a command name, argument, filename, etc.


@dataclass(frozen=True)
class Token:
    type: TokenType
    lexeme: str


class Scanner:
    def __initScanner(self, source: str):
        self._source = source
        self._tokens: list[Token] = []
        self._start = 0
        self._current = 0

    def scan_tokens(self, source : str) -> list[Token]:
        self.__initScanner(source)

        while not self._is_at_end():
            self._scan_token()
            self._start = self._current
        self._add_token(TokenType.EOF)

        return self._tokens
    
    def _scan_token(self) -> None:
        match (c := self._advance()):
            case " ":
                pass
            case TokenType.GREAT.value:
                self._add_token(TokenType.DGREAT if self._match(TokenType.GREAT.value) else TokenType.GREAT)

            case TokenType.OR.value:
                self._add_token(TokenType.OR)

            case _:
                if c.isdigit():
                    self._number()
                else:
                    self._current -= 1
                    self._word()

    def _number(self) -> None:
        while not self._is_at_end() and self._peek().isdigit():
            self._advance()
        
        if self._peek() == TokenType.GREAT.value:
            self._add_token(TokenType.IO_NUMBER)
        else:
            self._word()

    def _word(self) -> None:
        while not self._is_at_end() and self._peek() != " ":
            match self._advance():
                case "\'":
                    self._single_quote()
                case "\"":
                    self._double_quote()
                case "\\":
                    self._backslash()

        self._add_token(TokenType.WORD)

    def _single_quote(self) -> None:
        while not self._is_at_end() and self._peek() != "\'":
            self._advance()

        if not self._match("\'"):
            raise ValueError("missing single quote")

    def _double_quote(self) -> None:
        while not self._is_at_end() and self._peek() != "\"":
            if self._advance() == "\\":
                self._backslash()

        if not self._match("\""):
            raise ValueError("missing double quote")

    def _backslash(self) -> None:
        if self._is_at_end():
            raise ValueError("expected character after backslash")
        self._advance()

    # Utilities

    def _is_at_end(self) -> bool:
        return self._current >= len(self._source)

    def _peek(self) -> str:
        return "" if self._is_at_end() else self._source[self._current]

    def _advance(self) -> str:
        c = self._source[self._current]
        self._current += 1
        return c

    def _match(self, c: str) -> bool:
        if self._is_at_end() or self._peek() != c:
            return False
        self._current += 1
        return True

    def _add_token(self, type: TokenType) -> None:
        token = Token(type, self._extract_lexeme())
        self._tokens.append(token)

    def _extract_lexeme(self) -> str:
        return self._source[self._start:self._current]
    

