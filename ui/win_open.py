"""Windows 파일 창에서 확장자가 없는 로그도 고를 수 있게 한다.

파일 형식 필터의 ``*.`` 는 이름이 ``123`` 인 파일을 보여 주지 않는다.
그래서 형식은 모두 통과시키고, 여기서 .log .txt .out 과 확장자 없음을 가른다.
"""

from __future__ import annotations

import ctypes
import uuid
from ctypes import POINTER, c_long, c_void_p, c_wchar_p, wintypes
from pathlib import Path

_LOG_SUFFIXES = {".log", ".txt", ".out"}
_S_OK = 0
_S_FALSE = 1
_E_NOINTERFACE = 0x80004002
_CANCELLED = 0x800704C7
_SFGAO_FOLDER = 0x20000000
_SIGDN_FILESYSPATH = 0x80058000
_COINIT_APARTMENTTHREADED = 0x2
_CLSCTX_INPROC_SERVER = 1
_FOS_NOCHANGEDIR = 0x8
_FOS_PICKFOLDERS = 0x20
_FOS_FORCEFILESYSTEM = 0x40
_FOS_ALLOWMULTISELECT = 0x200
_FOS_PATHMUSTEXIST = 0x800
_FOS_FILEMUSTEXIST = 0x1000
_ENUM_FLAGS = 0x20 | 0x40 | 0x80
_IID_UNKNOWN = "00000000-0000-0000-C000-000000000046"
_IID_SHELL_ITEM_FILTER = "2659B475-EEB8-48B7-8F07-B378810F48CF"
_IID_FILE_DIALOG_EVENTS = "973510DB-7D7F-452B-8975-74A85828D354"
_CLSID_FILE_OPEN_DIALOG = "DC1C5A9C-E88A-4dde-A5A1-60F82A20AEF7"
_IID_FILE_OPEN_DIALOG = "D57C7288-D4AD-4768-BE02-9D969532D960"
_IID_SHELL_ITEM = "43826d1e-e718-42ee-bc55-a1e261c37bfe"

_ole32 = ctypes.windll.ole32
_ole32.CoTaskMemFree.argtypes = [c_void_p]
_ole32.CoTaskMemFree.restype = None
_shell32 = ctypes.windll.shell32


class _GUID(ctypes.Structure):
    _fields_ = [
        ("Data1", wintypes.DWORD),
        ("Data2", wintypes.WORD),
        ("Data3", wintypes.WORD),
        ("Data4", ctypes.c_ubyte * 8),
    ]


def _guid(text: str) -> _GUID:
    parsed = uuid.UUID(text)
    value = _GUID()
    value.Data1 = parsed.time_low
    value.Data2 = parsed.time_mid
    value.Data3 = parsed.time_hi_version
    value.Data4 = (ctypes.c_ubyte * 8).from_buffer_copy(parsed.bytes[8:])
    return value


_shell32.SHCreateItemFromParsingName.argtypes = [
    c_wchar_p,
    c_void_p,
    POINTER(_GUID),
    POINTER(c_void_p),
]
_shell32.SHCreateItemFromParsingName.restype = c_long


def _same_iid(raw, text: str) -> bool:
    got = ctypes.cast(raw, POINTER(_GUID)).contents
    want = _guid(text)
    return (
        got.Data1 == want.Data1
        and got.Data2 == want.Data2
        and got.Data3 == want.Data3
        and bytes(got.Data4) == bytes(want.Data4)
    )


def _method(ptr, index, restype, *argtypes):
    table = ctypes.cast(ptr, POINTER(POINTER(c_void_p)))
    return ctypes.WINFUNCTYPE(restype, c_void_p, *argtypes)(table.contents[index])


def _release(ptr) -> None:
    if ptr:
        _method(ptr, 2, wintypes.ULONG)(ptr)


def _wanted_file(path: str) -> bool:
    suffix = Path(path).suffix.lower()
    return suffix in _LOG_SUFFIXES or suffix == ""


def _is_folder(item) -> bool:
    attrs = wintypes.DWORD()
    code = _method(item, 6, c_long, wintypes.DWORD, POINTER(wintypes.DWORD))(
        item, _SFGAO_FOLDER, ctypes.byref(attrs)
    )
    if code & 0x80000000:
        return False
    return bool(attrs.value & _SFGAO_FOLDER)


