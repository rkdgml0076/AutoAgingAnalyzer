### 2026-12-15 GitHub Commit

## Ver 1.55 / 데이터 송신 후
<br>
자동업로드의 ACK 미수신 내용은 데이터 송신 후 2분 안으로 남긴다. 판정은 1.54와 같다. 창 제목 버전은 1.55

### core/check.py
```python
f"{stamp} 데이터 송신 후 2분 안에 {label} 없음"
```

<br>

### 진행 내용
**Ver 1.55 / 데이터 송신 후**
1. ACK 미수신 내용의 송신 후를 데이터 송신 후로 바꾼다
2. 창 제목 버전을 1.55로 올린다. exe에 반영하려면 다시 빌드한다. 이전 화면은 1.54이다
<br>
---

## Ver 1.54 / 딜리버리 ACK 표시
<br>
자동업로드에서 Delivery Ack 미수신 내용은 송신 후 2분 안에 딜리버리 ACK 없음으로 남긴다. 판정은 1.53과 같다. 창 제목 버전은 1.54

### core/check.py
```python
"+QLWULDATASTATUS:4": "딜리버리 ACK",
```

<br>

### 진행 내용
**Ver 1.54 / 딜리버리 ACK 표시**
1. `+QLWULDATASTATUS:4` 미수신 내용을 딜리버리 ACK 없음으로 바꾼다
2. 창 제목 버전을 1.54로 올린다. exe에 반영하려면 다시 빌드한다. 이전 화면은 1.53이다
<br>
---

## Ver 1.53 / Server Ack 표시
<br>
자동업로드의 Server Ack 미수신은 프로토콜 1.5버전 ACK, 1.7버전 ACK, 2.0버전 ACK로 남긴다. 판정은 1.52와 같다. 창 제목 버전은 1.53

### core/check.py
```python
"+NNMI:4,A3011010": "프로토콜 1.5버전 ACK",
"+NNMI:4,A4011010": "프로토콜 1.7버전 ACK",
"+NNMI:4,B1011010": "프로토콜 2.0버전 ACK",
```

<br>

### 진행 내용
**Ver 1.53 / Server Ack 표시**
1. 업로드 내용의 프로토콜 버전 뒤에 ACK를 붙인다
2. 이벤트 항목 체크와 가이드도 같은 이름으로 맞춘다
3. 창 제목 버전을 1.53으로 올린다. exe에 반영하려면 다시 빌드한다. 이전 화면은 1.52이다
<br>
---

## Ver 1.52 / 자동업로드 이름
<br>
설정 칸 버튼은 자동업로드다. 그 버튼을 누르면 창 제목과 체크는 FAIL LOG결과 자동 업로드다. 판정은 1.51과 같다. 창 제목 버전은 1.52

### ui/app.py
```python
APP_VERSION = "1.52"
ttk.Button(settings, text="자동업로드", command=self.show_upload_settings)
popup.title("FAIL LOG결과 자동 업로드")
```

<br>

### 진행 내용
**Ver 1.52 / 자동업로드 이름**
1. 설정 칸 버튼을 자동업로드로 둔다
2. 설정 창 제목과 체크 문구를 FAIL LOG결과 자동 업로드로 둔다
3. 창 제목 버전을 1.52로 올린다. exe에 반영하려면 다시 빌드한다. 이전 화면은 1.51이다
 --Image 참고 (1.15 기준 Main)-- <br>
<img width="1094" height="778" alt="1 52main" src="https://github.com/user-attachments/assets/c453e942-777b-43b1-b6ef-66af32e2e162" />
<br>
---

## Ver 1.51 / 화면 구분
<br>
조회와 설정을 칸으로 나눈다. 조회 방식은 하나만 고른다. 새로고침은 조회 줄에 둔다. FAIL 자동업로드와 생존 신고 옆에 켜짐 상태를 표시한다. 이벤트 항목에는 스크롤바가 있다. 판정은 1.50과 같다. 창 제목 버전은 1.51

### ui/app.py
```python
APP_VERSION = "1.51"
ttk.LabelFrame(self, text="조회")
ttk.Radiobutton(period_opts, text="기간 지정", value="range", variable=self.period_mode)
```

<br>

### 진행 내용
**Ver 1.51 / 화면 구분**
1. 조회, 설정을 칸으로 나누고 새로고침을 조회 줄로 옮긴다
2. 기간 지정, 현재까지, 최근 24시간, 기간 무시를 한 번에 하나만 고른다
3. FAIL 자동업로드와 생존 신고 옆에 켜짐, 꺼짐, 경로 필요를 표시한다
4. 이벤트 항목 창에 스크롤바를 둔다
5. 창 제목 버전을 1.51로 올린다. exe에 반영하려면 다시 빌드한다. 이전 화면은 1.50이다
<br>
---

