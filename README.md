### 2026-10-29 GitHub Commit
#### 본 툴을 개발하기 위한 기본 작업 환경과 코드 프레임
## 작업 환경 설정
- 개발 환경(Code Editer) Visual Studio Code 또는 Cursor 사용 <br>
- Python 표준 라이브러리와 tkinter만 사용. 별도 requirements 없음
- 실행 위치는 `log-analyzer` 폴더. `python main.py`
- 코드 결과물 확인은 위 명령으로 창을 열어 확인
- 배포는 PyInstaller로 Windows exe를 만든 뒤 `dist\AutoAgingAnalyzer` 폴더 전체를 전달
- exe 경로: 사용자디렉토리\AutoAgingAnalyzer\log-analyzer\dist\AutoAgingAnalyzer\AutoAgingAnalyzer.exe
- 아이콘 파일: `log-analyzer\ntmore.ico`, `log-analyzer\ntmore.png`


## Ver 1.11 / 2시간 공백은 FAIL이 있어도 N/A
<br>
마지막 로그에서 현재 시각까지 2시간이 넘으면, 그 전에 FAIL이 있어도 파일 결과는 N/A다. 창 제목 버전은 1.11

### ui/app.py
```python
APP_VERSION = "1.11"
if self._quiet_close(item) is not None:
    return "N/A"
```

<br>

### 진행 내용
**Ver 1.11 / 2시간 공백은 FAIL이 있어도 N/A**
1. 마지막 로그 시각에서 종료 시각까지 2시간이 넘으면 파일 결과는 N/A다
2. 그 전 Metering FAIL 같은 항목이 있어도 파일 결과는 N/A다. FAIL 줄은 FAIL LOG에 남긴다
3. 결과자료 업데이트가 켜져 있으면 그 FAIL과 N/A 종료를 같은 `FAIL_LOG_(로그파일명).txt`에 남긴다
4. 창 제목 버전을 1.11로 올린다. exe에 반영하려면 다시 빌드한다
<br>
---

## Ver 1.10 / 로그별 FAIL_LOG와 N/A
<br>
로그마다 `FAIL_LOG_(로그파일명).txt`에 새 FAIL을 이어 쓰고, 잘 돌다가 2시간 비어 N/A가 되면 그 파일에 같이 남긴다. 창 제목 버전은 1.10

### core/event_log.py
```python
def _log_name(label: str) -> str:
    cleaned = _INVALID.sub("_", label).strip(" .") or "log"
    return f"FAIL_LOG_({cleaned}).txt"
```

### ui/app.py
```python
APP_VERSION = "1.10"
return [("N/A", "", stamp, f"2시간 이상 로그가 비어 {stamp}에 종료")]
```

<br>

### 진행 내용
**Ver 1.10 / 로그별 FAIL_LOG와 N/A**
1. 업로드 파일 이름은 `FAIL_LOG_(로그파일명).txt`다. 그 로그의 새 항목은 이 파일 끝에 추가한다
2. 기간 안에서 로그가 2시간 이상 비고 그 전까지 FAIL이 없으면 N/A 한 줄을 같은 파일에 남긴다
3. 같은 FAIL, 같은 N/A 종료 시각은 다시 쓰지 않는다
4. 창 제목 버전을 1.10으로 올린다. exe에 반영하려면 다시 빌드한다
<br>
---

## Ver 1.9 / FAIL 기록은 한 파일
<br>
새로 확인된 FAIL은 업로드 폴더의 `FAIL_LOG.txt` 끝에 이어 쓴다. 창 제목 버전은 1.9

### core/event_log.py
```python
_LOG_NAME = "FAIL_LOG.txt"
target = directory / _LOG_NAME
_append_text(target, "\n\n".join(block.strip("\n") for block in blocks) + "\n")
```

### ui/app.py
```python
APP_VERSION = "1.9"
```

<br>

### 진행 내용
**Ver 1.9 / FAIL 기록은 한 파일**
1. 결과자료 업데이트를 켜면 새 FAIL을 `FAIL_LOG.txt` 한 파일에 추가한다
2. 같은 FAIL은 그 파일에 다시 넣지 않는다
3. 이미 만들어 둔 `FAIL_날짜_시간_로그이름.txt`는 그대로 둔다
4. 창 제목 버전을 1.9로 올린다. exe에 반영하려면 다시 빌드한다
<br>
---