def _item_path(item) -> str | None:
    shown = c_void_p()
    code = _method(item, 5, c_long, ctypes.c_uint, POINTER(c_void_p))(
        item, _SIGDN_FILESYSPATH, ctypes.byref(shown)
    )
    if code & 0x80000000 or not shown:
        return None
    try:
        return ctypes.wstring_at(shown)
    finally:
        _ole32.CoTaskMemFree(shown)


class _LogFilter:
    def __init__(self) -> None:
        query = ctypes.WINFUNCTYPE(c_long, c_void_p, POINTER(_GUID), POINTER(c_void_p))
        count = ctypes.WINFUNCTYPE(wintypes.ULONG, c_void_p)
        include = ctypes.WINFUNCTYPE(c_long, c_void_p, c_void_p)
        enum_flags = ctypes.WINFUNCTYPE(c_long, c_void_p, c_void_p, POINTER(wintypes.DWORD))

        class Vtbl(ctypes.Structure):
            _fields_ = [
                ("query", query),
                ("add", count),
                ("release", count),
                ("include", include),
                ("enum_flags", enum_flags),
            ]

        class Obj(ctypes.Structure):
            _fields_ = [("lpVtbl", POINTER(Vtbl))]

        self.show_all = False
        self._refs = 1
        self._query = query(self._query_interface)
        self._add = count(self._add_ref)
        self._release_cb = count(self._release_ref)
        self._include = include(self._include_item)
        self._enum_flags = enum_flags(self._get_enum_flags)
        self._vtbl = Vtbl(self._query, self._add, self._release_cb, self._include, self._enum_flags)
        self._obj = Obj(ctypes.pointer(self._vtbl))

    @property
    def ptr(self):
        return ctypes.cast(ctypes.pointer(self._obj), c_void_p)

    def _query_interface(self, _this, riid, out):
        if _same_iid(riid, _IID_UNKNOWN) or _same_iid(riid, _IID_SHELL_ITEM_FILTER):
            out[0] = self.ptr
            self._refs += 1
            return _S_OK
        out[0] = None
        return c_long(_E_NOINTERFACE).value

    def _add_ref(self, _this):
        self._refs += 1
        return self._refs

    def _release_ref(self, _this):
        self._refs -= 1
        return self._refs

    def _include_item(self, _this, item):
        if self.show_all or _is_folder(item):
            return _S_OK
        path = _item_path(item)
        if path is None or _wanted_file(path):
            return _S_OK
        return _S_FALSE

    def _get_enum_flags(self, _this, _item, flags):
        flags[0] = _ENUM_FLAGS
        return _S_OK