## Ver 1.50 / 기본 해제 항목
<br>
Metering FAIL, Power On Reset, Server Ack는 실행할 때 체크가 꺼져 있다. 창 제목 버전은 1.50

### ui/app.py
```python
APP_VERSION = "1.50"
off_by_default = {"Metering FAIL", "Power On Reset"}
self.server_ack_enabled = tk.BooleanVar(value=False)
```

<br>

### 진행 내용
**Ver 1.50 / 기본 해제 항목**
1. Metering FAIL과 Power On Reset은 실행 시 해제한다
2. Server Ack도 실행 시 해제한다. 프로토콜 세 항목은 그 체크를 켜야 고를 수 있다
3. 창 제목 버전을 1.50으로 올린다. exe에 반영하려면 다시 빌드한다
 --Image 참고 (1.50 기준 이벤트 팝업)-- <br>
<img width="414" height="513" alt="1 52event" src="https://github.com/user-attachments/assets/5bf594b0-9d1e-469a-922b-92b4e2d2d9e9" />
<br>
---

## Ver 1.49 / 이벤트 항목 분류
<br>
이벤트 항목이 창보다 길면 스크롤한다. 이름에 Reset이 있으면 RESET 아래, Ack가 있으면 ACK 아래에 모은다. 판정은 1.48과 같다. 창 제목 버전은 1.49

### ui/app.py
```python
APP_VERSION = "1.49"
resets = [rule for rule in FAIL_RULES if "reset" in rule.name.lower()]
acks = [rule for rule in FAIL_RULES if "ack" in rule.name.lower()]
```

<br>

### 진행 내용
**Ver 1.49 / 이벤트 항목 분류**
1. 이벤트 항목 창에 스크롤을 넣어 프로토콜 2.0버전이 잘리지 않게 한다
2. Reset 항목은 RESET, Ack 항목은 ACK로 묶는다
3. 창 제목 버전을 1.49로 올린다. exe에 반영하려면 다시 빌드한다
<br>
---

## Ver 1.48 / 이벤트 항목
<br>
LOG 테스트 버튼을 이벤트 항목으로 바꾼다. 판정은 1.47과 같다. 창 제목 버전은 1.48

### ui/app.py
```python
APP_VERSION = "1.48"
ttk.Button(settings, text="이벤트 항목", command=self.show_rule_settings)
```

<br>

### 진행 내용
**Ver 1.48 / 이벤트 항목**
1. LOG 테스트 버튼과 설정 창 제목을 이벤트 항목으로 바꾼다
2. 결과 저장 문구도 이벤트 항목으로 맞춘다
3. 창 제목 버전을 1.48로 올린다. exe에 반영하려면 다시 빌드한다
<br>
---

## Ver 1.47 / 프로토콜 버전 표시
<br>
Server Ack 항목은 프로토콜 1.5버전, 1.7버전, 2.0버전으로 보인다. 로그에서는 `+NNMI:4,A3011010`, `+NNMI:4,A4011010`, `+NNMI:4,B1011010`을 찾는다. 창 제목 버전은 1.47

### core/check.py
```python
APP_VERSION = "1.47"
"+NNMI:4,A3011010": "프로토콜 1.5버전",
"+NNMI:4,A4011010": "프로토콜 1.7버전",
"+NNMI:4,B1011010": "프로토콜 2.0버전",
```

<br>

### 진행 내용
**Ver 1.47 / 프로토콜 버전 표시**
1. 체크박스와 결과자료 문구를 프로토콜 버전으로 보여 준다
2. 로그 검색은 `+NNMI:4` 문자열 그대로 한다
3. 창 제목 버전을 1.47로 올린다. exe에 반영하려면 다시 빌드한다
<br>
---

## Ver 1.46 / Server Ack 체크
<br>
LOG 테스트 항목은 체크박스다. Server Ack를 체크하면 `+NNMI:4` 세 항목을 고른다. 판정은 1.45와 같다. 창 제목 버전은 1.46

### ui/app.py
```python
APP_VERSION = "1.46"
ttk.Checkbutton(frame, text="Server Ack", variable=self.server_ack_enabled)
```

<br>

### 진행 내용
**Ver 1.46 / Server Ack 체크**
1. LOG 테스트 선택 항목을 체크박스로 되돌린다
2. Server Ack를 체크했을 때만 세 문자열을 고른다
3. 창 제목 버전을 1.46으로 올린다. exe에 반영하려면 다시 빌드한다
<br>
---

## Ver 1.45 / 버튼 위치
<br>
파일 열기와 결과 저장은 열린 파일 옆에 둔다. FAIL 자동업로드는 최근 24시간 옆에 둔다. Server ACK는 LOG 테스트 창의 메뉴에서 고른다. 판정은 1.44와 같다. 창 제목 버전은 1.45