### 2026-10-28 GitHub Commit
#### 본 툴을 개발하기 위한 기본 작업 환경과 코드 프레임
## 작업 환경 설정
- 개발 환경(Code Editer) Visual Studio Code 또는 Cursor 사용 <br>
- Python 표준 라이브러리와 tkinter만 사용. 별도 requirements 없음
- 실행 위치는 `log-analyzer` 폴더. `python main.py`
- 코드 결과물 확인은 위 명령으로 창을 열어 확인
- 배포는 PyInstaller로 Windows exe를 만든 뒤 `dist\AutoAgingAnalyzer` 폴더 전체를 전달
- exe 경로: 사용자디렉토리\AutoAgingAnalyzer\log-analyzer\dist\AutoAgingAnalyzer\AutoAgingAnalyzer.exe
- 아이콘 파일: `log-analyzer\ntmore.ico`, `log-analyzer\ntmore.png`


## Ver 1.8 / 하단 결과 표시
<br>
조회 기간과 PASS, FAIL, N/A는 작업 표시줄에 가리지 않게 창 아래에 둔다. 창 제목 버전은 1.8

### ui/app.py
```python
APP_VERSION = "1.8"
status.pack(side="bottom", fill="x")
self._fit_to_work_area()
```

```python
def _fit_to_work_area(self) -> None:
    width = min(client_w, max(self.minsize()[0], work_w - chrome_w))
    height = min(client_h, max(self.minsize()[1], work_h - chrome_h))
    x = area.left + max(0, (work_w - width - chrome_w) // 2)
    y = area.top + max(0, (work_h - height - chrome_h) // 2)
    self.geometry(f"{int(width)}x{int(height)}+{int(x)}+{int(y)}")
```

<br>

### 진행 내용
**Ver 1.8 / 하단 결과 표시**
1. 날짜, PASS, FAIL, N/A 줄은 창 맨 아래에 고정한다
2. 창이 화면 아래로 넘어가면 작업 영역 안으로 옮겨, 그 줄이 작업 표시줄에 가리지 않게 한다
3. 창 제목 버전을 1.8로 올린다. exe에 반영하려면 다시 빌드한다
<br>
---

## Ver 1.7 / 업로드 폴더 선택
<br>
업로드 폴더는 경로 칸에 직접 넣거나, 탐색기 창에서 들어가 고른다. 창 제목 버전은 1.7

### ui/app.py
```python
APP_VERSION = "1.7"
```

### ui/win_open.py
```python
options.value | _FOS_NOCHANGEDIR | _FOS_PICKFOLDERS | _FOS_FORCEFILESYSTEM | _FOS_PATHMUSTEXIST,
_method(dialog, 18, c_long, c_wchar_p)(dialog, "폴더 선택")
```

<br>

### 진행 내용
**Ver 1.7 / 업로드 폴더 선택**
1. 결과자료 업데이트를 켜면 옆 칸에 폴더 경로를 붙여 넣고 Enter로 지정한다
2. 폴더 선택은 탐색기 창이다. 폴더를 들어가 고른 뒤 폴더 선택을 누르면 그 폴더가 업로드 경로가 된다
3. 창 안에 파일도 보인다. 파일을 고르면 그 파일이 있는 폴더를 쓴다
4. 창 제목 버전을 1.7로 올린다. exe에 반영하려면 다시 빌드한다
<br>
---

## Ver 1.6 / 2시간 공백은 N/A
<br>
로그가 2시간 이상 비고 그 전까지 FAIL이 없으면 파일 결과를 N/A로 본다. 창 제목 버전은 1.6

### core/check.py
```python
def quiet_ended(
    stamps: tuple[datetime, ...] | list[datetime],
    start: datetime,
    end_limit: datetime,
    now: datetime,
    quiet: timedelta = QUIET_GAP,
) -> bool:
    if item - closed >= quiet:
        return True
    return min(now, end_limit) - closed >= quiet
```

### ui/app.py
```python
APP_VERSION = "1.6"
if (
    not self.ignore_dates.get()
    and quiet_ended(item.stamps, self.range_start, self.range_end, datetime.now())
    and not self._period_fails(item)
):
    return "N/A"
```

<br>

### 진행 내용
**Ver 1.6 / 2시간 공백은 N/A**
1. 기간 안에서 로그 시각이 2시간 이상 비면 그 시각에서 조회를 끝낸다
2. 그 전까지 FAIL이 없으면 파일 결과는 N/A다
3. 비기 전에 FAIL이 있으면 파일 결과는 FAIL이다
4. 마지막 로그 뒤 2시간이 지나기 전에는 PASS 또는 FAIL로 판정한다
5. 창 제목 버전을 1.6으로 올린다. exe에 반영하려면 다시 빌드한다
<br>
---