class _TypeEvents:
    def __init__(self, source: _LogFilter) -> None:
        query = ctypes.WINFUNCTYPE(c_long, c_void_p, POINTER(_GUID), POINTER(c_void_p))
        count = ctypes.WINFUNCTYPE(wintypes.ULONG, c_void_p)
        plain = ctypes.WINFUNCTYPE(c_long, c_void_p, c_void_p)
        changing = ctypes.WINFUNCTYPE(c_long, c_void_p, c_void_p, c_void_p)
        response = ctypes.WINFUNCTYPE(c_long, c_void_p, c_void_p, c_void_p, POINTER(c_long))

        class Vtbl(ctypes.Structure):
            _fields_ = [
                ("query", query),
                ("add", count),
                ("release", count),
                ("ok", plain),
                ("changing", changing),
                ("changed", plain),
                ("selection", plain),
                ("share", response),
                ("type_change", plain),
                ("overwrite", response),
            ]

        class Obj(ctypes.Structure):
            _fields_ = [("lpVtbl", POINTER(Vtbl))]

        self._source = source
        self._refs = 1
        self._query = query(self._query_interface)
        self._add = count(self._add_ref)
        self._release_cb = count(self._release_ref)
        self._plain = plain(self._nothing)
        self._changing = changing(self._nothing_folder)
        self._response = response(self._default_response)
        self._type_change = plain(self._on_type_change)
        self._vtbl = Vtbl(
            self._query,
            self._add,
            self._release_cb,
            self._plain,
            self._changing,
            self._plain,
            self._plain,
            self._response,
            self._type_change,
            self._response,
        )
        self._obj = Obj(ctypes.pointer(self._vtbl))

    @property
    def ptr(self):
        return ctypes.cast(ctypes.pointer(self._obj), c_void_p)

    def _query_interface(self, _this, riid, out):
        if _same_iid(riid, _IID_UNKNOWN) or _same_iid(riid, _IID_FILE_DIALOG_EVENTS):
            out[0] = self.ptr
            self._refs += 1
            return _S_OK
        out[0] = None
        return c_long(_E_NOINTERFACE).value

    def _add_ref(self, _this):
        self._refs += 1
        return self._refs

    def _release_ref(self, _this):
        self._refs -= 1
        return self._refs

    def _nothing(self, _this, _dialog):
        return _S_OK

    def _nothing_folder(self, _this, _dialog, _folder):
        return _S_OK

    def _default_response(self, _this, _dialog, _item, response):
        if response:
            response[0] = 0
        return _S_OK

    def _on_type_change(self, _this, dialog):
        index = wintypes.UINT()
        _method(dialog, 6, c_long, POINTER(wintypes.UINT))(dialog, ctypes.byref(index))
        self._source.show_all = index.value == 2
        return _S_OK


def _selected_paths(dialog) -> list[str]:
    array = c_void_p()
    code = _method(dialog, 27, c_long, POINTER(c_void_p))(dialog, ctypes.byref(array))
    if code & 0x80000000 or not array:
        return []
    try:
        count = wintypes.DWORD()
        _method(array, 7, c_long, POINTER(wintypes.DWORD))(array, ctypes.byref(count))
        paths: list[str] = []
        for index in range(count.value):
            item = c_void_p()
            item_code = _method(array, 8, c_long, wintypes.DWORD, POINTER(c_void_p))(
                array, index, ctypes.byref(item)
            )
            if item_code & 0x80000000 or not item:
                continue
            try:
                path = _item_path(item)
            finally:
                _release(item)
            if path:
                paths.append(path)
        return paths
    finally:
        _release(array)


def ask_log_files(
    owner,
    *,
    title: str = "로그 파일 선택",
    show_all: bool = False,
    initial: str = "",
) -> list[str]:
    """로그, 텍스트, 확장자 없는 파일을 여러 개 고른다. 취소하면 빈 목록이다."""
    started = _ole32.CoInitializeEx(None, _COINIT_APARTMENTTHREADED)
    start_code = started & 0xFFFFFFFF
    dialog = c_void_p()
    source = _LogFilter()
    source.show_all = show_all
    events = _TypeEvents(source)
    cookie = wintypes.DWORD()
    advised = False
    folder_item = _shell_item(initial)
    try:
        code = _ole32.CoCreateInstance(
            ctypes.byref(_guid(_CLSID_FILE_OPEN_DIALOG)),
            None,
            _CLSCTX_INPROC_SERVER,
            ctypes.byref(_guid(_IID_FILE_OPEN_DIALOG)),
            ctypes.byref(dialog),
        )
        if code & 0x80000000 or not dialog:
            raise OSError("파일 창을 열 수 없습니다.")

        class Spec(ctypes.Structure):
            _fields_ = [("name", c_wchar_p), ("spec", c_wchar_p)]

        labels = ("로그/텍스트", "모든 파일")
        specs = (Spec * 2)(Spec(labels[0], "*"), Spec(labels[1], "*"))
        type_code = _method(dialog, 4, c_long, wintypes.UINT, POINTER(Spec))(dialog, 2, specs)
        if type_code & 0x80000000:
            raise OSError("파일 형식을 지정할 수 없습니다.")
        _method(dialog, 5, c_long, wintypes.UINT)(dialog, 2 if show_all else 1)
        options = wintypes.DWORD()
        _method(dialog, 10, c_long, POINTER(wintypes.DWORD))(dialog, ctypes.byref(options))
        _method(dialog, 9, c_long, wintypes.DWORD)(
            dialog,
            options.value
            | _FOS_NOCHANGEDIR
            | _FOS_FORCEFILESYSTEM
            | _FOS_ALLOWMULTISELECT
            | _FOS_PATHMUSTEXIST
            | _FOS_FILEMUSTEXIST,
        )
        if folder_item:
            _method(dialog, 12, c_long, c_void_p)(dialog, folder_item)
        filter_code = _method(dialog, 26, c_long, c_void_p)(dialog, source.ptr)
        if filter_code & 0x80000000:
            raise OSError("파일 목록을 걸러 낼 수 없습니다.")
        advise_code = _method(dialog, 7, c_long, c_void_p, POINTER(wintypes.DWORD))(
            dialog, events.ptr, ctypes.byref(cookie)
        )
        advised = advise_code == _S_OK
        _method(dialog, 17, c_long, c_wchar_p)(dialog, title)
        show_code = _method(dialog, 3, c_long, wintypes.HWND)(dialog, owner or None) & 0xFFFFFFFF
        if show_code == _CANCELLED:
            return []
        if show_code >= 0x80000000:
            raise OSError("파일 창을 열 수 없습니다.")
        return _selected_paths(dialog)
    finally:
        if advised and dialog:
            _method(dialog, 8, c_long, wintypes.DWORD)(dialog, cookie)
        _release(folder_item)
        _release(dialog)
        if start_code in (_S_OK, _S_FALSE):
            _ole32.CoUninitialize()


