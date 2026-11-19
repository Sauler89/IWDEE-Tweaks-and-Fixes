"""Minimal Lua shared-library runner for the regression suite."""
import ctypes
import ctypes.util


class Lua:
    def __init__(self):
        library = ctypes.util.find_library('lua5.4')
        if not library:
            raise RuntimeError('Install the Lua 5.4 shared library to run these tests')
        self.lib = ctypes.CDLL(library)
        self.lib.luaL_newstate.restype = ctypes.c_void_p
        self.lib.luaL_openlibs.argtypes = [ctypes.c_void_p]
        self.lib.luaL_loadstring.argtypes = [ctypes.c_void_p, ctypes.c_char_p]
        self.lib.lua_pcallk.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_int,
                                     ctypes.c_int, ctypes.c_ssize_t, ctypes.c_void_p]
        self.lib.lua_tolstring.argtypes = [ctypes.c_void_p, ctypes.c_int,
                                         ctypes.POINTER(ctypes.c_size_t)]
        self.lib.lua_tolstring.restype = ctypes.c_char_p
        self.lib.lua_settop.argtypes = [ctypes.c_void_p, ctypes.c_int]
        self.lib.lua_close.argtypes = [ctypes.c_void_p]
        self.state = self.lib.luaL_newstate()
        if not self.state:
            raise MemoryError('Could not create a Lua state')
        self.lib.luaL_openlibs(self.state)

    def _load(self, code):
        if self.lib.luaL_loadstring(self.state, code.encode()):
            raise AssertionError(self.lib.lua_tolstring(self.state, -1, None).decode())

    def compile(self, code):
        self._load(code)
        self.lib.lua_settop(self.state, -2)

    def run(self, code):
        self._load(code)
        if self.lib.lua_pcallk(self.state, 0, 0, 0, 0, None):
            raise AssertionError(self.lib.lua_tolstring(self.state, -1, None).decode())

    def close(self):
        if self.state:
            self.lib.lua_close(self.state)
            self.state = None