### ui/app.py
```python
APP_VERSION = "1.45"
ttk.Button(period_opts, text="FAIL 자동업로드", command=self.show_upload_settings)
bar.add_cascade(label="Server ACK", menu=acks)
```

<br>

### 진행 내용
**Ver 1.45 / 버튼 위치**
1. 파일 열기와 결과 저장을 열린 파일 옆으로 옮긴다
2. 결과자료 버튼을 FAIL 자동업로드로 바꾸고 최근 24시간 옆에 둔다
3. Server ACK 체크를 LOG 테스트 창의 메뉴로 옮긴다
4. 창 제목 버전을 1.45로 올린다. exe에 반영하려면 다시 빌드한다
<br>
---

## Ver 1.44 / 미확인 Server ACK
<br>
`+NNMI:5` 이상은 미수신으로 남기지 않는다. `Unconfirmed Server Ack`로 그 줄을 따로 남긴다. 화면 판정은 1.43과 같다. 창 제목 버전은 1.44

### core/check.py
```python
APP_VERSION = "1.44"
UNCONFIRMED_ACK = "Unconfirmed Server Ack"
if any(code >= 5 for code in codes):
    ...
```

<br>

### 진행 내용
**Ver 1.44 / 미확인 Server ACK**
1. 송신 후 2분 안에 `+NNMI:5` 이상이 있으면 `Server Ack not Recevied`로 남기지 않는다
2. 그 줄은 `Unconfirmed Server Ack`로 따로 남긴다
3. 창 제목 버전을 1.44로 올린다. exe에 반영하려면 다시 빌드한다
<br>
---

## Ver 1.43 / Server ACK 체크
<br>
Server ACK 설정에서 `+NNMI:4,A3011010`, `+NNMI:4,A4011010`, `+NNMI:4,B1011010`을 각각 켜고 끈다. 해제된 항목은 결과자료에 남기지 않는다. 화면 판정은 1.42와 같다. 창 제목 버전은 1.43

### ui/app.py
```python
APP_VERSION = "1.43"
ttk.Button(settings, text="Server ACK", command=self.show_ack_settings)
```

<br>

### 진행 내용
**Ver 1.43 / Server ACK 체크**
1. Server ACK 버튼으로 세 문자열의 체크를 연다
2. 체크된 문자열만 2분 미수신 시 결과자료에 남긴다
3. 창 제목 버전을 1.43으로 올린다. exe에 반영하려면 다시 빌드한다
<br>
---

## Ver 1.42 / 사용 안내 두 번 클릭 종료 수정
<br>
사용 안내 창 제목 표시줄을 두 번 눌러도 종료되지 않는다. 작업 영역 크기로 커졌다가 다시 이전 크기로 돌아온다. 판정은 1.41과 같다. 창 제목 버전은 1.42

### ui/app.py
```python
APP_VERSION = "1.42"
target._caption_zoom_pending = True
```

<br>

### 진행 내용
**Ver 1.42 / 사용 안내 두 번 클릭 종료 수정**
1. 제목 표시줄 두 번 클릭 처리를 창 메시지 밖에서 실행해 강제 종료를 막는다
2. 창 제목 버전을 1.42로 올린다. exe에 반영하려면 다시 빌드한다
<br>
---

## Ver 1.41 / 사용 안내도 두 번 클릭
<br>
사용 안내 창의 제목 표시줄을 두 번 누르면 작업 영역 크기로 커지고, 다시 두 번 누르면 이전 크기로 돌아온다. 판정은 1.40과 같다. 창 제목 버전은 1.41

### ui/app.py
```python
APP_VERSION = "1.41"
self._enable_caption_zoom(popup)
```

<br>

### 진행 내용
**Ver 1.41 / 사용 안내도 두 번 클릭**
1. 사용 안내 창 제목 표시줄을 두 번 누르면 최대화와 이전 크기를 오간다
2. 창 제목 버전을 1.41로 올린다. exe에 반영하려면 다시 빌드한다
<br>
---

## Ver 1.40 / 제목 표시줄 두 번 클릭
<br>
제목 표시줄을 두 번 누르면 작업 영역 크기로 커지고, 다시 두 번 누르면 이전 크기로 돌아온다. 판정은 1.39와 같다. 창 제목 버전은 1.40

### ui/app.py
```python
APP_VERSION = "1.40"
if msg == 0x00A3 and wparam == 2:
    self.after(0, self._toggle_zoom)
```

<br>

### 진행 내용
**Ver 1.40 / 제목 표시줄 두 번 클릭**
1. 창 제목 표시줄을 두 번 누르면 최대화와 이전 크기를 오간다
2. 창 제목 버전을 1.40으로 올린다. exe에 반영하려면 다시 빌드한다
<br>
---