## Ver 1.5 / 기본 조회 시각
<br>
시작 시각은 00:00, 종료 시각은 현재 시각을 기본으로 둔다. 창 제목 버전은 1.5

### ui/app.py
```python
APP_VERSION = "1.5"
self.start_var = tk.StringVar(value=f"{now:%Y-%m-%d} 00:00")
self.end_var = tk.StringVar(value=f"{now:%Y-%m-%d %H:%M}")
```

<br>

### 진행 내용
**Ver 1.5 / 기본 조회 시각**
1. 프로그램을 열면 시작은 오늘 00:00, 종료는 현재 시와 분이다
2. 종료 오늘을 켜면 종료 시각을 현재 시각으로 맞춘다. 새로고침할 때도 그 시각을 다시 읽는다
3. 날짜만 직접 적으면 시작은 00:00, 종료는 23:59까지로 본다
4. 창 제목 버전을 1.5로 올린다. exe에 반영하려면 다시 빌드한다
<br>
---

## Ver 1.4 / 시간 단위 종료
<br>
조회 기간을 시각까지 비교하고, 로그 시각이 2시간 동안 이어지지 않으면 그 시각에서 종료한다. 창 제목 버전은 1.4

### core/check.py
```python
QUIET_GAP = timedelta(hours=2)
```

### ui/app.py
```python
APP_VERSION = "1.4"
```

<br>

### 진행 내용
**Ver 1.4 / 시간 단위 종료**
1. 시작과 종료는 `YYYY-MM-DD` 또는 `YYYY-MM-DD HH:MM`으로 입력한다
 - 날짜만 적으면 시작은 00:00, 종료는 23:59까지로 본다
2. 로그의 `YYYY-MM-DD HH:MM:SS` 시각으로 FAIL 여부를 가른다
3. 기간 안에서 다음 로그 시각이 2시간 이상 비면, 비기 직전 시각을 종료로 본다
 - 마지막 로그 뒤 2시간이 지나도 그 시각에서 종료한다
 - 2시간 안에 새 로그가 있으면 그 로그까지 이어서 판정한다
4. 창 제목 버전을 1.4로 올린다. exe에 반영하려면 다시 빌드한다
5. 화면
 --Image 참고-- <br>
<img width="1094" height="778" alt="Image" src="https://github.com/user-attachments/assets/dfbdad80-567a-4290-b05f-62e9cb565150" />
<br>
---

## Ver 1.3 / 결과자료 업데이트
<br>
FAIL 이벤트를 공유 폴더에 남길지는 실행할 때마다 꺼진 상태에서 고른다. 창 제목 버전은 1.3

### ui/app.py
```python
APP_VERSION = "1.3"
self.upload_enabled = tk.BooleanVar(value=False)
```

```python
def _sync_upload_inputs(self) -> None:
    state = "normal" if self.upload_enabled.get() else "disabled"
    self.upload_dir_entry.configure(state=state)
    self.upload_dir_button.configure(state=state)
```

### ui/win_open.py
```python
def ask_upload_folder(owner, current: str = "") -> str:
    """폴더 안의 파일을 보여 주고, 선택한 폴더 경로를 돌려준다."""
```

<br>

### 진행 내용
**Ver 1.3 / 결과자료 업데이트**
1. 결과자료 업데이트는 프로그램을 열 때마다 꺼져 있다. 체크 여부는 다음 실행에 남지 않는다
2. 꺼져 있으면 경로 입력과 폴더 선택이 어두워지고, FAIL을 공유 폴더에 쓰지 않는다
3. 켜면 경로 입력과 폴더 선택을 쓸 수 있고, 지금 열린 FAIL부터 그 폴더에 기록한다
4. 폴더 선택 창은 폴더 안의 파일을 보여 준다. 폴더를 지정하면 그 폴더가 업로드 경로가 된다
5. 처음 경로는 `\\175.125.86.35\NTmoreShare\SW\20_Project\WATERMETER\12_LOG\AutoAgingAnalzer`
 - 바꾼 경로는 다음 실행에도 유지된다
 - 같은 폴더의 같은 FAIL 줄은 다시 올리지 않는다. 폴더를 바꾸면 그 폴더에 한 번 기록한다
 - 파일 이름은 `FAIL_날짜_시간_로그이름.txt`
6. 창 제목 버전은 1.3이다. exe에 반영하려면 다시 빌드한다
<br>
---

