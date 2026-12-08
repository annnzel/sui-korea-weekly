# Sui Korea 위클리: 다른 컴퓨터에서 시작하기

이 레포를 팀원 컴퓨터에 clone하고 AI에서 폴더를 열면 기존 대화 기록 없이도 위클리를 작성할 수 있습니다. Git 없이 파일을 첨부하는 AI에서도 가이드와 자료를 함께 전달하면 됩니다. 가이드는 한국어, 최종 리포트는 영어입니다. 기준 확인일: 2026-12-08 KST.

## 1. 최종 저장 위치

- **Metrics:** https://docs.google.com/spreadsheets/d/13V8tX3rIXZchAfuRaQ0y3rjpX_i91ZZqO8WrYgPLO0g/edit
- **Weekly report:** https://docs.google.com/document/d/1OIY8YtwI0Ve-pqi8RBKwHzV6Ky2pdx97gVmCXTgdC5w/edit

앞으로 이 두 파일을 업데이트합니다. 과거 대화에 나온 다른 출력 링크에는 쓰지 않습니다. KOL Results 시트는 입력자료이며 최종 Metrics와 다릅니다.

## 2. 팀원이 준비할 것

1. 본인 Google 계정으로 두 최종 파일을 열고 편집할 수 있는지 확인합니다. AI 도구의 Google 연결 또는 로그인된 브라우저 접근도 따로 필요합니다. 브라우저 로그인만으로 AI에 편집 권한이 생기지는 않습니다.
2. 아래 자료를 이번 주와 전주가 포함되도록 내보냅니다. 로컬 경로만 보내면 다른 컴퓨터에서 열 수 없으므로 AI가 있는 컴퓨터에 파일을 옮기거나 직접 첨부합니다.
3. AI에서 clone한 레포 폴더를 열거나 가이드 파일들을 첨부하고 `AI_PROMPT.md`의 요청문을 복사합니다. 보고 기준 금요일과 자료 위치만 채우면 됩니다. GitHub의 비공개 레포 접근과 Google 편집 권한은 각각 확인합니다.

| 자료 | 준비 방법 / 용도 |
|---|---|
| X `account_overview_analytics.csv` | @SuiNetworkKR 계정에서 이번 주 + 전주 14일 이상 포함해 다운로드. 주간 impressions·engagements·posts·net follows 계산 |
| 텔레그램 공지방 통계 XLSX | `💧 Sui Foundation 🔊 News Korean` 일별 views·reactions·growth. 게시물 수와 링크는 실제 공지 게시물로 확인 |
| 텔레그램 채팅방 통계 XLSX | `💧 Sui Blockchain ~ Korean` 일별 messages·growth |
| 텔레그램 대화 내역 | **한국 메인 채팅방** Telegram Desktop export. HTML이면 messages.html, messages2.html 등 전부 포함한 폴더/ZIP. JSON도 가능. Basecamp 별도 방으로 대체하지 않음 |
| KOL 자료 | 최신 Results 탭 링크 + 이번 주 별도 전달받은 포스트 URL. 지난달 tracker에 이번 달 글이 없는지 확인 |
| 팔로워 스냅샷 | 금요일에 Sui 공식 X·TG 및 경쟁사 X를 수집. 늦으면 실제 수집일을 기록 |
| 있으면 유용 | X 게시물별 분석 CSV, 이벤트 결과/당첨자/참여자 자료, 완료 여부가 확인된 캠페인 정보 |

**매주 금요일 15:00 KST 제출 기준. 활동 기간은 직전 금요일 00:00부터 이번 금요일 00:00 전까지입니다.** 예: 2026-12-11 기준 → 2026-12-04–10. 날짜는 예시이며 자동으로 이번 주로 쓰지 않습니다.

## 3. AI에 보낼 짧은 요청문

```text
이 레포의 Sui Korea 위클리 인계 가이드를 읽고 실행해줘.
보고 기준 금요일: YYYY-MM-DD
팔로워 수집 기준: 실제 수집일 (늦게 수집했으면 그 날짜 표시)
X CSV: [첨부 파일명 또는 현재 컴퓨터 경로]
TG 공지방 XLSX: [파일명/경로]
TG 채팅방 XLSX: [파일명/경로]
한국 메인 TG 대화 내역: [첨부 ZIP 또는 폴더 경로]
이번 주 KOL Results: [최신 링크]
추가 KOL 링크: [있으면 입력, 없으면 없음]
AI_PROMPT.md와 SUI_WEEKLY_GUIDE.md를 따라 새 최종 Metrics와 Docs에 반영해줘.
```

## 4. 완료 확인

- Metrics에서 이번 주 Korea 행, Top posts, KOL posts, Competitors, KR exchange volume을 확인합니다.
- Docs에서 해당 주차 탭/섹션의 **Korea**를 확인합니다. 일본·베트남 및 지난주는 그대로 있어야 합니다.
- 원문 포스트 링크를 눌러 보고, 숫자·기간·팔로워 수집일을 확인합니다.
- AI가 쓰기 권한이 없어 저장하지 못했다면 업로드용 표·영문 초안을 받습니다. “완료”라는 말만 믿지 말고 실제 파일을 엽니다.

## 폴더 구성

- `AI_PROMPT.md`: 매주 AI에 붙여넣는 실행 지시
- `SUI_WEEKLY_GUIDE.md`: 계산·조사·검수 규칙과 최신 주의사항
- `DESTINATION_MAP.md`: 최종 시트 컬럼과 문서 구조
- `REPORT_TEMPLATE.md`: 영어 작성 틀
- `scripts/collect_weekly.py`: 선택 사항. X CSV 합산 / 거래소 거래대금 수집. Python 3.10 이상, 추가 패키지 불필요
- `scripts/check_package.py`: 패키지 자체 검증

보조 스크립트는 Google 파일을 수정하지 않습니다. AI가 자체 계산 도구로 동일하게 집계해도 됩니다. 폴더에는 API 키, 쿠키, 로그인 정보, 원본 채팅 내역이 포함되어 있지 않습니다. Surf는 선택 사항이며 거래량은 거래소 공개 API로 수집하므로 Surf 키가 필요하지 않습니다.
