# 보너스 과제 결과

모든 결과는 `gemini-3.1-flash-lite`, `temperature 0.3`, `max_tokens 1024`로 2026-12-23에 실행해 얻었습니다.

<br>

## 1. 이전 미션 저장소에 적용

- 저장소 : [my-workspace-in-cloud](https://github.com/jongkyubae92/my-workspace-in-cloud)
- 브랜치 : `feature/hidden-key-input`
- PR 링크 : [feat(call_once): 환경변수가 없을 때 API 키 숨김 입력 추가 (#1)](https://github.com/jongkyubae92/my-workspace-in-cloud/pull/1)
- 변경 내용 : `call_once.py`가 환경변수에서 키를 찾지 못하면 숨김 입력으로 직접 받도록 했습니다. <br>
실습 중 `read` 명령이 먼저 끝나 붙여 넣은 키가 셸 명령어로 실행된 문제를 줄이기 위한 변경입니다.

`-convention`과 `-why` 옵션을 사용해 `commit`과 `pr`을 한 번씩 실행했습니다.

<br><br>

### ⑴ AI 초안

```text
--- Commit Message ---
feat(auth): API 키 미설정 시 getpass를 통한 안전한 입력 구현

- call_once.py에서 getpass 모듈을 사용하여 환경변수가 없을 경우 API 키를 보안 입력 방식으로 직접 입력받도록 수정했습니다.
- README.md에 환경변수 없이 실행 시 키를 직접 입력하는 방식에 대한 안내를 추가하여 셸 기록 노출 문제를 방지했습니다.
----------------------
```

```text
--- PR Title ---
feat(auth): API 키 직접 입력 시 보안 강화 및 입력 방식 개선

--- PR Body ---
## Why
- 셸의 read 명령이 먼저 종료되어 API 키가 셸 명령어로 실행되거나 기록에 남는 보안 문제를 방지하고자 했습니다.
- 환경변수 설정 없이도 API 키를 안전하게 입력받을 수 있도록 사용성을 개선했습니다.

## What
- getpass 모듈을 사용하여 API 키 입력 시 화면에 문자가 표시되지 않도록 변경했습니다.
- 환경변수 AI_API_KEY가 없을 경우, 표준 입력(stdin)을 통해 키를 직접 입력받는 로직을 추가했습니다.
- README 문서에 환경변수 없이 실행할 경우의 키 입력 방식과 보안 이점을 명시했습니다.

## How to Test
- 환경변수 AI_API_KEY를 설정하지 않은 상태에서 python3 call_once.py를 실행하여 KEY 프롬프트가 나타나는지 확인합니다.
- 키를 입력할 때 화면에 문자가 표시되지 않는지 확인하고, 입력 후 정상적으로 API가 호출되는지 확인합니다.
---------------
```

<br><br>

### ⑵ 최종 커밋 메시지와 PR

```text
feat(call_once): 환경변수가 없을 때 API 키 숨김 입력 추가

- call_once.py가 AI_API_KEY를 찾지 못하면 getpass로 키를 입력받습니다.
- README.md에 환경변수 없이 실행하는 방법을 추가했습니다.
```

```text
feat(call_once): 환경변수가 없을 때 API 키 숨김 입력 추가

## Why
- 실습 중 셸의 read 명령이 먼저 끝나서, 붙여 넣은 API 키가 셸 명령어로 실행되고 셸 기록에 남은 적이 있습니다.
- 코드가 입력을 직접 기다리면 같은 문제를 피할 수 있습니다.

## What
- 환경변수 AI_API_KEY가 없으면 getpass로 키를 입력받습니다. 입력한 글자는 화면에 표시되지 않습니다.
- 터미널이 아닌 환경에서는 입력을 기다리지 않고 기존처럼 오류를 출력하고 종료합니다.
- README.md의 실행 방법에 환경변수 없이 실행하는 방법을 추가했습니다.

## How to Test
- AI_API_KEY 없이 python3 call_once.py를 실행하고 키를 입력하면, 입력한 글자가 보이지 않고 상태 코드 200이 출력됩니다.
- 키를 입력하지 않고 Enter를 누르면 오류 메시지가 나오고 종료됩니다.
- AI_API_KEY를 설정하고 실행하면 키를 묻지 않고 바로 호출합니다.
```

<br>

### ⑶ 수정한 부분과 그 이유

| 고친 곳 | AI 초안 | 최종 | 고친 이유 |
| --- | --- | --- | --- |
| 제목의 괄호 | `auth` | `call_once` | `auth`라는 파일이나 폴더가 없음. <br> 실제로 고친 파일 이름을 적음 |
| 제목 | "안전한 입력 구현", <br> "보안 강화" | "숨김 입력 추가" | 제목만 보고도 무엇이 달라졌는지 알 수 있어야 함 |
| Why | "보안 문제를 방지하고자" | "셸 기록에 남은 적이 있습니다" | 실제로 겪은 일을 적어야 리뷰어가 <br> 변경이 필요한지 판단할 수 있음 |
| Why | "사용성을 개선했습니다" | 삭제 | 변경의 목적이 아니라 AI가 추측한 내용임 |
| What | "표시되지 않도록 변경" | "키를 입력받습니다" | 전에는 입력 기능이 없었으므로 <br> 변경이 아니라 추가임 |
| What | 없음 | 터미널이 아니면 <br> 오류를 출력하고 종료 | 코드에 있는 동작인데 초안에서 빠짐 |
| How to Test | 키를 입력하는 경우만 있음 | 빈 입력, 환경변수를 <br> 설정한 경우 추가 | 기존 동작이 그대로인지도 확인해야 함 |

<br>
<br>

## 2. 컨벤션 적용 전후 비교

이전 저장소의 커밋 제목은 `체크리스트에 자원별 직접 생성과 동반 생성 구분 추가`와 `Revise terminology and cloud analogy in README`입니다. <br>
커밋 제목에는 한국어와 영어가 섞여 있고, 변경의 종류가 드러나지 않습니다. <br>
그래서 한국어 명사형 제목에 타입과 스코프를 붙이는 규칙을 [convention.example.md](../convention.example.md)로 정했습니다. <br>

같은 변경(`calc.py`에 나눗셈 함수 추가)으로 비교한 결과입니다.

| 구분 | 적용 전 | 적용 후 |
| --- | --- | --- |
| 제목 | `feat: 나눗셈 연산 기능 추가` | `feat(calc): 나눗셈 연산 기능 추가` |
| 본문 | calc.py 모듈에 0으로 나누는 경우 예외를 발생시키는 divide 함수 구현 | calc.py 모듈에 두 수를 나누는 divide 함수를 새롭게 구현했습니다. <br> / 0으로 나누는 경우를 방지하기 위해 ValueError 예외 처리 로직을 추가했습니다. |
| 달라진 점 | 스코프 없음, 명사형 본문 | 스코프 표기, "~했습니다" 체 본문 |

<br>
<br>

## 3. 안전 모드 ON/OFF 비교

정책과 숫자 기준은 [README](../README.md#6-민감정보와-비용)에 있습니다. <br>
가짜 비밀 값을 넣은 `mailer.py`와 `.env`로 비교했습니다. 

<br>

**ON일 때 AI에 전송된 diff** (로그: `마스킹 비밀 값 1건, 이메일 1건 / 제외한 민감 파일 1개`)

```diff
 SMTP_HOST = "smtp.example.com"
+SMTP_USER = "[MASKED_EMAIL]"
+SMTP_PASSWORD = "[MASKED]"
+MAX_RETRY = 3
```

<br>

**OFF일 때 AI에 전송된 diff**

```diff
 MODE=dev
+DB_PASSWORD=fake-db-5678

 SMTP_HOST = "smtp.example.com"
+SMTP_USER = "admin@example.com"
+SMTP_PASSWORD = "fake-pass-1234"
+MAX_RETRY = 3
```

| 구분 | ON | OFF |
| --- | --- | --- |
| 전송된 비밀 값과 이메일 | 0개 | 3개 |
| 입력 토큰 | 459 | 536 |
| 생성된 제목 | `feat: 메일 발송 설정 및 재시도 횟수 추가` | `feat: 메일 발송 및 데이터베이스 환경 설정 추가` |

<br>

안전 모드에서도 `mailer.py`의 변경은 제대로 요약되었습니다. <br>
대신 `.env`의 변경은 설명에서 빠지므로, 필요하면 사용자가 직접 적어야 합니다.