## Ver 1.39 / 설정은 팝업
<br>
조회 기간은 시작·종료와 체크를 두 줄로 나눈다. 결과자료, LOG 테스트, 생존 신고는 버튼으로 설정 창을 연다. 판정은 1.38과 같다. 창 제목 버전은 1.39

### ui/app.py
```python
APP_VERSION = "1.39"
ttk.Button(settings, text="결과자료", command=self.show_upload_settings)
ttk.Button(settings, text="LOG 테스트", command=self.show_rule_settings)
ttk.Button(settings, text="생존 신고", command=self.show_heartbeat_settings)
```

<br>

### 진행 내용
**Ver 1.39 / 설정은 팝업**
1. 조회 기간 첫 줄은 시작·종료, 다음 줄은 기간 무시·현재까지·최근 24시간이다
2. 결과자료 체크와 경로, LOG 테스트 체크는 각 설정 창에서 고른다
3. 가이드 순서를 화면 순서에 맞춘다
4. 창 제목 버전을 1.39로 올린다. exe에 반영하려면 다시 빌드한다
<br>
---

## Ver 1.38 / Server Ack는 송신마다
<br>
송신 후 2분이 지나도 `+NNMI:4,A3011010` 또는 `+NNMI:4,B1011010`이 없으면 그 송신마다 결과자료에 남긴다. 창 제목 버전은 1.38

### core/check.py
```python
APP_VERSION = "1.38"
("Server Ack not Recevied", "+NNMI:4,A3011010", re.compile(r"\+NNMI:4,A3011010"))
("Server Ack not Recevied", "+NNMI:4,B1011010", re.compile(r"\+NNMI:4,B1011010"))
```

<br>

### 진행 내용
**Ver 1.38 / Server Ack는 송신마다**
1. `+NNMI:4,A3011010`이 2분 안에 없으면 그 송신마다 `Server Ack not Recevied`를 결과자료에 남긴다
2. `+NNMI:4,B1011010`도 같은 조건으로 송신마다 남긴다
3. 같은 송신 시각은 다시 기록하지 않는다
4. 창 제목 버전을 1.38로 올린다. exe에 반영하려면 다시 빌드한다
<br>
---

### 2026-12-14 GitHub Commit

## Ver 1.37 / 생존 신고 표기
<br>
역할을 관리자로 두고, 목록의 컴퓨터·마지막 생존을 디바이스·마지막 신고 시간으로 바꾼다. 창 제목 버전은 1.37

### ui/app.py
```python
APP_VERSION = "1.37"
values=("구성원", "관리자")
tree.heading("host", text="디바이스")
tree.heading("time", text="마지막 신고 시간")
```

<br>

### 진행 내용
**Ver 1.37 / 생존 신고 표기**
1. 역할 Head를 관리자로 바꾼다
2. 목록의 컴퓨터를 디바이스로, 마지막 생존을 마지막 신고 시간으로 바꾼다
3. 창 제목 버전을 1.37로 올린다. exe에 반영하려면 다시 빌드한다
<br>
---

## Ver 1.36 / 구성원 신고 선택 삭제
<br>
관리자에서 구성원 신고를 선택 삭제하면 생존 파일과 무응답 FAIL_LOG를 함께 지운다. 창 제목 버전은 1.36

### core/heartbeat.py, ui/app.py
```python
APP_VERSION = "1.36"
delete_member_report(host, alive_dir=alive_dir, upload_dir=upload_dir or None)
```

<br>

### 진행 내용
**Ver 1.36 / 구성원 신고 선택 삭제**
1. 관리자 구성원 신고 목록에 선택 삭제를 둔다
2. 생존 txt와 FAIL_LOG_(디바이스_무응답).txt를 함께 삭제한다
3. 창 제목 버전을 1.36으로 올린다. exe에 반영하려면 다시 빌드한다
4. 화면
 --Image 참고 (관리자)-- <br>
<img width="633" height="449" alt="생존신고헤더" src="https://github.com/user-attachments/assets/cd1df9dd-267d-4b58-aed4-b86501cf2326" />
<br>
 --Image 참고 (구성원)-- <br>
<img width="637" height="457" alt="생존신고구성원" src="https://github.com/user-attachments/assets/ef0c6a10-1b8f-43d1-83a4-661cc7206a21" />
<br>
---

## Ver 1.35 / 생존 신고 관리자 목록
<br>
구성원만 신고 내용을 작성한다. 관리자는 설정 창에서 구성원 생존/무응답과 신고 내용을 본다. 창 제목 버전은 1.35

### ui/app.py
```python
APP_VERSION = "1.35"
ttk.Label(header, text="구성원 신고")
```

<br>

