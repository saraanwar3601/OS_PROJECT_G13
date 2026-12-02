"""
/****************************************************************
 Class JSONDatabase
 Implemented by: All members (shared)
 Class diagram : -file_path: str, -data: dict
                 +read(module, key) +write(module, key, value)
                 +load() +save()
 Purpose : The shared JSON storage from the SRS. Every user has their
           own JSON file (data/users/<username>.json) and the accounts
           are kept in data/accounts.json. Each module reads and writes
           only through read()/write() - the HealthModule -> JSONDatabase
           dependency in the class diagram.
 AI Usage: Generated with Claude (Anthropic); reviewed by the group.
****************************************************************/
"""
import copy
import json
import os

from youthvital.utils import trace


class JSONDatabase:
    def __init__(self, file_path):
        self.__file_path = file_path
        self.__data = {}
        self.load()

    @property
    def file_path(self):
        return self.__file_path

    def load(self):
        """Read the file into memory (creates an empty file the first time)."""
        if os.path.exists(self.__file_path):
            try:
                with open(self.__file_path, "r", encoding="utf-8") as fh:
                    self.__data = json.load(fh)
            except (json.JSONDecodeError, OSError):
                os.replace(self.__file_path, self.__file_path + ".broken")   # keep a copy, start fresh
                self.__data = {}
        else:
            self.__data = {}
            self.save()

    def save(self):
        """Write memory to disk safely (temporary file, then replace)."""
        folder = os.path.dirname(self.__file_path)
        if folder:
            os.makedirs(folder, exist_ok=True)
        tmp = self.__file_path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as fh:
            json.dump(self.__data, fh, indent=2)
        os.replace(tmp, self.__file_path)

    def read(self, module, key, default=None):
        """Return a COPY of data[module][key] (so callers cannot change it by accident)."""
        value = self.__data.get(module, {}).get(key, default)
        return copy.deepcopy(value)

    def write(self, module, key, value):
        self.__data.setdefault(module, {})[key] = copy.deepcopy(value)
        self.save()
        trace(self, "write", f"{module}.{key}")

    def delete(self, module, key):
        """(added) remove one key - used when an account is deleted."""
        if key in self.__data.get(module, {}):
            del self.__data[module][key]
            self.save()

    def keys(self, module):
        """(added) all keys stored for a module, e.g. every username."""
        return list(self.__data.get(module, {}).keys())
