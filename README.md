### 2026-10-26 GitHub Commit
#### 본 툴을 개발하기 위한 기본 작업 환경과 코드 프레임
## 작업 환경 설정
- 개발 환경(Code Editer) Visual Studio Code 또는 Cursor 사용 <br>
- Python 표준 라이브러리와 tkinter만 사용. 별도 requirements 없음
- 실행 위치는 `log-analyzer` 폴더. `python main.py`
- 코드 결과물 확인은 위 명령으로 창을 열어 확인
- 배포는 PyInstaller로 Windows exe를 만든 뒤 `dist\AutoAgingAnalyzer` 폴더 전체를 전달
- exe 경로: 사용자디렉토리\AutoAgingAnalyzer\log-analyzer\dist\AutoAgingAnalyzer\AutoAgingAnalyzer.exe
- 아이콘 파일: `log-analyzer\ntmore.ico`, `log-analyzer\ntmore.png`


## Ver 1.0 / NTMORE 툴 아이콘
<br>
창 제목 표시줄과 작업 표시줄에 NTMORE 아이콘을 표시한다. 창 제목 버전은 1.0

### ui/app.py
```python
def enable_windows_dpi() -> None:
    if sys.platform != "win32":
        return
    try:
        import ctypes

        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("NTMORE.AutoAgingAnalyzer")
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        return
```

```python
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
```

exe로 묶을 때는 아이콘 파일을 같이 넣는다.

```powershell
python -m PyInstaller --noconfirm --windowed --name AutoAgingAnalyzer --icon ntmore.ico --add-data "ntmore.ico;." --add-data "ntmore.png;." main.py
```

<br>

### 진행 내용
**Ver 1.0 / NTMORE 툴 아이콘**
1. NTMORE 둥근 아이콘을 `ntmore.png`, `ntmore.ico`로 둔다
2. `python main.py`로 실행해도 작업 표시줄이 Python 아이콘으로 묶이지 않도록 `NTMORE.AutoAgingAnalyzer` 앱 ID를 창보다 먼저 지정
3. 창에는 png로 아이콘을 올리고, Windows 제목 표시줄에는 ico를 직접 지정
4. exe 배포 시 `--icon ntmore.ico`와 `--add-data`로 두 아이콘 파일을 포함
<br>
---

### 2026-10-26 GitHub Commit
#### 본 툴을 개발하기 위한 기본 작업 환경과 코드 프레임
## 작업 환경 설정
- 개발 환경(Code Editer) Visual Studio Code 또는 Cursor 사용 <br>
- Python 표준 라이브러리와 tkinter만 사용. 별도 requirements 없음
- 실행 위치는 `log-analyzer` 폴더. `python main.py`
- 코드 결과물 확인은 위 명령으로 창을 열어 확인
- 배포는 PyInstaller로 Windows exe를 만든 뒤 `dist\AutoAgingAnalyzer` 폴더 전체를 전달
- exe 경로: 사용자디렉토리\AutoAgingAnalyzer\log-analyzer\dist\AutoAgingAnalyzer\AutoAgingAnalyzer.exe


## Ver 1.0 / FAIL 항목 이름과 결과 저장 파일 구분
<br>
FAIL 항목 표시 이름을 바꾸고, 결과 저장 파일에 어떤 FAIL이 나왔는지 파일별로 나눠 기록한다. 창 제목 버전은 1.0

### core/check.py
```python
# 이 문구가 로그에 있으면 그 줄은 FAIL이다.
FAIL_RULES = (
    FailRule("Attach FAIL", ("Searching time 300 secs",)),
    FailRule("Recevied Ack FAIL", ("[INFO]DELIVERY ACK FAIL",)),
    FailRule("LWM2M Connect FAIL", ("[LWM2M]Device failed to connect oneM2M Server",)),
    FailRule("Metering FAIL", ("Metering fail",)),
    FailRule("NRST Reset", ("[RESET]NRST Reset",)),
)
```

### ui/app.py
```python
writer.writerow(["결과", "파일", "경로", "FAIL 항목"])
writer.writerows(rows)
for name, full, findings in fail_groups:
    writer.writerow([])
    writer.writerow(["파일", name])
    writer.writerow(["경로", full])
    writer.writerow(["항목", "줄", "내용"])
    writer.writerows(findings)
```

<br>

### 진행 내용
**Ver 1.0 / FAIL 항목 이름과 결과 저장 파일 구분**
1. FAIL 항목 표시 이름을 변경. 로그에서 찾는 문구는 그대로
 - `Searching FAIL` → `Attach FAIL` (`Searching time 300 secs`)
 - `Ack FAIL` → `Recevied Ack FAIL` (`[INFO]DELIVERY ACK FAIL`)
2. 체크박스, FAIL LOG, 결과 저장에 바뀐 이름이 같이 쓰임
3. 결과 저장의 파일별 판정 줄에 `FAIL 항목`을 추가
 - 그 파일에서 나온 항목 이름을 콤마로 나열. PASS와 N/A는 빈칸
4. 그 아래 FAIL 줄은 파일마다 끊어서 기록
 - 파일명과 경로를 먼저 쓰고, 그 아래에 항목, 줄, 내용만 붙임
 - 다음 파일 앞에는 빈 줄