### 진행 내용
**Ver 1.35 / 생존 신고 관리자 목록**
1. 신고 내용 입력은 구성원일 때만 보인다
2. 관리자는 설정 창에서 구성원별 상태와 신고 내용을 확인한다
3. 설정 창의 안내 글은 제거하고 `?` 사용 안내에만 둔다
4. 창 제목 버전을 1.35로 올린다. exe에 반영하려면 다시 빌드한다
<br>
---

## Ver 1.34 / 생존 신고 설정 스크롤
<br>
생존 신고 설정 창을 줄여도 스크롤로 안내 글과 설정을 본다. 창 제목 버전은 1.34

### ui/app.py
```python
APP_VERSION = "1.34"
canvas.configure(yscrollcommand=scroll.set)
```

<br>

### 진행 내용
**Ver 1.34 / 생존 신고 설정 스크롤**
1. 생존 신고 설정 창을 줄여도 세로 스크롤로 본다
2. 안내 글을 설정 창 안에 두고 휠로도 스크롤한다
3. 창 제목 버전을 1.34로 올린다. exe에 반영하려면 다시 빌드한다
<br>
---

## Ver 1.33 / 사용 안내 스크롤
<br>
사용 안내 창을 줄여도 스크롤로 나머지 글을 본다. 창 제목 버전은 1.33

### ui/app.py
```python
APP_VERSION = "1.33"
text.bind("<MouseWheel>", on_wheel)
popup.bind("<MouseWheel>", on_wheel)
```

<br>

### 진행 내용
**Ver 1.33 / 사용 안내 스크롤**
1. 사용 안내 창을 줄여도 세로 스크롤로 글을 본다
2. 마우스 휠로도 스크롤한다
3. 창 제목 버전을 1.33으로 올린다. exe에 반영하려면 다시 빌드한다
<br>
---

## Ver 1.32 / 생존 신고 설정 창
<br>
생존 신고 설정은 메인 화면이 아니라 버튼으로 여는 창에서 바꾼다. 창 제목 버전은 1.32

### ui/app.py
```python
APP_VERSION = "1.32"
ttk.Button(upload, text="생존 신고", command=self.show_heartbeat_settings)
```

<br>

### 진행 내용
**Ver 1.32 / 생존 신고 설정 창**
1. 메인 화면의 생존 신고 입력칸을 제거한다
2. 결과자료 줄의 생존 신고 버튼으로 설정 창을 연다
3. 창 제목 버전을 1.32로 올린다. exe에 반영하려면 다시 빌드한다
<br>
---

## Ver 1.31 / 생존 신고
<br>
구성원은 생존 보고 폴더에 주기적으로 신고하고, 관리자는 5분 무응답을 결과자료에 남긴다. 창 제목 버전은 1.31

### core/heartbeat.py, ui/app.py
```python
APP_VERSION = "1.31"
write_alive(folder, note)
stale = list_stale(folder, exclude=computer_name())
```

<br>

### 진행 내용
**Ver 1.31 / 생존 신고**
1. 생존 신고 체크, 구성원/관리자 역할, 생존 보고 폴더, 신고 내용 입력칸을 둔다
2. 구성원은 1분마다 생존 파일을 갱신한다
3. 관리자는 5분 이상 갱신이 없으면 결과자료에 무응답을 기록한다
4. FAIL 업로드는 각 PC가 직접 하며 관리자를 거치지 않는다
5. 창 제목 버전을 1.31로 올린다. exe에 반영하려면 다시 빌드한다
<br>
---

### 2026-11-03 GitHub Commit

## Ver 1.30 / 긴 줄은 가로 스크롤
<br>
열린 파일과 FAIL LOG의 긴 글은 칸을 넓혀 가로로 스크롤한다. 창 제목 버전은 1.30

### ui/app.py
```python
APP_VERSION = "1.30"
self.file_list.bind("<Shift-MouseWheel>", self._scroll_x)
self.file_tree.column("content", width=content_width, stretch=False)
```

<br>

### 진행 내용
**Ver 1.30 / 긴 줄은 가로 스크롤**
1. 열린 파일의 경로와 FAIL LOG의 항목, 내용은 글 길이에 맞춰 칸을 넓힌다
2. 창보다 길면 아래 가로 스크롤로 끝까지 본다. Shift를 누른 채 휠로도 움직인다
3. 창 제목 버전을 1.30으로 올린다. exe에 반영하려면 다시 빌드한다
<br>
---

## Ver 1.29 / 결과자료는 경로를 고른 뒤
<br>
이번 실행에서 폴더를 고르거나 경로를 고친 뒤에만 결과자료를 기록한다. 창 제목 버전은 1.29

### ui/app.py
```python
APP_VERSION = "1.29"
self._upload_dir_confirmed = False
```

<br>

