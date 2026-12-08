# 선택 보조 스크립트

**Python 3.10 이상**이면 macOS·Windows·Linux에서 추가 설치 패키지 없이 사용할 수 있습니다. AI가 코드 실행을 지원하지 않으면 같은 규칙으로 자체 데이터 분석 도구를 사용해도 됩니다. Google 연결이나 업로드 기능은 포함하지 않습니다.

패키지 폴더를 현재 작업 폴더로 연 다음 실행합니다. Windows에서 `python3` 명령이 없으면 `py -3` 또는 설치된 `python`을 사용합니다. 파일 경로는 본인 컴퓨터 것으로 바꾸고 공백이 있으면 따옴표로 감쌉니다.

```sh
python3 scripts/collect_weekly.py --help
python3 scripts/collect_weekly.py x --csv "input/account_overview_analytics.csv" --csv-timezone "Asia/Seoul (verified export setting)" --report-date 2026-12-04 --out output/x-2026-12-04.json
python3 scripts/collect_weekly.py trading --report-date 2026-12-04 --out output/trading-2026-12-04.json
```

**날짜는 지난 주차 실행 예시입니다. 매주 보고 금요일로 바꿉니다.** `--report-date`는 활동 종료 다음 날인 보고 금요일입니다. 해당 기간이 끝나기 전에는 수집이 중단됩니다. 12/4 기준은 활동 11/27–12/3, 비교 전주 11/20–26입니다. 다음 12/11 기준은 활동 12/4–10이 됩니다. 다른 기간 요청은 AI가 가이드에 따라 별도 계산합니다.

## X 결과

- `weeks.current` / `weeks.previous`: 실제 일자 7개, 원본 열 합계, net follows, ER.
- `wow`: 숫자 비율. 0.10은 +10%. ER 역시 0.047이면 4.7%.
- 빠진 일자·중복·필수 숫자 공백은 조용히 0 처리하지 않고 오류를 냅니다. CSV가 7일만 있으면 전주를 포함해 다시 내보내거나 AI가 이번 주만 수동 집계하고 WoW는 비워 둡니다.
- CSV 날짜 형식은 ISO 또는 `Fri, Dec 04, 2026`. 다른 형식은 원본을 확인해 파서를 조정해야 합니다.
- `--csv-timezone`은 **확인한 설정**만 입력합니다. 이 옵션은 날짜를 변환하지 않고 provenance에 기록합니다. 기본값은 unconfirmed입니다.
- 총 팔로워 수는 만들지 않습니다. 실제 스냅샷을 별도로 확인합니다.

## 거래대금 결과

- `rows`: Metrics에 옮길 week start/end, asset, Upbit/Bithumb/Combined, WoW.
- `data`: 거래소·자산·이번 주/전주 원본 응답, URL, 일별 합계, 공백 검증 기록.
- 원화 정밀도를 보존하기 위해 금액은 JSON에서 문자열로 저장됩니다. 시트에는 **숫자 타입**으로 옮기고 표시만 소수 두 자리로 합니다.
- 정상 완료 전에는 결과 파일을 쓰지 않습니다. 오류가 나면 완전 수집된 것처럼 보고하지 않습니다.
- API 키 없이 공식 공개 endpoint만 사용합니다. 네트워크 차단/상장 변경/429는 재확인해야 합니다.
- `--assets SUI`는 연결 점검용입니다. 이때 `complete_five_asset_set`은 false입니다. 전체 경쟁사 비교 완료로 사용하지 않습니다.
- 새 파일명만 허용해 기존 증거를 덮어쓰지 않습니다. 출력 JSON과 원본 파일은 접근을 제한해 별도 보관하고, 공개 보고서에는 필요한 수치·출처만 씁니다.

## 지원 범위

이 helper는 X 합산과 거래대금 수집만 자동화합니다. Telegram XLSX/대화, 게시물 내용 검증, KOL 누락 검토, Google 파일 업데이트는 AI가 가이드에 따라 수행합니다. 스크립트가 저장됐다는 사실만으로 보고서 작업 완료가 아닙니다.

인계 패키지 확인:

```sh
python3 scripts/check_package.py
```