5. csv와 txt 모두 같은 구분
<br>
---

### 2026-10-26 GitHub First Commit
#### 본 툴을 개발하기 위한 기본 작업 환경과 코드 프레임
## 작업 환경 설정
- 개발 환경(Code Editer) Visual Studio Code 또는 Cursor 사용 <br>
- Python 표준 라이브러리와 tkinter만 사용. 별도 requirements 없음
- 실행 위치는 `log-analyzer` 폴더. `python main.py`
- 코드 결과물 확인은 위 명령으로 창을 열어 확인
- Github 연동은 아직 하지 않음. 연동 시 추후 기술
- 배포는 PyInstaller로 Windows exe를 만든 뒤 `dist\AutoAgingAnalyzer` 폴더 전체를 전달
- exe 경로: 사용자디렉토리\AutoAgingAnalyzer\log-analyzer\dist\AutoAgingAnalyzer\AutoAgingAnalyzer.exe


## Ver 1.0 / 에이징 로그 PASS·FAIL·N/A 판정
<br>
여러 로그를 한 번에 읽어, 조회 기간과 체크된 FAIL 문구 기준으로 파일마다 PASS, FAIL, N/A를 보여 주는 Windows 툴. 창 제목 버전은 1.0

### ui/app.py
```python
APP_NAME = "AutoAgingAnalyzer"
APP_VERSION = "1.0"
APP_TITLE = f"{APP_NAME} {APP_VERSION}"
```

### core/check.py
```python
# 이 문구가 로그에 있으면 그 줄은 FAIL이다.
FAIL_RULES = (
    FailRule("Searching FAIL", ("Searching time 300 secs",)),
    FailRule("Ack FAIL", ("[INFO]DELIVERY ACK FAIL",)),
    FailRule("LWM2M Connect FAIL", ("[LWM2M]Device failed to connect oneM2M Server",)),
    FailRule("Metering FAIL", ("Metering fail",)),
    FailRule("NRST Reset", ("[RESET]NRST Reset",)),
)

def analyze(text: str) -> Analysis:
    findings: list[Finding] = []
    dates: set[date] = set()
    current: date | None = None
    for line_no, line in enumerate(text.splitlines(), start=1):
        stamp = _STAMP.search(line)
        if stamp:
            current = date(int(stamp["y"]), int(stamp["mo"]), int(stamp["d"]))
            dates.add(current)
        raw = line.rstrip("\r")
        for rule in FAIL_RULES:
            if any(pattern in raw for pattern in rule.patterns) and not any(
                item in raw for item in rule.excludes
            ):
                findings.append(Finding(rule.name, "FAIL", line_no, raw, current))
    return Analysis(findings, frozenset(dates))
```

날짜는 `YYYY-MM-DD HH:MM:SS` 또는 `YYYY-MM-DDTHH:MM:SS`만 인식한다. 시각만 있는 줄은 바로 앞 날짜를 이어받는다.

### ui/app.py
```python
def _file_result(self, item: LoadedLog) -> str:
    if not self.ignore_dates.get() and not any(
        self.range_start <= logged <= self.range_end for logged in item.dates
    ):
        return "N/A"
    if self._period_fails(item):
        return "FAIL"
    return "PASS"
```

<br>

### 진행 내용
**Ver 1.0 / 에이징 로그 PASS·FAIL·N/A 판정**
1. 조회 기간을 먼저 정한 뒤 파일을 연다. 시작일과 종료일은 `YYYY-MM-DD`
 - `종료 오늘`을 켜면 종료일은 오늘로 고정
 - `날짜 무시`를 켜면 기간을 보지 않고 PASS, FAIL만 판정
2. 파일 열기에서 `.log`, `.txt`, `.out`과 확장자가 없는 파일을 여러 개 선택
3. 파일마다 결과를 색으로 표시
 - PASS 녹색 `#1b7f3a`
 - FAIL 붉은색 `#a12626`
 - N/A 회색 `#666666`
4. 기간 안에 로그 날짜가 없으면 N/A. 날짜가 있고 체크된 FAIL 문구가 있으면 FAIL, 없으면 PASS
5. LOG 테스트 사항 체크를 끄면 그 문구는 판정에서 제외
 - Searching FAIL, Ack FAIL, LWM2M Connect FAIL, Metering FAIL, NRST Reset
6. FAIL LOG는 파일명 묶음 아래에 해당 FAIL 줄만 표시. 줄을 선택한 뒤 Ctrl+C로 복사
7. 열린 파일은 파일명만 표시. 더블 클릭으로 열고, 우클릭으로 연결 프로그램 선택
8. 새로고침은 디스크의 로그를 다시 읽고 현재 기간과 체크로 다시 판정
9. 결과 저장은 로그 원문이 아니라 파일별 PASS, FAIL, N/A와 조건, 경로를 csv 또는 txt로 저장
10. 버전은 `ui/app.py`의 `APP_VERSION`이며, 번호를 바꾼 뒤 PyInstaller로 다시 빌드해야 exe에 반영
11. 화면 이미지는 추후 첨부

### 해당 프로젝트 최초 기록이며, 미흡한 사항 변경 및 추가 기술될 예정
<br>

---
