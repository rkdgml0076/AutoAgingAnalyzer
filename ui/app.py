"""로그 파일을 열고 걸러 보는 창."""

from __future__ import annotations

import csv
import os
import queue
import subprocess
import sys
import threading
import tkinter as tk
from dataclasses import dataclass
from datetime import datetime, time, timedelta
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from core.check import (
    FAIL_RULES,
    SERVER_ACK_LABELS,
    SERVER_ACKS,
    Finding,
    active_end,
    analyze,
    collect_upload_rows,
    fails_in_range,
    quiet_ended,
)
from core.event_log import load_event_dir, normalize_dir, save_event_dir, upload_new_fail_logs
from core.heartbeat import (
    ALIVE_INTERVAL,
    computer_name,
    delete_member_report,
    list_alive,
    load_settings as load_heartbeat_settings,
    missing_upload_rows,
    save_settings as save_heartbeat_settings,
    write_alive,
)
from core.reader import read_text
from ui.win_open import ask_log_files, ask_upload_folder

APP_NAME = "AutoAgingAnalyzer"
APP_VERSION = "1.55"
APP_TITLE = f"{APP_NAME} {APP_VERSION}"
_AUTO_REFRESH_MS = 30 * 60 * 1000
_HEARTBEAT_MS = int(ALIVE_INTERVAL.total_seconds() * 1000)

FONT = ("Malgun Gothic", 10)
PASS_COLOR = "#1b7f3a"
FAIL_COLOR = "#a12626"
MISS_COLOR = "#666666"

_GUIDE = """# 조회 기간
기준은 '시작' 시각부터 '종료' 시각까지의 로그를 기준으로 합니다.
조회 시각 변경 후 새로고침을 실행해야 반영됩니다.
날짜만 입력한 경우 시작은 00:00:00, 종료는 23:59:59로 적용합니다.
PASS, FAIL, N/A와 결과자료의 FAIL, N/A 기록은 이 구간을 기준으로 합니다.
조회 방식은 기간 지정, 현재까지, 최근 24시간, 기간 무시 중 하나만 선택합니다.
기간 지정: 입력한 시작·종료를 사용합니다.
현재까지: 새로고침마다 종료 시각을 현재 시·분으로 갱신합니다. 종료 시각은 당일 23:59가 아닙니다. 시작 시각은 바꾸지 않습니다.
최근 24시간: 시작은 현재 시각 기준 24시간 전, 종료는 현재 시각입니다. 새로고침마다 이 구간을 다시 계산합니다.
기간 무시: 조회 기간과 2시간 기준을 적용하지 않습니다. 선택된 FAIL 문구가 있으면 FAIL, 없으면 PASS입니다.
새로고침은 조회 줄에 있습니다.
FAIL: 기간 안에 선택된 FAIL이 있고, 로그가 2시간 이상 비지 않은 경우입니다.
N/A: 기간 안에 로그 시각이 없거나, 로그가 2시간 이상 빈 경우입니다. 비기 전의 FAIL 항목은 FAIL LOG에 남습니다.
PASS: 기간 안에 로그가 있고 선택된 FAIL이 없으며, 로그가 2시간 이상 비지 않은 경우입니다.
# 자동업로드
설정 칸의 자동업로드 버튼으로 FAIL LOG결과 자동 업로드 창을 엽니다. 버튼 옆에 켜짐, 꺼짐, 경로 필요가 표시됩니다. 체크, 경로, 폴더 선택을 그 창에서 지정합니다.
경로는 체크 전에 지정합니다. 이번 실행에서 폴더를 고르거나 경로를 지정한 뒤에만 FAIL_LOG_(로그파일명).txt를 기록합니다.
지난번에 저장된 경로만으로는 기록하지 않습니다. 프로그램 실행 시 본 항목은 해제 상태입니다.
PASS는 기록하지 않습니다.
동일 FAIL과 동일 N/A 종료 시각은 1회만 기록합니다.
FAIL이 있는 경우 해당 항목을 기록하고, 2시간 이상 로그가 없으면 N/A 항목을 뒤에 추가합니다.
FAIL이 없고 2시간 이상 로그가 없으면 N/A 항목만 기록합니다.
기간 내 로그가 없어 N/A인 파일은 기록하지 않습니다.
결과 저장은 이 PC에 화면 결과를 저장합니다. 자동업로드는 공유 폴더에 FAIL, N/A를 기록합니다.
# 생존 신고
설정 칸의 생존 신고 버튼으로 설정 창을 엽니다. 버튼 옆에 켜짐 또는 꺼짐이 표시됩니다.
구성원은 신고 내용을 작성하고, 1분마다 생존 보고 폴더에 디바이스 이름 파일을 갱신합니다.
관리자는 신고 내용을 작성하지 않습니다. 설정 창에서 구성원별 생존/무응답과 신고 내용을 확인합니다.
선택 삭제로 구성원 생존 파일과 해당 무응답 FAIL_LOG를 함께 지웁니다.
5분 이상 갱신이 없으면 자동업로드 폴더에 무응답을 기록합니다.
FAIL, PASS, N/A 판정과 자동업로드는 각 PC가 직접 수행합니다. 관리자를 거치지 않습니다.
관리자가 꺼져도 각 PC의 로컬 판정과 자동업로드는 그대로 동작합니다.
# 이벤트 항목
설정 칸의 이벤트 항목 버튼으로 설정 창을 엽니다. 목록이 길면 오른쪽 스크롤바로 이동합니다.
선택된 테스트 항목만 FAIL로 집계합니다. 선택 변경 시 열린 파일의 판정에 즉시 반영합니다.
이름에 Reset이 있으면 RESET 아래에, Ack가 있으면 ACK 아래에 모읍니다. 항목이 창보다 많으면 아래로 스크롤합니다.
Metering FAIL, Power On Reset, Server Ack는 실행 시 해제되어 있습니다.
Server Ack를 체크하면 +NNMI:4 세 항목을 고를 수 있습니다. 고른 문자열이 AT+QLWULDATAEX 또는 AT+QLWULDATA 출력 후 2분 안에 없으면 Server Ack not Recevied를 그 송신마다 자동업로드에 남깁니다. 화면의 PASS, FAIL, N/A에는 넣지 않습니다.
항목은 프로토콜 1.5버전 ACK, 프로토콜 1.7버전 ACK, 프로토콜 2.0버전 ACK로 표시합니다. 로그에서는 +NNMI:4,A3011010, +NNMI:4,A4011010, +NNMI:4,B1011010입니다. 해제된 항목은 남기지 않습니다.
+NNMI:5 이후가 그 2분 안에 있으면 미수신으로 보지 않습니다. Unconfirmed Server Ack로 그 줄을 따로 남깁니다. 콜론 뒤의 내용은 아직 정해지지 않았습니다.
그 2분 안에 +QLWULDATASTATUS:4가 없으면 데이터 송신 후 2분 안에 딜리버리 ACK 없음을 그 송신마다 남깁니다.
# 파일 열기, 새로고침, 결과 저장
파일 열기와 결과 저장은 열린 파일 옆에 있습니다. 파일 열기는 현재 목록 뒤에 파일을 추가합니다.
새로고침은 조회 줄에 있고, 현재 열린 파일만 다시 읽습니다. 열린 파일이 있으면 30분마다 새로고침합니다.
결과 저장은 이 PC에 화면의 PASS, FAIL, N/A를 저장합니다. 원본 로그는 복사하지 않습니다. 공유 폴더 기록은 자동업로드입니다.
# 열린 파일
결과 색은 PASS, FAIL, N/A입니다.
선택 삭제와 Clear는 화면 목록에서만 제거합니다. 디스크의 로그 파일은 삭제하지 않습니다.
Clear는 확인 후 목록 전체를 비웁니다.
열린 파일 이름 더블클릭 시 해당 로그를 엽니다.
우클릭 시 연결 프로그램을 지정합니다.
"""


@dataclass
class LoadedLog:
    path: Path
    text: str
    findings: list[Finding]
    stamps: tuple[datetime, ...]


def enable_windows_dpi() -> None:
    if sys.platform != "win32":
        return
    try:
        import ctypes

        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("NTMORE.AutoAgingAnalyzer")
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        return


class LogAnalyzerApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title(APP_TITLE)
        self.geometry("1100x720")
        self.minsize(800, 520)

        self.files: list[LoadedLog] = []

        now = datetime.now().replace(second=0, microsecond=0)
        self.range_start = datetime.combine(now.date(), time.min)
        self.range_end = now
        self.start_var = tk.StringVar(value=f"{now:%Y-%m-%d} 00:00")
        self.end_var = tk.StringVar(value=f"{now:%Y-%m-%d %H:%M}")
        self._manual_end = f"{now:%Y-%m-%d %H:%M}"
        self.ignore_dates = tk.BooleanVar(value=False)
        self.end_is_today = tk.BooleanVar(value=False)
        self.last_24h = tk.BooleanVar(value=False)
        self.period_mode = tk.StringVar(value="range")
        self._last_upload_at: datetime | None = None
        self._saved_start = self.start_var.get()
        self._saved_end = self.end_var.get()
        self.status_var = tk.StringVar(value="준비")
        off_by_default = {"Metering FAIL", "Power On Reset"}
        self.rule_vars = {
            rule.name: tk.BooleanVar(value=rule.name not in off_by_default) for rule in FAIL_RULES
        }
        self.server_ack_enabled = tk.BooleanVar(value=False)
        self.ack_vars = {token: tk.BooleanVar(value=True) for token in SERVER_ACKS}
        remembered = normalize_dir(load_event_dir())
        self.upload_dir_var = tk.StringVar(value=remembered)
        self._upload_dir_seen = remembered
        self._upload_dir_confirmed = False
        self.upload_enabled = tk.BooleanVar(value=False)
        heartbeat = load_heartbeat_settings()
        self.heartbeat_enabled = tk.BooleanVar(value=bool(heartbeat["enabled"]))
        self.heartbeat_role = tk.StringVar(value=str(heartbeat["role"]))
        self.heartbeat_dir_var = tk.StringVar(value=str(heartbeat["alive_dir"]))
        self.heartbeat_note_var = tk.StringVar(value=str(heartbeat["note"]))
        self._syncing_files = False
        self._load_generation = 0
        self._load_active = False
        self._load_polling = False
        self._load_queue: queue.Queue = queue.Queue()
        self._upload_error = ""
        self._auto_refresh_job: str | None = None
        self._heartbeat_job: str | None = None
        self._redraw_job: str | None = None

        self._build()
        self.bind("<Control-o>", lambda _event: self.open_file())
        self.bind("<Control-O>", lambda _event: self.open_file())
        self._apply_icon()
        self._schedule_auto_refresh()
        self._schedule_heartbeat()
        self._fit_to_work_area()
        self._enable_caption_zoom()

    def _apply_icon(self) -> None:
        base = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent.parent))
        png = base / "ntmore.png"
        ico = base / "ntmore.ico"
        if png.is_file():
            try:
                image = tk.PhotoImage(file=str(png))
                self.iconphoto(True, image)
                self._icon_image = image
            except tk.TclError:
                pass
        if ico.is_file():
            try:
                self.iconbitmap(str(ico))
            except tk.TclError:
                pass
            self._set_windows_icon(ico)

    def _set_windows_icon(self, ico: Path) -> None:
        if sys.platform != "win32":
            return
        import ctypes

        self.update_idletasks()
        user32 = ctypes.windll.user32
        user32.GetParent.argtypes = [ctypes.c_void_p]
        user32.GetParent.restype = ctypes.c_void_p
        user32.LoadImageW.argtypes = [
            ctypes.c_void_p,
            ctypes.c_wchar_p,
            ctypes.c_uint,
            ctypes.c_int,
            ctypes.c_int,
            ctypes.c_uint,
        ]
        user32.LoadImageW.restype = ctypes.c_void_p
        user32.SendMessageW.argtypes = [ctypes.c_void_p, ctypes.c_uint, ctypes.c_size_t, ctypes.c_void_p]
        user32.SendMessageW.restype = ctypes.c_void_p
        hwnd = user32.GetParent(self.winfo_id()) or self.winfo_id()
        big = user32.LoadImageW(None, str(ico), 1, 32, 32, 0x10)
        small = user32.LoadImageW(None, str(ico), 1, 16, 16, 0x10)
        if big:
            user32.SendMessageW(hwnd, 0x80, 1, big)
        if small:
            user32.SendMessageW(hwnd, 0x80, 0, small)

    def _build(self) -> None:
        style = ttk.Style(self)
        if "vista" in style.theme_names():
            style.theme_use("vista")
        style.configure(".", font=FONT)
        style.configure("Treeview", font=FONT, rowheight=24)
        style.configure("Treeview.Heading", font=(FONT[0], FONT[1], "bold"))
        style.configure("Small.TButton", font=(FONT[0], 9), padding=(6, 0))

        menu = tk.Menu(self)
        file_menu = tk.Menu(menu, tearoff=0)
        file_menu.add_command(label="열기", accelerator="Ctrl+O", command=self.open_file)
        file_menu.add_command(label="새로고침", command=self.refresh_files)
        file_menu.add_command(label="선택 삭제", command=self._delete_selected_file)
        file_menu.add_command(label="Clear", command=self.clean_files)
        file_menu.add_command(label="결과 저장", command=self.save_results)
        file_menu.add_separator()
        file_menu.add_command(label="종료", command=self.destroy)
        menu.add_cascade(label="파일", menu=file_menu)
        self.config(menu=menu)

        query = ttk.LabelFrame(self, text="조회", padding=(12, 8, 12, 8))
        query.pack(fill="x", padx=12, pady=(10, 0))
        period = ttk.Frame(query)
        period.pack(fill="x")
        ttk.Label(period, text="시작").pack(side="left")
        self.start_entry = ttk.Entry(period, textvariable=self.start_var, width=18)
        self.start_entry.pack(side="left", padx=(8, 0))
        ttk.Label(period, text="종료").pack(side="left", padx=(12, 4))
        self.end_entry = ttk.Entry(period, textvariable=self.end_var, width=18)
        self.end_entry.pack(side="left")
        ttk.Label(period, text="YYYY-MM-DD HH:MM").pack(side="left", padx=(8, 0))
        ttk.Button(period, text="새로고침", command=self.refresh_files).pack(side="left", padx=(12, 0))

        period_opts = ttk.Frame(query)
        period_opts.pack(fill="x", pady=(8, 0))
        for value, text in (
            ("range", "기간 지정"),
            ("until_now", "현재까지"),
            ("last_24h", "최근 24시간"),
            ("ignore", "기간 무시"),
        ):
            ttk.Radiobutton(
                period_opts,
                text=text,
                value=value,
                variable=self.period_mode,
                command=self._on_period_mode,
            ).pack(side="left", padx=(0, 12))

        setup = ttk.LabelFrame(self, text="설정", padding=(12, 8, 12, 8))
        setup.pack(fill="x", padx=12, pady=(8, 0))
        settings = ttk.Frame(setup)
        settings.pack(fill="x")
        ttk.Button(settings, text="자동업로드", command=self.show_upload_settings).pack(side="left")
        self.upload_state = tk.StringVar(value="꺼짐")
        ttk.Label(settings, textvariable=self.upload_state).pack(side="left", padx=(8, 16))
        ttk.Button(settings, text="이벤트 항목", command=self.show_rule_settings).pack(side="left")
        ttk.Button(settings, text="생존 신고", command=self.show_heartbeat_settings).pack(
            side="left", padx=(8, 0)
        )
        self.heartbeat_state = tk.StringVar(value="꺼짐")
        ttk.Label(settings, textvariable=self.heartbeat_state).pack(side="left", padx=(8, 0))
        self._add_guide_mark(settings)
        self._refresh_feature_states()

        loaded_frame = ttk.Frame(self, padding=(12, 4, 12, 4))
        loaded_frame.pack(fill="x")
        loaded_header = ttk.Frame(loaded_frame)
        loaded_header.pack(fill="x")
        ttk.Label(loaded_header, text="열린 파일").pack(side="left")
        ttk.Button(loaded_header, text="파일 열기", command=self.open_file).pack(side="left", padx=(12, 0))
        ttk.Button(loaded_header, text="결과 저장", command=self.save_results).pack(side="left", padx=(8, 0))
        ttk.Button(
            loaded_header, text="Clear", style="Small.TButton", command=self.clean_files
        ).pack(side="right")
        ttk.Button(
            loaded_header, text="선택 삭제", style="Small.TButton", command=self._delete_selected_file
        ).pack(side="right", padx=(0, 8))
        loaded_box = ttk.Frame(loaded_frame)
        loaded_box.pack(fill="x", pady=(4, 0))
        self.file_list = ttk.Treeview(
            loaded_box,
            columns=("result", "path"),
            show="headings",
            height=5,
            selectmode="browse",
        )
        self.file_list.heading("result", text="결과")
        self.file_list.heading("path", text="파일")
        self.file_list.column("result", width=80, minwidth=70, anchor="center", stretch=False)
        self.file_list.column("path", width=760, minwidth=240, anchor="w", stretch=False)
        self.file_list.tag_configure("PASS", foreground=PASS_COLOR)
        self.file_list.tag_configure("FAIL", foreground=FAIL_COLOR)
        self.file_list.tag_configure("NA", foreground=MISS_COLOR)
        loaded_y = ttk.Scrollbar(loaded_box, orient="vertical", command=self.file_list.yview)
        loaded_x = ttk.Scrollbar(loaded_box, orient="horizontal", command=self.file_list.xview)
        self.file_list.configure(yscrollcommand=loaded_y.set, xscrollcommand=loaded_x.set)
        self.file_list.grid(row=0, column=0, sticky="ew")
        loaded_y.grid(row=0, column=1, sticky="ns")
        loaded_x.grid(row=1, column=0, sticky="ew")
        loaded_box.columnconfigure(0, weight=1)
        self.file_list.bind("<<TreeviewSelect>>", self._on_loaded_file)
        self.file_list.bind("<Double-1>", self._on_file_double_click)
        self.file_list.bind("<Delete>", self._delete_selected_file)
        self.file_list.bind("<Button-3>", self._on_file_right_click)
        self.file_list.bind("<Shift-MouseWheel>", self._scroll_x)

        status = ttk.Frame(self, padding=(12, 6))
        status.pack(side="bottom", fill="x")
        ttk.Label(status, textvariable=self.status_var).pack(side="left")
        self.pass_status = tk.Label(status, font=FONT, fg=PASS_COLOR)
        self.fail_status = tk.Label(status, font=FONT, fg=FAIL_COLOR)
        self.na_status = tk.Label(status, font=FONT, fg=MISS_COLOR)

        files_frame = ttk.Frame(self, padding=(12, 0, 12, 8))
        files_frame.pack(fill="both", expand=True)
        ttk.Label(files_frame, text="FAIL LOG").pack(anchor="w")
        file_box = ttk.Frame(files_frame)
        file_box.pack(fill="both", expand=True, pady=(4, 0))
        self.file_tree = ttk.Treeview(
            file_box,
            columns=("item", "line", "content"),
            show="headings",
            selectmode="browse",
        )
        self.file_tree.heading("item", text="항목")
        self.file_tree.heading("line", text="줄")
        self.file_tree.heading("content", text="내용")
        self.file_tree.column("item", width=180, minwidth=80, anchor="w", stretch=False)
        self.file_tree.column("line", width=70, minwidth=50, anchor="e", stretch=False)
        self.file_tree.column("content", width=520, minwidth=200, anchor="w", stretch=False)
        self.file_tree.tag_configure("GROUP", background="#e7eef6", font=(FONT[0], FONT[1], "bold"))
        self.file_tree.tag_configure("FAIL", foreground=FAIL_COLOR)
        file_ysb = ttk.Scrollbar(file_box, orient="vertical", command=self.file_tree.yview)
        file_xsb = ttk.Scrollbar(file_box, orient="horizontal", command=self.file_tree.xview)
        self.file_tree.configure(yscrollcommand=file_ysb.set, xscrollcommand=file_xsb.set)
        self.file_tree.grid(row=0, column=0, sticky="nsew")
        file_ysb.grid(row=0, column=1, sticky="ns")
        file_xsb.grid(row=1, column=0, sticky="ew")
        file_box.rowconfigure(0, weight=1)
        file_box.columnconfigure(0, weight=1)
        self.file_tree.bind("<<TreeviewSelect>>", self._on_file_selected)
        self.file_tree.bind("<Control-c>", self._copy_fail_log)
        self.file_tree.bind("<Control-C>", self._copy_fail_log)
        self.file_tree.bind("<Shift-MouseWheel>", self._scroll_x)

    def _circle_photo(self, size: int, fill: str, surface: str) -> tk.PhotoImage:
        image = tk.PhotoImage(width=size, height=size)
        fill_rgb = self.winfo_rgb(fill)
        surface_rgb = self.winfo_rgb(surface)
        center = size / 2
        radius = size / 2 - 0.75
        rows = []
        for y in range(size):
            row = []
            for x in range(size):
                distance = ((x + 0.5 - center) ** 2 + (y + 0.5 - center) ** 2) ** 0.5
                cover = max(0.0, min(1.0, radius - distance + 0.65))
                color = tuple(
                    round((fill_rgb[channel] * cover + surface_rgb[channel] * (1 - cover)) * 255 / 65535)
                    for channel in range(3)
                )
                row.append(f"#{color[0]:02x}{color[1]:02x}{color[2]:02x}")
            rows.append("{" + " ".join(row) + "}")
        image.put(" ".join(rows))
        return image

    def _add_guide_mark(self, parent: ttk.Frame) -> None:
        size = 34
        surface = ttk.Style(parent).lookup("TFrame", "background") or self.cget("bg")
        normal = self._circle_photo(size, "#1a5fb4", surface)
        hover = self._circle_photo(size, "#154a8a", surface)
        self._guide_photos = (normal, hover)
        mark = tk.Canvas(
            parent,
            width=size,
            height=size,
            highlightthickness=0,
            borderwidth=0,
            bg=surface,
            cursor="hand2",
        )
        mark.pack(side="right", padx=(8, 2))
        circle = mark.create_image(size / 2, size / 2, image=normal)
        text = mark.create_text(
            size / 2,
            size / 2,
            text="?",
            fill="#ffffff",
            font=(FONT[0], 13, "bold"),
        )
        center = size / 2
        box = mark.bbox(text)
        if box:
            mark.move(
                text,
                center - (box[0] + box[2]) / 2,
                center - (box[1] + box[3]) / 2 - 1,
            )
        mark.bind("<Button-1>", lambda _event: self.show_guide())
        tip: dict[str, tk.Toplevel | None] = {"win": None}

        def show_tip(_event: object) -> None:
            mark.itemconfigure(circle, image=hover)
            if tip["win"] is not None:
                return
            win = tk.Toplevel(mark)
            win.overrideredirect(True)
            win.attributes("-topmost", True)
            tk.Label(
                win,
                text="사용 안내",
                font=FONT,
                bg="#fff8dc",
                relief="solid",
                borderwidth=1,
                padx=6,
                pady=2,
            ).pack()
            win.update_idletasks()
            win.geometry(f"+{mark.winfo_rootx()}+{mark.winfo_rooty() + mark.winfo_height() + 4}")
            tip["win"] = win

        def hide_tip(_event: object) -> None:
            mark.itemconfigure(circle, image=normal)
            win = tip["win"]
            tip["win"] = None
            if win is not None:
                win.destroy()

        mark.bind("<Enter>", show_tip)
        mark.bind("<Leave>", hide_tip)

    def show_guide(self) -> None:
        current = getattr(self, "_guide_window", None)
        if current is not None and current.winfo_exists():
            current.lift()
            current.focus_set()
            return
        popup = tk.Toplevel(self)
        self._guide_window = popup
        popup.title("사용 안내")
        popup.transient(self)
        popup.geometry("672x552")
        popup.minsize(360, 240)
        ttk.Button(popup, text="닫기", command=popup.destroy).pack(side="bottom", pady=(0, 12))
        frame = ttk.Frame(popup, padding=12)
        frame.pack(fill="both", expand=True)
        frame.rowconfigure(0, weight=1)
        frame.columnconfigure(0, weight=1)
        text = tk.Text(frame, wrap="word", font=(FONT[0], 12), height=18, relief="flat")
        scroll = ttk.Scrollbar(frame, orient="vertical", command=text.yview)
        text.configure(yscrollcommand=scroll.set)
        text.grid(row=0, column=0, sticky="nsew")
        scroll.grid(row=0, column=1, sticky="ns")
        text.tag_configure("heading", font=(FONT[0], 12, "bold"), spacing1=10, spacing3=2)
        text.tag_configure("item", spacing3=8)
        shown = []
        for line in _GUIDE.splitlines():
            if line.startswith("# ") or not line.strip():
                shown.append(line)
            else:
                shown.append(f"· {line}")
        guide_text = "\n".join(shown)
        text.insert("1.0", guide_text)
        for index, line in enumerate(guide_text.splitlines(), start=1):
            if not line.strip():
                continue
            if line.startswith("# "):
                text.tag_add("heading", f"{index}.0", f"{index}.end")
            else:
                text.tag_add("item", f"{index}.0", f"{index}.end")
        text.configure(state="disabled")

        def on_wheel(event: tk.Event) -> str:
            text.yview_scroll(int(-event.delta / 120), "units")
            return "break"

        text.bind("<MouseWheel>", on_wheel)
        popup.bind("<MouseWheel>", on_wheel)
        popup.bind("<Escape>", lambda _event: popup.destroy())
        self._enable_caption_zoom(popup)
        popup.focus_set()

    def _fit_to_work_area(self) -> None:
        self.update_idletasks()
        if sys.platform != "win32":
            return
        import ctypes
        from ctypes import wintypes

        area = wintypes.RECT()
        user32 = ctypes.windll.user32
        if not user32.SystemParametersInfoW(0x0030, 0, ctypes.byref(area), 0):
            return
        user32.GetParent.argtypes = [ctypes.c_void_p]
        user32.GetParent.restype = ctypes.c_void_p
        user32.GetWindowRect.argtypes = [ctypes.c_void_p, ctypes.POINTER(wintypes.RECT)]
        user32.GetWindowRect.restype = ctypes.c_int
        hwnd = user32.GetParent(self.winfo_id()) or self.winfo_id()
        frame = wintypes.RECT()
        if not user32.GetWindowRect(hwnd, ctypes.byref(frame)):
            return
        client_w = self.winfo_width()
        client_h = self.winfo_height()
        chrome_w = max(0, (frame.right - frame.left) - client_w)
        chrome_h = max(0, (frame.bottom - frame.top) - client_h)
        work_w = area.right - area.left
        work_h = area.bottom - area.top
        width = min(client_w, max(self.minsize()[0], work_w - chrome_w))
        height = min(client_h, max(self.minsize()[1], work_h - chrome_h))
        x = area.left + max(0, (work_w - width - chrome_w) // 2)
        y = area.top + max(0, (work_h - height - chrome_h) // 2)
        self.geometry(f"{int(width)}x{int(height)}+{int(x)}+{int(y)}")

    def _toggle_zoom(self, window: tk.Misc | None = None) -> None:
        target = self if window is None else window
        target.state("normal" if target.state() == "zoomed" else "zoomed")

    def _enable_caption_zoom(self, window: tk.Misc | None = None) -> None:
        if sys.platform != "win32":
            return
        import ctypes

        target = self if window is None else window
        target.update_idletasks()
        user32 = ctypes.windll.user32
        user32.GetParent.argtypes = [ctypes.c_void_p]
        user32.GetParent.restype = ctypes.c_void_p
        user32.GetWindowLongW.argtypes = [ctypes.c_void_p, ctypes.c_int]
        user32.GetWindowLongW.restype = ctypes.c_ulong
        user32.SetWindowLongW.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_ulong]
        user32.SetWindowLongW.restype = ctypes.c_ulong
        user32.SetWindowPos.argtypes = [
            ctypes.c_void_p,
            ctypes.c_void_p,
            ctypes.c_int,
            ctypes.c_int,
            ctypes.c_int,
            ctypes.c_int,
            ctypes.c_uint,
        ]
        user32.SetWindowPos.restype = ctypes.c_int
        user32.SetWindowLongPtrW.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_void_p]
        user32.SetWindowLongPtrW.restype = ctypes.c_void_p
        user32.CallWindowProcW.argtypes = [
            ctypes.c_void_p,
            ctypes.c_void_p,
            ctypes.c_uint,
            ctypes.c_size_t,
            ctypes.c_ssize_t,
        ]
        user32.CallWindowProcW.restype = ctypes.c_ssize_t

        hwnd = user32.GetParent(target.winfo_id()) or target.winfo_id()
        style = user32.GetWindowLongW(hwnd, -16)
        user32.SetWindowLongW(hwnd, -16, style | 0x00010000)
        user32.SetWindowPos(hwnd, None, 0, 0, 0, 0, 0x0027)

        wndproc_type = ctypes.WINFUNCTYPE(
            ctypes.c_ssize_t, ctypes.c_void_p, ctypes.c_uint, ctypes.c_size_t, ctypes.c_ssize_t
        )

        target._caption_zoom_pending = False

        def wndproc(hwnd, msg, wparam, lparam):
            if msg == 0x00A3 and wparam == 2:
                target._caption_zoom_pending = True
                return 0
            return user32.CallWindowProcW(target._caption_proc, hwnd, msg, wparam, lparam)

        target._caption_wndproc = wndproc_type(wndproc)
        target._caption_proc = user32.SetWindowLongPtrW(hwnd, -4, target._caption_wndproc)
        self._poll_caption_zoom(target)

    def _poll_caption_zoom(self, target: tk.Misc) -> None:
        if not target.winfo_exists():
            return
        if getattr(target, "_caption_zoom_pending", False):
            target._caption_zoom_pending = False
            try:
                self._toggle_zoom(target)
            except tk.TclError:
                return
        target.after(50, lambda: self._poll_caption_zoom(target))

    def open_file(self) -> None:
        try:
            selected = ask_log_files(self.winfo_id())
        except OSError:
            selected = filedialog.askopenfilenames(
                title="로그 파일 선택",
                filetypes=[
                    ("로그/텍스트", "*.log *.txt *.out *"),
                    ("모든 파일", "*"),
                ],
            )
        if not selected:
            return
        self._load_paths([Path(item) for item in selected], append=True)

    def _load_paths(self, paths: list[Path], append: bool = False) -> None:
        if not self.ignore_dates.get():
            period = self._read_range()
            if period is None:
                return
            self.range_start, self.range_end = period
        self._load_generation += 1
        generation = self._load_generation
        self._load_active = True
        total = len(paths)
        self._show_message(f"읽는 중... 0/{total}")
        self.update_idletasks()
        threading.Thread(
            target=self._load_worker,
            args=(list(paths), generation, append),
            daemon=True,
        ).start()
        self._schedule_drain()

    def _load_worker(self, paths: list[Path], generation: int, append: bool) -> None:
        loaded: list[LoadedLog] = []
        errors: list[str] = []
        total = len(paths)
        try:
            for index, path in enumerate(paths, start=1):
                if generation != self._load_generation:
                    return
                self._load_queue.put(
                    ("progress", generation, f"읽는 중... {index}/{total} · {path.name}")
                )
                try:
                    text = read_text(path)
                except OSError as exc:
                    errors.append(f"{path.name}: {exc}")
                    continue
                checked = analyze(text)
                loaded.append(
                    LoadedLog(
                        path=path,
                        text=text,
                        findings=checked.findings,
                        stamps=checked.stamps,
                    )
                )
        except Exception as exc:
            errors.append(str(exc))
        self._load_queue.put(("done", generation, loaded, errors, append))

    def _schedule_drain(self) -> None:
        if self._load_polling:
            return
        self._load_polling = True
        self.after(50, self._drain_load)

    def _drain_load(self) -> None:
        self._load_polling = False
        if not self.winfo_exists():
            return
        try:
            while True:
                message = self._load_queue.get_nowait()
                kind = message[0]
                generation = message[1]
                if generation != self._load_generation:
                    continue
                if kind == "progress":
                    self._show_message(message[2])
                    continue
                self._load_active = False
                self._finish_load(message[2], message[3], message[4])
                return
        except queue.Empty:
            pass
        if self._load_active:
            self._schedule_drain()

    def _finish_load(self, loaded: list[LoadedLog], errors: list[str], append: bool) -> None:
        if errors:
            messagebox.showerror("파일을 열 수 없습니다", "\n".join(errors))
        if not loaded:
            if not self.files:
                self._show_message("준비")
            return
        if append:
            self._merge_loaded(loaded)
        else:
            self.files = loaded
        self._show_message("결과 표시 중...")
        self.update_idletasks()
        self._fill_file_list()
        self._fill_file_tree()
        self._set_status()
        self._show_first_result()
        self._queue_fail_upload()

    def _merge_loaded(self, loaded: list[LoadedLog]) -> None:
        incoming = {item.path.resolve(): item for item in loaded}
        merged: list[LoadedLog] = []
        seen: set[Path] = set()
        for item in self.files:
            key = item.path.resolve()
            seen.add(key)
            merged.append(incoming.get(key, item))
        for item in loaded:
            key = item.path.resolve()
            if key not in seen:
                merged.append(item)
                seen.add(key)
        self.files = merged

    def _file_label(self, item: LoadedLog) -> str:
        name = item.path.name
        if sum(other.path.name == name for other in self.files) > 1:
            return f"{item.path.parent.name}\\{name}"
        return name

    def save_results(self) -> None:
        if not self.files:
            messagebox.showinfo(APP_TITLE, "먼저 파일을 여세요.")
            return
        path_str = filedialog.asksaveasfilename(
            title="결과 저장",
            defaultextension=".csv",
            filetypes=[("CSV", "*.csv"), ("텍스트", "*.txt")],
            initialfile="AutoAgingAnalyzer_결과.csv",
        )
        if not path_str:
            return
        path = Path(path_str)
        try:
            self._write_results(path)
        except OSError as exc:
            messagebox.showerror("저장할 수 없습니다", str(exc))
            return
        self._show_message(f"저장했습니다 · {path}")

    def _write_results(self, path: Path) -> None:
        condition = self._condition_text()
        tests = ", ".join(name for name, var in self.rule_vars.items() if var.get())
        rows = []
        fail_groups = []
        for item in self.files:
            result = self._file_result(item)
            fails = self._period_fails(item)
            names = list(dict.fromkeys(finding.name for finding in fails))
            rows.append((result, self._file_label(item), str(item.path), ", ".join(names)))
            if fails:
                fail_groups.append(
                    (
                        self._file_label(item),
                        str(item.path),
                        [
                            (
                                finding.name,
                                "" if finding.line_no is None else str(finding.line_no),
                                finding.content,
                            )
                            for finding in fails
                        ],
                    )
                )
        counts = {name: sum(result == name for result, *_rest in rows) for name in ("PASS", "FAIL", "N/A")}
        if path.suffix.lower() == ".csv":
            with path.open("w", encoding="utf-8-sig", newline="") as handle:
                writer = csv.writer(handle)
                writer.writerow(["프로그램", APP_TITLE])
                writer.writerow(["조건", condition])
                writer.writerow(["이벤트 항목", tests])
                writer.writerow(["PASS", counts["PASS"]])
                writer.writerow(["FAIL", counts["FAIL"]])
                writer.writerow(["N/A", counts["N/A"]])
                writer.writerow([])
                writer.writerow(["결과", "파일", "경로", "FAIL 항목"])
                writer.writerows(rows)
                for name, full, findings in fail_groups:
                    writer.writerow([])
                    writer.writerow(["파일", name])
                    writer.writerow(["경로", full])
                    writer.writerow(["항목", "줄", "내용"])
                    writer.writerows(findings)
            return
        lines = [
            APP_TITLE,
            f"조건: {condition}",
            f"이벤트 항목: {tests}",
            f"PASS {counts['PASS']} · FAIL {counts['FAIL']} · N/A {counts['N/A']}",
            "",
            "결과\t파일\t경로\tFAIL 항목",
            *(f"{result}\t{name}\t{full}\t{found}" for result, name, full, found in rows),
        ]
        for name, full, findings in fail_groups:
            lines.extend(
                [
                    "",
                    f"파일: {name}",
                    f"경로: {full}",
                    "항목\t줄\t내용",
                    *(f"{item_name}\t{line}\t{content}" for item_name, line, content in findings),
                ]
            )
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    def refresh_files(self) -> None:
        if not self.files:
            messagebox.showinfo(APP_TITLE, "먼저 파일을 여세요.")
            return
        self._load_paths([item.path for item in self.files])

    def _schedule_auto_refresh(self) -> None:
        self._auto_refresh_job = self.after(_AUTO_REFRESH_MS, self._auto_refresh)

    def _auto_refresh(self) -> None:
        self._auto_refresh_job = None
        if self.files and not self._load_active:
            self._load_paths([item.path for item in self.files])
        if self.winfo_exists():
            self._schedule_auto_refresh()

    def destroy(self) -> None:
        if self._auto_refresh_job is not None:
            self.after_cancel(self._auto_refresh_job)
            self._auto_refresh_job = None
        if self._heartbeat_job is not None:
            self.after_cancel(self._heartbeat_job)
            self._heartbeat_job = None
        if self._redraw_job is not None:
            self.after_cancel(self._redraw_job)
            self._redraw_job = None
        self._store_heartbeat_settings()
        super().destroy()


    def _schedule_heartbeat(self) -> None:
        self._heartbeat_job = self.after(_HEARTBEAT_MS, self._heartbeat_tick)

    def _heartbeat_tick(self) -> None:
        self._heartbeat_job = None
        try:
            self._run_heartbeat()
        except Exception:
            pass
        if self.winfo_exists():
            self._schedule_heartbeat()

    def _run_heartbeat(self) -> None:
        if not self.heartbeat_enabled.get():
            return
        self._fill_default_heartbeat_dir()
        alive_dir = normalize_dir(self.heartbeat_dir_var.get())
        if not alive_dir:
            return
        role = self.heartbeat_role.get()
        note = self.heartbeat_note_var.get()
        if role == "구성원":
            def work(folder=alive_dir, text=note) -> None:
                try:
                    write_alive(folder, text)
                except OSError as exc:
                    self.after(0, lambda message=str(exc): self._note_upload_error(message))

            threading.Thread(target=work, daemon=True).start()
            return
        if role != "관리자":
            return
        upload_on = self.upload_enabled.get() and self._upload_dir_confirmed
        upload_dir = normalize_dir(self.upload_dir_var.get()) if upload_on else ""
        condition = self._condition_text() if upload_on else ""

        def work(folder=alive_dir, target=upload_dir, current=condition, do_upload=upload_on) -> None:
            try:
                rows = list_alive(folder, exclude=computer_name())
            except OSError as exc:
                self.after(0, lambda message=str(exc): self._note_upload_error(message))
                return
            self.after(0, lambda items=rows: self._fill_heartbeat_list(items))
            if not do_upload or not target:
                return
            stale = [(host, stamp, note) for host, status, stamp, note in rows if status == "무응답"]
            groups = missing_upload_rows(stale)
            if not groups:
                return
            try:
                written = upload_new_fail_logs(groups, condition=current, directory=Path(target))
            except OSError as exc:
                self.after(0, lambda message=str(exc): self._note_upload_error(message))
                return
            if written:
                self.after(0, lambda count=len(written): self._note_upload(count))

        threading.Thread(target=work, daemon=True).start()

    def _fill_default_heartbeat_dir(self) -> None:
        if normalize_dir(self.heartbeat_dir_var.get()):
            return
        upload_dir = normalize_dir(self.upload_dir_var.get())
        if not upload_dir:
            return
        self.heartbeat_dir_var.set(str(Path(upload_dir) / "alive"))

    def _store_heartbeat_settings(self, _event: object = None) -> None:
        self._fill_default_heartbeat_dir()
        normalized = normalize_dir(self.heartbeat_dir_var.get())
        if normalized != self.heartbeat_dir_var.get():
            self.heartbeat_dir_var.set(normalized)
        save_heartbeat_settings(
            enabled=self.heartbeat_enabled.get(),
            role=self.heartbeat_role.get(),
            alive_dir=normalized,
            note=self.heartbeat_note_var.get(),
        )

    def _on_heartbeat_changed(self, _event: object = None) -> None:
        self._store_heartbeat_settings()
        self._sync_heartbeat_popup()
        self._refresh_feature_states()
        if self.heartbeat_enabled.get():
            self._run_heartbeat()

    def _choose_heartbeat_dir(self) -> None:
        current = self.heartbeat_dir_var.get().strip()
        owner = self.winfo_id()
        popup = getattr(self, "_heartbeat_window", None)
        if popup is not None and popup.winfo_exists():
            owner = popup.winfo_id()
        try:
            selected = ask_upload_folder(owner, current)
        except OSError:
            selected = filedialog.askdirectory(title="생존 보고 폴더 선택", initialdir=current or None)
        if not selected:
            return
        self.heartbeat_dir_var.set(normalize_dir(selected))
        self._on_heartbeat_changed()

    def _fill_heartbeat_list(self, rows: list | None = None) -> None:
        tree = getattr(self, "_heartbeat_tree", None)
        if tree is None or not tree.winfo_exists():
            return
        tree.delete(*tree.get_children())
        items = rows
        if items is None:
            alive_dir = normalize_dir(self.heartbeat_dir_var.get())
            if not alive_dir:
                return
            try:
                items = list_alive(alive_dir, exclude=computer_name())
            except OSError:
                return
        for host, status, stamp, note in items:
            when = f"{stamp:%Y-%m-%d %H:%M:%S}" if stamp else ""
            tree.insert(
                "",
                "end",
                values=(status, host, when, note),
                tags=("MISS" if status == "무응답" else "PASS",),
            )

    def _delete_selected_member(self) -> None:
        tree = getattr(self, "_heartbeat_tree", None)
        if tree is None or not tree.winfo_exists():
            return
        selected = tree.selection()
        if not selected:
            messagebox.showinfo(APP_TITLE, "삭제할 구성원을 선택하세요.", parent=self._heartbeat_window)
            return
        values = tree.item(selected[0], "values")
        if not values or len(values) < 2:
            return
        host = str(values[1])
        alive_dir = normalize_dir(self.heartbeat_dir_var.get())
        if not alive_dir:
            messagebox.showerror(APP_TITLE, "생존 보고 폴더를 지정하세요.", parent=self._heartbeat_window)
            return
        upload_dir = normalize_dir(self.upload_dir_var.get())
        agreed = messagebox.askyesno(
            APP_TITLE,
            f"구성원 {host} 신고를 삭제할까요?\n생존 파일과 무응답 FAIL_LOG도 함께 삭제합니다.",
            parent=self._heartbeat_window,
        )
        if not agreed:
            return
        try:
            delete_member_report(host, alive_dir=alive_dir, upload_dir=upload_dir or None)
        except OSError as exc:
            messagebox.showerror(APP_TITLE, str(exc), parent=self._heartbeat_window)
            return
        self._fill_heartbeat_list()
        self._show_message(f"구성원 신고 삭제 · {host}")

    def _sync_heartbeat_popup(self) -> None:
        popup = getattr(self, "_heartbeat_window", None)
        if popup is None or not popup.winfo_exists():
            return
        member = self.heartbeat_role.get() == "구성원"
        note_box = getattr(self, "_heartbeat_note_box", None)
        list_box = getattr(self, "_heartbeat_list_box", None)
        if note_box is not None and note_box.winfo_exists():
            if member:
                note_box.pack(fill="x", pady=(12, 0))
            else:
                note_box.pack_forget()
        if list_box is not None and list_box.winfo_exists():
            if member:
                list_box.pack_forget()
            else:
                list_box.pack(fill="both", expand=True, pady=(12, 0))
                self._fill_heartbeat_list()

    def _lift_popup(self, attr: str) -> tk.Toplevel | None:
        current = getattr(self, attr, None)
        if current is not None and current.winfo_exists():
            current.lift()
            current.focus_set()
            return current
        return None

    def show_upload_settings(self) -> None:
        if self._lift_popup("_upload_window") is not None:
            return
        popup = tk.Toplevel(self)
        self._upload_window = popup
        popup.title("FAIL LOG결과 자동 업로드")
        popup.transient(self)
        popup.geometry("720x160")
        popup.minsize(520, 140)
        ttk.Button(popup, text="닫기", command=popup.destroy).pack(side="bottom", pady=(0, 12))
        frame = ttk.Frame(popup, padding=12)
        frame.pack(fill="both", expand=True)
        ttk.Checkbutton(
            frame,
            text="FAIL LOG결과 자동 업로드",
            variable=self.upload_enabled,
            command=self._on_upload_toggled,
        ).pack(anchor="w")
        row = ttk.Frame(frame)
        row.pack(fill="x", pady=(12, 0))
        self.upload_dir_entry = ttk.Entry(row, textvariable=self.upload_dir_var)
        self.upload_dir_entry.pack(side="left", fill="x", expand=True)
        self.upload_dir_entry.bind("<FocusOut>", self._store_upload_dir)
        self.upload_dir_entry.bind("<Return>", self._store_upload_dir)
        self.upload_dir_button = ttk.Button(row, text="폴더 선택", command=self._choose_upload_dir)
        self.upload_dir_button.pack(side="left", padx=(8, 0))
        popup.bind("<Escape>", lambda _event: popup.destroy())
        popup.focus_set()

    def show_rule_settings(self) -> None:
        if self._lift_popup("_rule_window") is not None:
            return
        popup = tk.Toplevel(self)
        self._rule_window = popup
        popup.title("이벤트 항목")
        popup.transient(self)
        popup.geometry("420x480")
        popup.minsize(320, 280)
        ttk.Button(popup, text="닫기", command=popup.destroy).pack(side="bottom", pady=(0, 12))
        box = ttk.Frame(popup)
        box.pack(fill="both", expand=True)
        surface = ttk.Style(popup).lookup("TFrame", "background") or popup.cget("bg")
        canvas = tk.Canvas(box, height=280, highlightthickness=0, bg=surface)
        scroll = ttk.Scrollbar(box, orient="vertical", command=canvas.yview)
        frame = ttk.Frame(canvas, padding=12)
        frame_id = canvas.create_window((0, 0), window=frame, anchor="nw")
        canvas.configure(yscrollcommand=scroll.set)
        canvas.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")

        def fit_frame(event: tk.Event) -> None:
            canvas.itemconfigure(frame_id, width=event.width)

        def fit_scroll(_event: tk.Event) -> None:
            canvas.configure(scrollregion=canvas.bbox("all"))

        def on_wheel(event: tk.Event) -> str:
            canvas.yview_scroll(int(-event.delta / 120), "units")
            return "break"

        canvas.bind("<Configure>", fit_frame)
        frame.bind("<Configure>", fit_scroll)

        def add_rule(rule: object) -> None:
            ttk.Checkbutton(
                frame,
                text=rule.name,
                variable=self.rule_vars[rule.name],
                command=self._on_rule_toggled,
            ).pack(anchor="w", pady=2)

        resets = [rule for rule in FAIL_RULES if "reset" in rule.name.lower()]
        acks = [rule for rule in FAIL_RULES if "ack" in rule.name.lower()]
        others = [rule for rule in FAIL_RULES if rule not in resets and rule not in acks]
        for rule in others:
            add_rule(rule)
        if resets:
            ttk.Label(frame, text="RESET", font=(FONT[0], FONT[1], "bold")).pack(
                anchor="w", pady=(10, 2)
            )
            for rule in resets:
                add_rule(rule)
        if acks or SERVER_ACKS:
            ttk.Label(frame, text="ACK", font=(FONT[0], FONT[1], "bold")).pack(
                anchor="w", pady=(10, 2)
            )
            for rule in acks:
                add_rule(rule)
        ttk.Checkbutton(
            frame,
            text="Server Ack",
            variable=self.server_ack_enabled,
            command=self._on_server_ack_toggled,
        ).pack(anchor="w", pady=(6, 2))
        self._ack_checks = []
        for token in SERVER_ACKS:
            check = ttk.Checkbutton(
                frame,
                text=SERVER_ACK_LABELS[token],
                variable=self.ack_vars[token],
                command=self._on_ack_toggled,
            )
            check.pack(anchor="w", padx=(18, 0), pady=2)
            self._ack_checks.append(check)
        self._sync_ack_checks()

        def bind_wheel(widget: tk.Misc) -> None:
            widget.bind("<MouseWheel>", on_wheel)
            for child in widget.winfo_children():
                bind_wheel(child)

        bind_wheel(frame)
        canvas.bind("<MouseWheel>", on_wheel)
        popup.bind("<Escape>", lambda _event: popup.destroy())
        popup.focus_set()

    def show_heartbeat_settings(self) -> None:
        current = getattr(self, "_heartbeat_window", None)
        if current is not None and current.winfo_exists():
            current.lift()
            current.focus_set()
            self._sync_heartbeat_popup()
            return
        popup = tk.Toplevel(self)
        self._heartbeat_window = popup
        popup.title("생존 신고 설정")
        popup.transient(self)
        popup.geometry("640x420")
        popup.minsize(480, 280)
        ttk.Button(popup, text="닫기", command=popup.destroy).pack(side="bottom", pady=(0, 12))
        frame = ttk.Frame(popup, padding=12)
        frame.pack(fill="both", expand=True)

        row1 = ttk.Frame(frame)
        row1.pack(fill="x")
        ttk.Checkbutton(
            row1,
            text="생존 신고 사용",
            variable=self.heartbeat_enabled,
            command=self._on_heartbeat_changed,
        ).pack(side="left")
        ttk.Label(row1, text="역할").pack(side="left", padx=(16, 4))
        role_box = ttk.Combobox(
            row1,
            textvariable=self.heartbeat_role,
            values=("구성원", "관리자"),
            state="readonly",
            width=8,
        )
        role_box.pack(side="left")
        role_box.bind("<<ComboboxSelected>>", self._on_heartbeat_changed)

        row2 = ttk.Frame(frame)
        row2.pack(fill="x", pady=(12, 0))
        ttk.Label(row2, text="생존 보고 폴더").pack(side="left")
        dir_entry = ttk.Entry(row2, textvariable=self.heartbeat_dir_var)
        dir_entry.pack(side="left", fill="x", expand=True, padx=(12, 0))
        dir_entry.bind("<FocusOut>", self._on_heartbeat_changed)
        dir_entry.bind("<Return>", self._on_heartbeat_changed)
        ttk.Button(row2, text="폴더 선택", command=self._choose_heartbeat_dir).pack(
            side="left", padx=(8, 0)
        )

        note_box = ttk.Frame(frame)
        self._heartbeat_note_box = note_box
        ttk.Label(note_box, text="신고 내용").pack(anchor="w")
        note_entry = ttk.Entry(note_box, textvariable=self.heartbeat_note_var)
        note_entry.pack(fill="x", pady=(4, 0))
        note_entry.bind("<FocusOut>", self._on_heartbeat_changed)
        note_entry.bind("<Return>", self._on_heartbeat_changed)

        list_box = ttk.Frame(frame)
        self._heartbeat_list_box = list_box
        header = ttk.Frame(list_box)
        header.pack(fill="x")
        ttk.Label(header, text="구성원 신고").pack(side="left")
        ttk.Button(
            header, text="선택 삭제", style="Small.TButton", command=self._delete_selected_member
        ).pack(side="right")
        ttk.Button(header, text="새로고침", command=self._fill_heartbeat_list).pack(
            side="right", padx=(0, 8)
        )
        tree_box = ttk.Frame(list_box)
        tree_box.pack(fill="both", expand=True, pady=(4, 0))
        tree = ttk.Treeview(
            tree_box,
            columns=("status", "host", "time", "note"),
            show="headings",
            height=8,
            selectmode="browse",
        )
        tree.heading("status", text="상태")
        tree.heading("host", text="디바이스")
        tree.heading("time", text="마지막 신고 시간")
        tree.heading("note", text="신고 내용")
        tree.column("status", width=70, minwidth=60, anchor="center", stretch=False)
        tree.column("host", width=140, minwidth=80, anchor="w", stretch=False)
        tree.column("time", width=150, minwidth=120, anchor="w", stretch=False)
        tree.column("note", width=240, minwidth=120, anchor="w", stretch=True)
        tree.tag_configure("PASS", foreground=PASS_COLOR)
        tree.tag_configure("MISS", foreground=FAIL_COLOR)
        ysb = ttk.Scrollbar(tree_box, orient="vertical", command=tree.yview)
        xsb = ttk.Scrollbar(tree_box, orient="horizontal", command=tree.xview)
        tree.configure(yscrollcommand=ysb.set, xscrollcommand=xsb.set)
        tree.grid(row=0, column=0, sticky="nsew")
        ysb.grid(row=0, column=1, sticky="ns")
        xsb.grid(row=1, column=0, sticky="ew")
        tree_box.rowconfigure(0, weight=1)
        tree_box.columnconfigure(0, weight=1)
        self._heartbeat_tree = tree

        popup.bind("<Escape>", lambda _event: popup.destroy())
        self._sync_heartbeat_popup()
        if self.heartbeat_enabled.get() and self.heartbeat_role.get() == "관리자":
            self._run_heartbeat()
        popup.focus_set()

    def _delete_selected_file(self, _event: object = None) -> str:
        if self._load_active:
            return "break"
        selected = self.file_list.selection()
        if selected:
            self._remove_opened(int(selected[0]))
        return "break"

    def _remove_opened(self, index: int) -> None:
        if not 0 <= index < len(self.files):
            return
        self.files.pop(index)
        self._syncing_files = True
        self._fill_file_list()
        self._fill_file_tree()
        self._syncing_files = False
        if not self.files:
            self._show_message("준비")
            return
        self._set_status()
        self._select_opened(min(index, len(self.files) - 1))

    def clean_files(self) -> None:
        if not self.files or self._load_active:
            return
        agreed = messagebox.askyesno(
            APP_TITLE,
            "열린 파일과 FAIL LOG를 모두 비울까요?\n디스크의 로그 파일은 삭제되지 않습니다.",
        )
        if not agreed:
            return
        self._load_generation += 1
        self._load_active = False
        self.files.clear()
        self._syncing_files = True
        self.file_list.delete(*self.file_list.get_children())
        self.file_tree.delete(*self.file_tree.get_children())
        self.file_list.column("path", width=760, stretch=False)
        self.file_tree.column("item", width=180, stretch=False)
        self.file_tree.column("content", width=520, stretch=False)
        self._syncing_files = False
        self._show_message("준비")

    def _scroll_x(self, event: tk.Event) -> str:
        event.widget.xview_scroll(-1 if event.delta > 0 else 1, "units")
        return "break"

    def _text_width(self, text: str, minimum: int) -> int:
        return max(minimum, min(len(text) * 13 + 24, 16000))

    def _fill_file_list(self) -> None:
        self.file_list.delete(*self.file_list.get_children())
        path_width = 760
        for index, item in enumerate(self.files):
            result = self._file_result(item)
            label = self._file_label(item)
            path_width = max(path_width, self._text_width(label, 760))
            self.file_list.insert(
                "",
                "end",
                iid=str(index),
                values=(result, label),
                tags=("NA" if result == "N/A" else result,),
            )
        self.file_list.column("path", width=path_width, stretch=False)

    def _fill_file_tree(self) -> None:
        self.file_tree.delete(*self.file_tree.get_children())
        item_width = 180
        content_width = 520
        for file_index, item in enumerate(self.files):
            fails = self._period_fails(item)
            if not fails:
                continue
            label = self._file_label(item)
            item_width = max(item_width, self._text_width(label, 180))
            parent = self.file_tree.insert(
                "",
                "end",
                iid=f"file:{file_index}",
                text=label,
                values=(label, "", ""),
                open=True,
                tags=("GROUP",),
            )
            for finding_index, finding in enumerate(fails):
                line = "" if finding.line_no is None else str(finding.line_no)
                item_width = max(item_width, self._text_width(finding.name, 180))
                content_width = max(content_width, self._text_width(finding.content, 520))
                self.file_tree.insert(
                    parent,
                    "end",
                    iid=f"{file_index}:{finding_index}",
                    values=(finding.name, line, finding.content),
                    tags=("FAIL",),
                )
        self.file_tree.column("item", width=item_width, stretch=False)
        self.file_tree.column("content", width=content_width, stretch=False)

    def _first_result_iid(self) -> str:
        for file_index, item in enumerate(self.files):
            if self._period_fails(item):
                return f"{file_index}:0"
        return ""

    def _show_first_result(self) -> None:
        first = self._first_result_iid()
        if first:
            self._select_result(first)
            return
        if self.files:
            self._select_opened(0)

    def _select_result(self, iid: str) -> None:
        if not iid or not self.file_tree.exists(iid):
            self._show_first_result()
            return
        if self.file_tree.selection() != (iid,):
            self.file_tree.selection_set(iid)
            self.file_tree.focus(iid)
            self.file_tree.see(iid)
        self._on_file_selected()

    def _copy_fail_log(self, _event: object = None) -> str:
        selected = self.file_tree.selection()
        rows: list[str] = []
        for iid in selected:
            if iid.startswith("file:"):
                name = self.file_tree.item(iid, "text")
                for child in self.file_tree.get_children(iid):
                    rows.append("\t".join((name, *self.file_tree.item(child, "values"))))
                continue
            parent = self.file_tree.parent(iid)
            name = self.file_tree.item(parent, "text") if parent else ""
            rows.append("\t".join((name, *self.file_tree.item(iid, "values"))))
        if rows:
            self.clipboard_clear()
            self.clipboard_append("\n".join(rows))
        return "break"

    def _fail_file_index(self, iid: str) -> int | None:
        head, sep, tail = iid.partition(":")
        if not sep:
            return None
        if head == "file" and tail.isdigit():
            return int(tail)
        if head.isdigit():
            return int(head)
        return None

    def _on_file_selected(self, _event: object = None) -> None:
        if self._syncing_files:
            return
        selected = self.file_tree.selection()
        if not selected:
            return
        file_index = self._fail_file_index(selected[0])
        if file_index is None:
            return
        self._highlight_loaded(file_index)
        self._set_status()

    def _on_loaded_file(self, _event: object = None) -> None:
        if self._syncing_files:
            return
        selected = self.file_list.selection()
        if not selected:
            return
        self._select_opened(int(selected[0]))

    def _on_file_double_click(self, event: tk.Event) -> None:
        if self.file_list.identify_region(event.x, event.y) != "cell":
            return
        self._open_selected_file(choose_program=False)

    def _on_file_right_click(self, event: tk.Event) -> None:
        row = self.file_list.identify_row(event.y)
        if not row:
            return
        self.file_list.selection_set(row)
        self.file_list.focus(row)
        menu = tk.Menu(self, tearoff=0)
        menu.add_command(label="열기", command=lambda: self._open_selected_file(False))
        menu.add_command(label="연결 프로그램...", command=lambda: self._open_selected_file(True))
        menu.add_separator()
        menu.add_command(label="목록에서 삭제", command=self._delete_selected_file)
        menu.tk_popup(event.x_root, event.y_root)

    def _open_selected_file(self, choose_program: bool) -> None:
        selected = self.file_list.selection()
        if not selected:
            return
        path = self.files[int(selected[0])].path
        if not path.is_file():
            messagebox.showerror("파일을 열 수 없습니다", f"파일이 없습니다.\n{path}")
            return
        try:
            if choose_program:
                subprocess.Popen(["rundll32.exe", "shell32.dll,OpenAs_RunDLL", str(path)])
                return
            os.startfile(path)
        except OSError as exc:
            messagebox.showerror("파일을 열 수 없습니다", str(exc))

    def _select_opened(self, index: int) -> None:
        self._highlight_loaded(index)
        loaded = self.files[index]
        fails = self._period_fails(loaded)
        if not fails:
            self.file_tree.selection_remove(*self.file_tree.selection())
            self._set_status()
            return
        self._select_result(f"{index}:0")

    def _highlight_loaded(self, index: int) -> None:
        if self._syncing_files:
            return
        iid = str(index)
        if not self.file_list.exists(iid) or self.file_list.selection() == (iid,):
            return
        self._syncing_files = True
        self.file_list.selection_set(iid)
        self.file_list.focus(iid)
        self.file_list.see(iid)
        self._syncing_files = False

    def _show_message(self, text: str) -> None:
        self.pass_status.pack_forget()
        self.fail_status.pack_forget()
        self.na_status.pack_forget()
        self.status_var.set(text)

    def _set_status(self) -> None:
        if not self.files:
            self._show_message("준비")
            return
        results = [self._file_result(item) for item in self.files]
        if self.ignore_dates.get():
            prefix = "기간 무시 · "
        elif self.last_24h.get():
            prefix = f"최근 24시간 · {self._range_text()} · "
        else:
            prefix = f"{self._range_text()} · "
        self.status_var.set(prefix)
        self.pass_status.configure(text=f"PASS {results.count('PASS')}")
        self.fail_status.configure(text=f"  FAIL {results.count('FAIL')}")
        self.na_status.configure(text=f"  N/A {results.count('N/A')}")
        self.pass_status.pack(side="left")
        self.fail_status.pack(side="left")
        self.na_status.pack(side="left")

    def _store_upload_dir(self, _event: object = None) -> None:
        normalized = normalize_dir(self.upload_dir_var.get())
        if normalized != self.upload_dir_var.get():
            self.upload_dir_var.set(normalized)
        changed = normalized != self._upload_dir_seen
        save_event_dir(normalized)
        if not changed:
            return
        self._upload_dir_seen = normalized
        if not normalized:
            self._upload_dir_confirmed = False
            self._refresh_feature_states()
            if self.upload_enabled.get():
                self._note_upload_path()
            return
        self._accept_upload_dir()

    def _choose_upload_dir(self) -> None:
        current = self.upload_dir_var.get().strip()
        try:
            selected = ask_upload_folder(self.winfo_id(), current)
        except OSError:
            selected = filedialog.askdirectory(title="업로드 폴더 선택", initialdir=current or None)
        if not selected:
            return
        normalized = normalize_dir(selected)
        self.upload_dir_var.set(normalized)
        save_event_dir(normalized)
        self._upload_dir_seen = normalized
        self._accept_upload_dir()

    def _accept_upload_dir(self) -> None:
        self._upload_dir_confirmed = True
        self._clear_upload_path_note()
        self._refresh_feature_states()
        if self.upload_enabled.get():
            self._queue_fail_upload()

    def _on_upload_toggled(self) -> None:
        self._refresh_feature_states()
        if self.upload_enabled.get():
            self._queue_fail_upload()
        else:
            self._clear_upload_path_note()

    def _queue_fail_upload(self) -> None:
        if not self.upload_enabled.get():
            return
        if not self._upload_dir_confirmed:
            self._note_upload_path()
            return
        directory = self.upload_dir_var.get().strip()
        if not directory:
            self.after(0, lambda: self._note_upload_error("업로드 경로를 입력하세요."))
            return
        self._store_upload_dir()
        ignore = self.ignore_dates.get()
        start = self.range_start
        end_limit = self.range_end
        now = datetime.now()
        enabled = self._enabled_rule_names()
        condition = self._condition_text()
        payloads = []
        for item in self.files:
            if item.path.name.startswith("FAIL_") and item.text.lstrip("\ufeff").startswith("확인:"):
                continue
            payloads.append(
                (self._file_label(item), str(item.path), item.text, item.findings, item.stamps)
            )
        if not payloads:
            return

        def work(
            pending=payloads,
            current=condition,
            folder=directory,
            use_ignore=ignore,
            range_start=start,
            range_end=end_limit,
            moment=now,
            names=enabled,
            acks=self._enabled_ack_tokens(),
        ) -> None:
            groups = []
            for label, source, text, findings, stamps in pending:
                rows = collect_upload_rows(
                    text,
                    findings,
                    stamps,
                    ignore=use_ignore,
                    start=range_start,
                    end_limit=range_end,
                    now=moment,
                    enabled=names,
                    server_acks=acks,
                )
                if rows:
                    groups.append((label, source, rows))
            if not groups:
                return
            try:
                written = upload_new_fail_logs(groups, condition=current, directory=Path(folder))
            except OSError as exc:
                self.after(0, lambda message=str(exc): self._note_upload_error(message))
                return
            if written:
                self.after(0, lambda count=len(written): self._note_upload(count))

        threading.Thread(target=work, daemon=True).start()

    def _note_upload_path(self) -> None:
        note = "자동업로드 경로를 지정하세요."
        current = self.status_var.get()
        if note in current:
            return
        if current in ("", "준비"):
            self.status_var.set(note)
            return
        joiner = "" if current.endswith(" ") else " · "
        self.status_var.set(f"{current}{joiner}{note}")

    def _clear_upload_path_note(self) -> None:
        note = "자동업로드 경로를 지정하세요."
        current = self.status_var.get()
        if note not in current:
            return
        cleaned = current.replace(f" · {note}", "").replace(note, "").strip()
        self.status_var.set(cleaned or "준비")

    def _note_upload(self, count: int) -> None:
        self._last_upload_at = datetime.now()
        self._refresh_feature_states()
        current = self.status_var.get()
        if "이벤트 업로드" in current:
            return
        self.status_var.set(f"{current}이벤트 업로드 {count} · ")

    def _refresh_feature_states(self) -> None:
        if not hasattr(self, "upload_state"):
            return
        if self.upload_enabled.get() and self._upload_dir_confirmed:
            state = "켜짐"
            if self._last_upload_at is not None:
                state = f"켜짐 · {self._last_upload_at:%H:%M}"
        elif self.upload_enabled.get():
            state = "경로 필요"
        else:
            state = "꺼짐"
        self.upload_state.set(state)
        self.heartbeat_state.set("켜짐" if self.heartbeat_enabled.get() else "꺼짐")

    def _on_period_mode(self) -> None:
        mode = self.period_mode.get()
        if mode == "last_24h":
            if not self.last_24h.get():
                self.last_24h.set(True)
                self._on_last_24h_toggled()
            return
        if mode == "ignore":
            if self.last_24h.get():
                self.last_24h.set(False)
                self._on_last_24h_toggled()
            if self.end_is_today.get():
                self.end_is_today.set(False)
                self._on_end_today_toggled()
            if not self.ignore_dates.get():
                self.ignore_dates.set(True)
                self._on_ignore_dates_toggled()
            return
        if self.last_24h.get():
            self.last_24h.set(False)
            self._on_last_24h_toggled()
        if self.ignore_dates.get():
            self.ignore_dates.set(False)
            self._on_ignore_dates_toggled()
        want_today = mode == "until_now"
        if self.end_is_today.get() != want_today:
            self.end_is_today.set(want_today)
            self._on_end_today_toggled()
        else:
            self._sync_date_inputs()

    def _note_upload_error(self, message: str) -> None:
        if message == self._upload_error:
            return
        self._upload_error = message
        messagebox.showerror(APP_TITLE, f"FAIL 이벤트를 공유 폴더에 업로드하지 못했습니다.\n{message}")

    def _condition_text(self) -> str:
        if self.ignore_dates.get():
            return "기간 무시"
        if self.last_24h.get():
            return f"최근 24시간 · {self._range_text()}"
        return self._range_text()

    def _range_text(self) -> str:
        return f"{self.range_start:%Y-%m-%d %H:%M} ~ {self.range_end:%Y-%m-%d %H:%M}"

    def _parse_bound(self, text: str, is_end: bool) -> datetime:
        cleaned = text.strip()
        for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%d"):
            try:
                value = datetime.strptime(cleaned, fmt)
            except ValueError:
                continue
            if fmt == "%Y-%m-%d" and is_end:
                return value.replace(hour=23, minute=59, second=59)
            return value
        raise ValueError

    def _read_range(self) -> tuple[datetime, datetime] | None:
        if self.last_24h.get():
            end = datetime.now().replace(second=0, microsecond=0)
            start = end - timedelta(hours=24)
            self.start_var.set(f"{start:%Y-%m-%d %H:%M}")
            self.end_var.set(f"{end:%Y-%m-%d %H:%M}")
            return start, end
        if self.end_is_today.get():
            self.end_var.set(f"{datetime.now():%Y-%m-%d %H:%M}")
        try:
            start = self._parse_bound(self.start_var.get(), False)
            end = self._parse_bound(self.end_var.get(), True)
        except ValueError:
            messagebox.showerror("날짜", "날짜는 YYYY-MM-DD 또는 YYYY-MM-DD HH:MM 형식으로 입력하세요.")
            return None
        if start > end:
            messagebox.showerror("날짜", "시작 시각이 종료 시각보다 늦습니다.")
            return None
        return start, end

    def _on_rule_toggled(self) -> None:
        self._schedule_redraw()

    def _on_server_ack_toggled(self) -> None:
        self._sync_ack_checks()
        self._on_ack_toggled()

    def _sync_ack_checks(self) -> None:
        state = "normal" if self.server_ack_enabled.get() else "disabled"
        for check in getattr(self, "_ack_checks", ()):
            if check.winfo_exists():
                check.configure(state=state)

    def _on_ack_toggled(self) -> None:
        self._queue_fail_upload()

    def _enabled_ack_tokens(self) -> set[str]:
        if not self.server_ack_enabled.get():
            return set()
        return {token for token, var in self.ack_vars.items() if var.get()}

    def _on_ignore_dates_toggled(self) -> None:
        if self.ignore_dates.get() and self.last_24h.get():
            self.last_24h.set(False)
            self.start_var.set(self._saved_start)
            self.end_var.set(self._saved_end)
            self._manual_end = self._saved_end
        self._sync_date_inputs()
        if not self.ignore_dates.get():
            period = self._read_range()
            if period is None:
                self.ignore_dates.set(True)
                self.period_mode.set("ignore")
                self._sync_date_inputs()
                return
            self.range_start, self.range_end = period
        self._schedule_redraw()

    def _on_end_today_toggled(self) -> None:
        if self.end_is_today.get():
            self._manual_end = self.end_var.get()
            self.end_var.set(f"{datetime.now():%Y-%m-%d %H:%M}")
        else:
            self.end_var.set(self._manual_end)
        self._sync_date_inputs()
        if self.ignore_dates.get():
            return
        period = self._read_range()
        if period is None:
            self.end_is_today.set(False)
            self.end_var.set(self._manual_end)
            self._sync_date_inputs()
            return
        self.range_start, self.range_end = period
        self._schedule_redraw()

    def _on_last_24h_toggled(self) -> None:
        if self.last_24h.get():
            self._saved_start = self.start_var.get()
            self._saved_end = self._manual_end if self.end_is_today.get() else self.end_var.get()
            self.ignore_dates.set(False)
            self.end_is_today.set(False)
        else:
            self.start_var.set(self._saved_start)
            self.end_var.set(self._saved_end)
            self._manual_end = self._saved_end
        self._sync_date_inputs()
        period = self._read_range()
        if period is None:
            self.last_24h.set(False)
            self.period_mode.set("range")
            self.start_var.set(self._saved_start)
            self.end_var.set(self._saved_end)
            self._manual_end = self._saved_end
            self._sync_date_inputs()
            return
        self.range_start, self.range_end = period
        self._schedule_redraw()

    def _sync_date_inputs(self) -> None:
        use_period = not self.ignore_dates.get() and not self.last_24h.get()
        lock_end = self.end_is_today.get()
        self.start_entry.configure(state="normal" if use_period else "disabled")
        self.end_entry.configure(state="normal" if use_period and not lock_end else "disabled")

    def _schedule_redraw(self) -> None:
        if self._redraw_job is not None:
            self.after_cancel(self._redraw_job)
        self._redraw_job = self.after(50, self._redraw_results)

    def _redraw_results(self) -> None:
        self._redraw_job = None
        if not self.files or self._load_active:
            return
        selected = self.file_list.selection()
        index = int(selected[0]) if selected else 0
        self._syncing_files = True
        self._fill_file_list()
        self._fill_file_tree()
        self._set_status()
        self._syncing_files = False
        if self.files:
            self._select_opened(min(index, len(self.files) - 1))
        self._queue_fail_upload()

    def _enabled_rule_names(self) -> set[str]:
        return {name for name, var in self.rule_vars.items() if var.get()}

    def _quiet_close(self, item: LoadedLog) -> datetime | None:
        if self.ignore_dates.get() or not quiet_ended(
            item.stamps, self.range_start, self.range_end, datetime.now()
        ):
            return None
        return self._active_end(item)

    def _period_fails(self, item: LoadedLog) -> list[Finding]:
        enabled = self._enabled_rule_names()
        if self.ignore_dates.get():
            findings = list(item.findings)
        else:
            end = self._active_end(item)
            findings = [] if end is None else fails_in_range(item.findings, self.range_start, end)
        return [finding for finding in findings if finding.name in enabled]

    def _active_end(self, item: LoadedLog) -> datetime | None:
        return active_end(item.stamps, self.range_start, self.range_end, datetime.now())

    def _file_result(self, item: LoadedLog) -> str:
        if not self.ignore_dates.get() and self._active_end(item) is None:
            return "N/A"
        if self._quiet_close(item) is not None:
            return "N/A"
        if self._period_fails(item):
            return "FAIL"
        return "PASS"


def run() -> None:
    enable_windows_dpi()
    app = LogAnalyzerApp()
    app.mainloop()