### 진행 내용
**Ver 1.29 / 결과자료는 경로를 고른 뒤**
1. 결과자료 경로는 체크 전에도 고친다
2. 지난번에 저장된 경로만으로는 기록하지 않는다
3. 이번 실행에서 폴더를 고르거나 경로를 고치면 그때 기록한다
4. 창 제목 버전을 1.29로 올린다. exe에 반영하려면 다시 빌드한다
<br>
---

## Ver 1.28 / 결과자료 경로는 체크 전
<br>
결과자료 폴더는 체크하기 전에 지정한다. 창 제목 버전은 1.28

### ui/app.py
```python
APP_VERSION = "1.28"
ttk.Button(upload, text="폴더 선택", command=self._choose_upload_dir)
```

<br>

### 진행 내용
**Ver 1.28 / 결과자료 경로는 체크 전**
1. 결과자료 업데이트는 꺼진 상태에서도 경로를 고친다
2. 체크하면 그때 적혀 있는 폴더로 기록한다
3. 창 제목 버전을 1.28로 올린다. exe에 반영하려면 다시 빌드한다
<br>
---

## Ver 1.27 / 체크는 바로 반영
<br>
체크를 바꾸면 칸은 바로 바뀌고, 긴 로그를 다시 읽는 일은 클릭 밖에서 한 번만 한다. 창 제목 버전은 1.27

### ui/app.py
```python
APP_VERSION = "1.27"
self._redraw_job = self.after(50, self._redraw_results)
```

<br>

### 진행 내용
**Ver 1.27 / 체크는 바로 반영**
1. 체크를 누르면 칸만 바로 바꾸고, 목록 다시 그리기는 클릭이 끝난 뒤 한 번만 한다
2. 결과자료의 FAIL, N/A, ACK 검사는 화면 클릭 밖에서 돌린다
3. FAIL LOG 칸 너비를 줄마다 다시 재지 않는다. 긴 줄은 가로 스크롤로 본다
4. 창 제목 버전을 1.27로 올린다. exe에 반영하려면 다시 빌드한다
<br>
---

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

## Ver 1.26 / ACK는 송신 후 2분
<br>
ACK 없음 스탬프는 AT+QLWULDATAEX 또는 AT+QLWULDATA 이후 2분을 본다. 창 제목 버전은 1.26

### core/check.py
```python
ACK_WAIT = timedelta(minutes=2)
_SEND = re.compile(r"AT\+QLWULDATA(?:EX)?(?![A-Z0-9])")
```

<br>

### 진행 내용
**Ver 1.26 / ACK는 송신 후 2분**
1. `AT+QLWULDATAEX` 또는 `AT+QLWULDATA` 출력 시각부터 2분을 본다
2. 그 안에 `+NNMI:4,A3011010`이 없으면 `Server Ack not Recevied`, `+QLWULDATASTATUS:4`가 없으면 `Delivert Ack not Recevied`를 결과자료에 한 번 남긴다
3. 2분이 지나기 전에는 스탬프를 남기지 않는다. 화면의 PASS, FAIL은 그대로다
4. 창 제목 버전을 1.26으로 올린다. exe에 반영하려면 다시 빌드한다
<br>
---

## Ver 1.25 / ACK 스탬프는 끝난 주기만
<br>
ACK 없음 스탬프는 다음 송신이 시작된 주기만 본다. 창 제목 버전은 1.25

### core/check.py
```python
cycles = _SEND.split(text)
if len(cycles) < 3:
    return ()
```

<br>

### 진행 내용
**Ver 1.25 / ACK 스탬프는 끝난 주기만**
1. `AT+QLWULDATA` 송신 뒤, 다음 송신이 시작된 구간만 ACK 유무를 본다
2. 송신이 한 번뿐이거나 아직 다음 송신이 없으면 스탬프를 남기지 않는다
3. 화면의 PASS, FAIL, N/A와 `[INFO]DELIVERY ACK FAIL`은 그대로다
4. 창 제목 버전을 1.25로 올린다. exe에 반영하려면 다시 빌드한다
<br>
---

## Ver 1.24 / ACK 없음 스탬프
<br>
결과자료에만 Server Ack, Delivery Ack 없음 스탬프를 남긴다. 화면의 PASS, FAIL은 바꾸지 않는다. 창 제목 버전은 1.24

### core/check.py
```python
("Server Ack not Recevied", "+NNMI:4,A3011010")
("Delivert Ack not Recevied", "+QLWULDATASTATUS:4")
```

<br>