### 2026-10-27 GitHub Commit
#### 본 툴을 개발하기 위한 기본 작업 환경과 코드 프레임
## 작업 환경 설정
- 개발 환경(Code Editer) Visual Studio Code 또는 Cursor 사용 <br>
- Python 표준 라이브러리와 tkinter만 사용. 별도 requirements 없음
- 실행 위치는 `log-analyzer` 폴더. `python main.py`
- 코드 결과물 확인은 위 명령으로 창을 열어 확인
- 배포는 PyInstaller로 Windows exe를 만든 뒤 `dist\AutoAgingAnalyzer` 폴더 전체를 전달
- exe 경로: 사용자디렉토리\AutoAgingAnalyzer\log-analyzer\dist\AutoAgingAnalyzer\AutoAgingAnalyzer.exe
- 아이콘 파일: `log-analyzer\ntmore.ico`, `log-analyzer\ntmore.png`


## Ver 1.3 / 업로드 경로 표시
<br>
결과자료 업데이트가 꺼지면 경로 입력과 폴더 선택이 어두워진다. 켜면 경로를 고르고, 폴더 선택 창에서는 그 안의 파일을 본다. 창 제목 버전은 1.3

### ui/app.py
```python
APP_VERSION = "1.3"
```

```python
def _sync_upload_inputs(self) -> None:
    state = "normal" if self.upload_enabled.get() else "disabled"
    self.upload_dir_entry.configure(state=state)
    self.upload_dir_button.configure(state=state)
```

<br>

### 진행 내용
**Ver 1.3 / 업로드 경로 표시**
1. `업로드 경로` 글자를 지운다. 체크박스 옆에 경로 입력과 폴더 선택만 남긴다
2. 결과자료 업데이트는 실행할 때마다 꺼진 상태로 시작한다. 꺼져 있으면 경로 입력과 폴더 선택이 어두워지고, 켜면 경로를 고르고 FAIL을 업로드한다
3. 폴더 선택은 그 폴더 안의 파일을 보여 주고, 고른 폴더 자체가 업로드 경로가 된다
4. 화면이 1.2와 달라져 창 제목 버전을 1.3으로 올린다. exe에 반영하려면 다시 빌드한다
<br>
---

## Ver 1.2 / 결과자료 업데이트 선택
<br>
FAIL 이벤트를 업로드 경로에 남길지 체크박스로 고른다. 기본은 꺼짐. 창 제목 버전은 1.2

### ui/app.py
```python
APP_VERSION = "1.2"
```

```python
ttk.Checkbutton(
    upload,
    text="결과자료 업데이트",
    variable=self.upload_enabled,
    command=self._on_upload_toggled,
).pack(side="left")
```

<br>

### 진행 내용
**Ver 1.2 / 결과자료 업데이트 선택**
1. 업로드 경로 왼쪽에 `결과자료 업데이트` 체크박스를 둔다
2. 기본은 꺼짐. 꺼져 있으면 FAIL이 있어도 공유 폴더에 쓰지 않는다
3. 켜면 지금 열린 FAIL부터 지정한 업로드 경로에 기록한다. 선택은 다음 실행에도 유지된다
4. 화면이 1.1과 달라져 창 제목 버전을 1.2로 올린다. exe에 반영하려면 다시 빌드한다
<br>
---

### 2026-10-27 GitHub Commit
#### 본 툴을 개발하기 위한 기본 작업 환경과 코드 프레임
## 작업 환경 설정
- 개발 환경(Code Editer) Visual Studio Code 또는 Cursor 사용 <br>
- Python 표준 라이브러리와 tkinter만 사용. 별도 requirements 없음
- 실행 위치는 `log-analyzer` 폴더. `python main.py`
- 코드 결과물 확인은 위 명령으로 창을 열어 확인
- 배포는 PyInstaller로 Windows exe를 만든 뒤 `dist\AutoAgingAnalyzer` 폴더 전체를 전달
- exe 경로: 사용자디렉토리\AutoAgingAnalyzer\log-analyzer\dist\AutoAgingAnalyzer\AutoAgingAnalyzer.exe
- 아이콘 파일: `log-analyzer\ntmore.ico`, `log-analyzer\ntmore.png`


## Ver 1.1 / 업로드 경로 지정
<br>
FAIL LOG가 처음 확인되면 화면의 업로드 경로로 이벤트 파일을 올린다. 창 제목 버전은 1.1

### ui/app.py
```python
APP_VERSION = "1.1"
```

