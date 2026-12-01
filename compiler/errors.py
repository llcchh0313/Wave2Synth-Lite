from dataclasses import dataclass

@dataclass
class CompileError(Exception):
    code: str
    message: str
    line: int = 1
    column: int = 1

    def format(self, filename: str) -> str:
        return f"{filename}:{self.line}:{self.column}: error[{self.code}]: {self.message}"