### 진행 내용
**Ver 1.24 / ACK 없음 스탬프**
1. 판정 구간에 `+NNMI:4,A3011010`이 없으면 결과자료에 `Server Ack not Recevied`를 한 번 남긴다
2. 판정 구간에 `+QLWULDATASTATUS:4`가 없으면 결과자료에 `Delivert Ack not Recevied`를 한 번 남긴다
3. `[INFO]DELIVERY ACK FAIL`과 화면의 PASS, FAIL, N/A는 그대로다
4. 창 제목 버전을 1.24로 올린다. exe에 반영하려면 다시 빌드한다
<br>
---

## Ver 1.23 / 사용 안내의 2시간 기준
<br>
사용 안내의 PASS, FAIL, N/A 설명을 판정과 같게 고친다. 창 제목 버전은 1.23

### ui/app.py
```python
APP_VERSION = "1.23"
기준 시각은 종료 시각과 현재 시각 중 더 이른 쪽이다.
PASS는 기록하지 않는다.
```

<br>

### 진행 내용
**Ver 1.23 / 사용 안내의 2시간 기준**
1. 2시간 공백은 로그 사이와, 마지막 로그부터 기준 시각까지로 안내한다. 기준 시각은 종료와 현재 중 더 이른 쪽이다
2. 2시간 이상은 N/A로 안내한다. 기간 무시는 PASS 또는 FAIL만 나온다고 안내한다
3. 결과자료에는 PASS를 기록하지 않는다고 안내한다
4. 창 제목 버전을 1.23으로 올린다. exe에 반영하려면 다시 빌드한다
<br>
---

## Ver 1.22 / 최근 24시간
<br>
최근 24시간 체크로 판정 구간을 현재 시각 기준 24시간으로 고정한다. 창 제목 버전은 1.22

### ui/app.py
```python
APP_VERSION = "1.22"
text="최근 24시간"
start = end - timedelta(hours=24)
```

<br>

### 진행 내용
**Ver 1.22 / 최근 24시간**
1. `최근 24시간`을 켜면 시작은 현재 시·분의 24시간 전, 종료는 현재 시·분이다. 새로고침마다 다시 계산한다
2. 화면의 PASS, FAIL, N/A와 결과자료의 FAIL, N/A 기록은 그 구간을 본다
3. `종료 오늘`은 `현재까지`로, `날짜 무시`는 `기간 무시`로 이름을 바꾼다
4. 창 제목 버전을 1.22로 올린다. exe에 반영하려면 다시 빌드한다
<br>
---

## Ver 1.21 / FAIL LOG 시각
<br>
결과자료 파일은 내용에 있는 시각을 날짜 칸에 다시 쓰지 않는다. 창 제목 버전은 1.21

### core/event_log.py
```python
"항목\t줄\t내용",
f"{name}\t{line}\t{_content_time(logged_on, content)}"
```

<br>

### 진행 내용
**Ver 1.21 / FAIL LOG 시각**
1. `FAIL_LOG_(로그파일명).txt`에서 날짜 칸을 뺀다
2. 내용에 같은 시각이 없을 때만 내용 앞에 시각을 한 번 붙인다
3. 창 제목 버전을 1.21로 올린다. exe에 반영하려면 다시 빌드한다
<br>
---

## Ver 1.20 / 사용 안내 문체
<br>
사용 안내를 업무 기준 문장으로 바꾼다. 창 제목 버전은 1.20

### ui/app.py
```python
APP_VERSION = "1.20"
선택 시 새로고침마다 종료 시각을 현재 시·분으로 갱신한다.
```

<br>

### 진행 내용
**Ver 1.20 / 사용 안내 문체**
1. 사용 안내를 업무 기준 문장으로 바꾼다
2. 창 제목 버전을 1.20으로 올린다. exe에 반영하려면 다시 빌드한다
<br>
---

## Ver 1.19 / 사용 안내 제목
<br>
사용 안내에서 `#`로 시작하는 대분류만 굵게 표시한다. 창 제목 버전은 1.19

### ui/app.py
```python
APP_VERSION = "1.19"
text.tag_configure("heading", font=(FONT[0], 12, "bold"))
if line.startswith("# "):
    text.tag_add("heading", f"{index}.0", f"{index}.end")
```

<br>

### 진행 내용
**Ver 1.19 / 사용 안내 제목**
1. 사용 안내의 `#` 대분류만 굵게 표시한다
2. 창 제목 버전을 1.19로 올린다. exe에 반영하려면 다시 빌드한다
<br>
---

## Ver 1.18 / 사용 안내 글자 크기
<br>
사용 안내 글자를 12로 키우고, 보이는 비율이 같도록 팝업을 672x552로 키운다. 창 제목 버전은 1.18

### ui/app.py
```python
APP_VERSION = "1.18"
popup.geometry("672x552")
text = tk.Text(frame, wrap="word", font=(FONT[0], 12), height=18, relief="flat")
```

<br>