```python
ttk.Label(upload, text="업로드 경로").pack(side="left")
self.upload_dir_entry = ttk.Entry(upload, textvariable=self.upload_dir_var)
ttk.Button(upload, text="폴더 선택", command=self._choose_upload_dir).pack(side="left", padx=(8, 0))
```

<br>

### 진행 내용
**Ver 1.1 / 업로드 경로 지정**
1. 조회 기간 아래에 업로드 경로를 둔다. 직접 입력하거나 폴더 선택으로 지정한다
2. 처음 값은 `\\175.125.86.35\NTmoreShare\SW\20_Project\WATERMETER\12_LOG\AutoAgingAnalzer`
3. 지정한 경로는 다음 실행에도 유지된다. 기간마다 폴더를 바꾸면 이벤트 파일이 섞이지 않는다
4. FAIL로 처음 확인된 줄만 그 폴더에 `FAIL_날짜_시간_로그이름.txt`로 기록한다. 같은 줄은 다시 올리지 않는다
5. 화면이 1.0과 달라져 창 제목 버전을 1.1로 올린다. exe에 반영하려면 다시 빌드한다
<br>
---

### 2026-10-27 GitHub Commit
#### 본 툴을 개발하기 위한 기본 작업 환경과 코드 프레임
## 작업 환경 설정
- 개발 환경(Code Editer) Visual Studio Code 또는 Cursor 사용 <br>
- Python 표준 라이브러리와 tkinter만 사용. 별도 requirements 없음
- 실행 위치는 `log-analyzer` 폴더. `python main.py`
- 코드 결과물 확인은 위 명령으로 창을 열어 확인
- 배포는 PyInstaller로 Windows exe를 만든 뒤 `dist\AutoAgingAnalyzer` 폴더 전체를 전달
- exe 경로: 사용자디렉토리\AutoAgingAnalyzer\log-analyzer\dist\AutoAgingAnalyzer\AutoAgingAnalyzer.exe
- 아이콘 파일: `log-analyzer\ntmore.ico`, `log-analyzer\ntmore.png`


## Ver 1.0 / 파일 추가·삭제와 FAIL LOG 정리
<br>
이미 연 파일은 유지한 채 다른 파일을 더하고, 목록에서만 빼며, FAIL LOG는 파일명 바로 아래에 항목을 붙인다. 창 제목 버전은 1.0

### ui/app.py
```python
self._load_paths([Path(item) for item in selected], append=True)
```

```python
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
```

```python
ttk.Button(
    loaded_header, text="Clear", style="Small.TButton", command=self.clean_files
).pack(side="right")
ttk.Button(
    loaded_header, text="선택 삭제", style="Small.TButton", command=self._delete_selected_file
).pack(side="right", padx=(0, 8))
```

```python
parent = self.file_tree.insert(
    "",
    "end",
    iid=f"file:{file_index}",
    text=self._file_label(item),
    values=(self._file_label(item), "", ""),
    open=True,
    tags=("GROUP",),
)
```

<br>

### 진행 내용
**Ver 1.0 / 파일 추가·삭제와 FAIL LOG 정리**
1. 파일 열기는 기존 목록 뒤에 추가한다. 같은 경로는 새로 읽은 내용으로 바꾼다
 - 새로고침은 지금 열린 파일만 디스크에서 다시 읽는다
 - 파일명이 겹치면 `상위폴더\파일명`으로 표시하고, 하나만 있으면 파일명만 표시
2. 열린 파일 제목 오른쪽에 `선택 삭제`, `Clear`를 둔다. 상단 도구 모음은 파일 열기, 새로고침, 결과 저장
 - 선택 삭제는 목록에서 고른 파일만 뺀다. Delete 키, 우클릭, 파일 메뉴도 같다
 - Clear는 확인 창에서 예를 눌러야 열린 파일과 FAIL LOG를 비운다. 디스크의 로그 파일은 그대로 둔다
3. FAIL LOG 열은 항목, 줄, 내용이다. 파일명은 그 파일의 FAIL 줄 바로 위 행 첫 칸에 표시
4. 화면과 판정에 쓰이지 않던 코드를 제거
 - `core/parser.py`의 로그 레벨 분해
 - `core/check.py`의 예전 PASS 목록, RESET, POWER OFF
 - 저장만 하고 읽지 않던 인코딩 항목
5. 화면
 --Image 참고-- <br>
<img width="879" height="625" alt="Image" src="https://github.com/user-attachments/assets/4bf9437f-84df-4a10-b168-4e8ef4fc3fc2" />
6. 이 화면과 판정을 Ver 1.0 기준으로 고정. 창 제목은 `APP_VERSION = "1.0"`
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
