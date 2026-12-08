# Sui Korea Weekly

팀원이 자신의 컴퓨터와 AI로 Sui Korea 주간 리포트를 작성하는 인계 레포입니다. 이전 대화 기록 없이 사용할 수 있습니다. 가이드는 한국어, 최종 리포트는 영어입니다.

## 처음 시작하는 팀원

1. 이 공개 레포를 컴퓨터에 clone합니다. 레포를 읽는 데 GitHub 초대는 필요하지 않습니다. 아래 최종 Google 파일을 수정하려면 별도의 편집 권한이 필요합니다.

   ```sh
   git clone https://github.com/annnzel/sui-korea-weekly.git
   cd sui-korea-weekly
   ```

2. [시작 가이드](START_HERE.md)를 읽고 이번 주 X CSV, Telegram 통계 XLSX, 메인 채팅 export, 최신 KOL Results를 준비합니다. 원본 파일은 `input/` 아래 또는 레포 외부에 보관합니다.
3. Codex/Claude Code 등에서 **clone한 폴더를 열고** 아래 요청을 입력합니다. 파일 첨부 방식의 AI라면 필요한 가이드와 이번 주 자료를 첨부합니다. URL만으로 레포 전체를 읽지 못하는 AI에서는 clone 또는 파일 첨부 방식을 사용합니다.

   ```text
   이 레포의 AGENTS.md와 AI_PROMPT.md를 읽고 Sui Korea 위클리를 작성해줘.
   보고 기준 금요일: YYYY-MM-DD
   X CSV: [현재 컴퓨터 경로/첨부]
   TG 공지방 XLSX: [경로/첨부]
   TG 채팅방 XLSX: [경로/첨부]
   한국 메인 TG 대화 내역: [폴더/첨부]
   최신 KOL Results: [링크]
   추가 KOL 포스트: [링크/없음]
   팔로워는 실제 수집일을 표시해줘.
   지정된 최종 Google 시트와 문서에 반영하고 저장 결과를 확인해줘.
   ```

**기본 집계는 KST 금요일–목요일입니다.** 보고 기준 금요일은 활동 종료 다음 날입니다. 예: 2026-12-11 보고 → 2026-12-04–10 활동. 과거 숫자를 새 주차에 재사용하지 않습니다.

## 최종 저장 위치

- [Metrics](https://docs.google.com/spreadsheets/d/13V8tX3rIXZchAfuRaQ0y3rjpX_i91ZZqO8WrYgPLO0g/edit)
- [Weekly report](https://docs.google.com/document/d/1OIY8YtwI0Ve-pqi8RBKwHzV6Ky2pdx97gVmCXTgdC5w/edit)

매주 이 두 파일의 Korea만 갱신합니다. 이 레포는 **작업 방법과 보조 코드**를 보관하는 곳이며, 통계 원본이나 최종 리포트를 GitHub에 공개하는 용도가 아닙니다.

## 문서와 도구

| 파일 | 용도 |
|---|---|
| [START_HERE.md](START_HERE.md) | 준비할 자료와 담당자 확인 순서 |
| [AI_PROMPT.md](AI_PROMPT.md) | 매주 사용할 상세 실행 프롬프트 |
| [SUI_WEEKLY_GUIDE.md](SUI_WEEKLY_GUIDE.md) | 집계·KOL·감성 분석·거래대금·검수 규칙 |
| [DESTINATION_MAP.md](DESTINATION_MAP.md) | 최종 시트 컬럼과 Docs 구조 |
| [REPORT_TEMPLATE.md](REPORT_TEMPLATE.md) | 영문 보고서 틀 |
| [scripts/README.md](scripts/README.md) | 선택 계산 도구 사용법 |
| [VALIDATION.md](VALIDATION.md) | 검증 범위와 인계 시점의 확인사항 |

Python 3.10 이상이면 추가 패키지 없이 오프라인 검증이 가능합니다.

```sh
python3 scripts/check_package.py
```

선택 도구는 X CSV 합산과 공개 거래소 API 조회만 수행합니다. Telegram 분석과 Google 업데이트는 연결 권한이 있는 AI가 가이드에 따라 실행해야 합니다. 각자 Google 연결을 설정하며, API 키·쿠키·개인 채팅·원본 통계를 commit하지 않습니다. `input/`, `output/` 등 데이터 폴더와 통계 파일은 `.gitignore`로 제외합니다.

## 다음 주에도 사용하기

작업 전에 `git pull --ff-only`로 가이드를 갱신하고 이번 주 원본 자료·날짜를 새로 전달합니다. 최종 파일의 live 구조를 다시 확인합니다. 공유 파일 권한을 바꾸거나 외부 메시지를 보내는 작업은 별도 요청이 필요합니다.
