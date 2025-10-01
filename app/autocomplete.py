import os
from .command import BUILTINS


class Autocompleter:
    def __init__(self) -> None:
        self._command_names = BUILTINS.union(self._get_all_executables())

    def complete(self, text: str, state: int) -> str | None:
        # print(f"Autocompleting for text: '{text}', state: {state}")
        
        if state == 0:
            self._matches = [s for s in self._command_names if s.startswith(text)]

        if state >= len(self._matches):
            return None
        elif len(self._matches) == 1:
            return self._matches[0] + " "
        else:
            return self._matches[state]

    def _get_all_executables(self) -> set[str]:
        executables = set()

        path_env = os.getenv("PATH")
        if path_env is None:
            return executables

        for directory in path_env.split(":"):
            try:
                names = os.listdir(directory)
            except FileNotFoundError:
                continue

            for name in names:
                path = os.path.join(directory, name)
                if os.path.isfile(path) and os.access(path, os.X_OK):
                    executables.add(name)

        return executables

'''
$ 
$ gre<tab>Autocompleting for text: 'gre', state: 0
Autocompleting for text: 'gre', state: 1
Autocompleting for text: 'gre', state: 2
Autocompleting for text: 'gre', state: 0
Autocompleting for text: 'gre', state: 1
Autocompleting for text: 'gre', state: 2

grep       gresource  
$ gre
'''