def ask_upload_folder(owner, current: str = "") -> str:
    """탐색기 창에서 폴더로 들어가 고른다. 취소하면 빈 문자열이다."""
    started = _ole32.CoInitializeEx(None, _COINIT_APARTMENTTHREADED)
    start_code = started & 0xFFFFFFFF
    dialog = c_void_p()
    folder_item = _shell_item(current)
    result = c_void_p()
    try:
        code = _ole32.CoCreateInstance(
            ctypes.byref(_guid(_CLSID_FILE_OPEN_DIALOG)),
            None,
            _CLSCTX_INPROC_SERVER,
            ctypes.byref(_guid(_IID_FILE_OPEN_DIALOG)),
            ctypes.byref(dialog),
        )
        if code & 0x80000000 or not dialog:
            raise OSError("폴더 창을 열 수 없습니다.")
        options = wintypes.DWORD()
        _method(dialog, 10, c_long, POINTER(wintypes.DWORD))(dialog, ctypes.byref(options))
        _method(dialog, 9, c_long, wintypes.DWORD)(
            dialog,
            options.value | _FOS_NOCHANGEDIR | _FOS_PICKFOLDERS | _FOS_FORCEFILESYSTEM | _FOS_PATHMUSTEXIST,
        )
        if folder_item:
            _method(dialog, 12, c_long, c_void_p)(dialog, folder_item)
        _method(dialog, 17, c_long, c_wchar_p)(dialog, "업로드 폴더 선택")
        _method(dialog, 18, c_long, c_wchar_p)(dialog, "폴더 선택")
        show_code = _method(dialog, 3, c_long, wintypes.HWND)(dialog, owner or None) & 0xFFFFFFFF
        if show_code == _CANCELLED:
            return ""
        if show_code >= 0x80000000:
            raise OSError("폴더 창을 열 수 없습니다.")
        result_code = _method(dialog, 20, c_long, POINTER(c_void_p))(dialog, ctypes.byref(result))
        if result_code & 0x80000000 or not result:
            return ""
        return _directory_choice(_item_path(result) or "")
    finally:
        _release(result)
        _release(folder_item)
        _release(dialog)
        if start_code in (_S_OK, _S_FALSE):
            _ole32.CoUninitialize()


def _directory_choice(path: str) -> str:
    if not path:
        return ""
    candidate = Path(path)
    if candidate.is_file():
        return str(candidate.parent)
    return str(candidate)


def _shell_item(path: str):
    if not path:
        return None
    item = c_void_p()
    code = _shell32.SHCreateItemFromParsingName(path, None, ctypes.byref(_guid(_IID_SHELL_ITEM)), ctypes.byref(item))
    if code & 0x80000000 or not item:
        return None
    return item