### 진행 내용
**Ver 1.18 / 사용 안내 글자 크기**
1. 사용 안내 글자를 10에서 12로 키운다
2. 한 화면에 보이는 글 비율이 유지되도록 팝업을 672x552로 키운다
3. 창 제목 버전을 1.18로 올린다. exe에 반영하려면 다시 빌드한다
<br>
---

## Ver 1.17 / 사용 안내 대분류
<br>
사용 안내 대분류 앞에 `#`를 붙인다. 창 제목 버전은 1.17

### ui/app.py
```python
APP_VERSION = "1.17"
# 조회 기간
```

<br>

### 진행 내용
**Ver 1.17 / 사용 안내 대분류**
1. 사용 안내의 대분류 앞에 `#`를 붙인다
2. 창 제목 버전을 1.17로 올린다. exe에 반영하려면 다시 빌드한다
<br>
---

## Ver 1.16 / 안내 원 크기
<br>
오른쪽 `?` 원과 글자를 더 크게 둔다. 원은 글자보다 여유 있게 키운다. 창 제목 버전은 1.16

### ui/app.py
```python
APP_VERSION = "1.16"
size = 34
text = mark.create_text(size / 2, size / 2, text="?", fill="#ffffff", font=(FONT[0], 13, "bold"))
```

<br>

### 진행 내용
**Ver 1.16 / 안내 원 크기**
1. 도구 모음 오른쪽 `?` 원을 34픽셀로 키운다
2. 글자는 13으로 키우고, 원 여백이 글자보다 더 크게 남게 한다
3. 창 제목 버전을 1.16으로 올린다. exe에 반영하려면 다시 빌드한다
<br>
---

## Ver 1.15 / 원형 안내 표시
<br>
오른쪽 `?`는 사각형이 아니라 파란 원 가운데에 둔다. 창 제목 버전은 1.15

### ui/app.py
```python
APP_VERSION = "1.15"
oval = mark.create_oval(1, 1, size - 2, size - 2, fill="#1a5fb4", outline="#1a5fb4")
text = mark.create_text(size / 2, size / 2, text="?", fill="#ffffff", font=(FONT[0], 11, "bold"))
```

<br>

### 진행 내용
**Ver 1.15 / 원형 안내 표시**
1. 도구 모음 오른쪽 `?`를 파란 원 안에 둔다
2. 글자의 세로 위치를 원 가운데로 맞춘다
3. 창 제목 버전을 1.15로 올린다. exe에 반영하려면 다시 빌드한다
<br>
---

## Ver 1.14 / 안내 표시 배경
<br>
오른쪽 `?`는 파란 배경 위에 흰 글자로 둔다. 창 제목 버전은 1.14

### ui/app.py
```python
APP_VERSION = "1.14"
mark = tk.Label(parent, text="?", fg="#ffffff", bg="#1a5fb4")
```

<br>

### 진행 내용
**Ver 1.14 / 안내 표시 배경**
1. 도구 모음 오른쪽 `?`에 파란 배경을 채운다. 글자는 흰색이다
2. 마우스를 올리면 배경이 조금 진해지고, 누르면 사용 안내 팝업이 열린다
3. 창 제목 버전을 1.14로 올린다. exe에 반영하려면 다시 빌드한다
<br>
---

## Ver 1.13 / 안내 표시
<br>
사용 안내는 도구 모음 버튼이 아니라 오른쪽 `?`를 눌러 연다. 창 제목 버전은 1.13

### ui/app.py
```python
APP_VERSION = "1.13"
mark = tk.Label(parent, text="?", font=(FONT[0], 13, "bold"), fg="#1a5fb4", cursor="hand2")
```

<br>

### 진행 내용
**Ver 1.13 / 안내 표시**
1. 도구 모음 오른쪽의 사용 안내 버튼을 `?` 표시로 바꾼다
2. `?`를 누르면 사용 안내 팝업이 열린다. 마우스를 올리면 사용 안내라고 보인다
3. 창 제목 버전을 1.13으로 올린다. exe에 반영하려면 다시 빌드한다
<br>
---

## Ver 1.12 / 사용 안내
<br>
도구 모음 오른쪽의 사용 안내를 누르면 조작 기준 팝업이 열린다. 창 제목 버전은 1.12

### ui/app.py
```python
APP_VERSION = "1.12"
ttk.Button(toolbar, text="사용 안내", command=self.show_guide).pack(side="right")
```

<br>

### 진행 내용
**Ver 1.12 / 사용 안내**
1. 도구 모음 오른쪽에 사용 안내 버튼을 둔다
2. 누르면 조회 기간, 종료 오늘, 2시간 N/A, 결과자료 업데이트, 파일 열기와 새로고침 기준을 팝업으로 보여 준다
3. 창 제목 버전을 1.12로 올린다. exe에 반영하려면 다시 빌드한다
<br>
---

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
