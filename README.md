# 퀴어 뉴스 수집 및 알림 에이전트

퀴어 관련 뉴스를 자동으로 수집하고 새 기사에 대해 알림을 보내주는 OpenClaw 에이전트입니다.

## 주요 기능

- **뉴스 수집**: GDELT API와 RSS 피드를 통해 퀴어 관련 뉴스 수집
- **중복 제거**: URL 기반 중복 방지로 같은 기사 재알림 방지
- **자동 알림**: Telegram을 통해 새 기사 알림
- **주기 실행**: Cron을 통한 자동 주기 실행 (하루 2회)
- **키워드 하이라이트**: 특정 키워드(광주, 청소년 등) 매칭 시 별표 표시

## 설치

```bash
# Python 3.8 이상 필요
pip install -r requirements.txt
```

## 설정

### 1. 환경 변수 설정

`.env` 파일을 생성하고 다음 변수들을 설정하세요:

```bash
cp env.example .env
# .env 파일을 편집하여 토큰 입력
```

```
TELEGRAM_BOT_TOKEN=your_bot_token_here
TELEGRAM_CHAT_ID=your_chat_id_here
```

### 2. Telegram 봇 생성

1. [@BotFather](https://t.me/botfather)에게 `/newbot` 명령어로 봇 생성
2. 받은 토큰을 `TELEGRAM_BOT_TOKEN`에 입력
3. 봇과 대화를 시작한 후, 다음 중 하나로 채팅 ID 확인:
   - [@userinfobot](https://t.me/userinfobot)에게 메시지 전송
   - `https://api.telegram.org/bot<YOUR_BOT_TOKEN>/getUpdates` 접속

### 3. RSS 피드 추가 (선택사항)

`rss_feeds.txt` 파일에 원하는 RSS 피드 URL을 한 줄에 하나씩 추가하세요:

```
https://example.com/rss/queer-news
https://another-site.com/feed
```

## 사용법

### 테스트

먼저 시스템이 정상 작동하는지 테스트하세요:

```bash
# 전체 테스트 실행
python test.py
```

자세한 테스트 가이드는 [TEST_GUIDE.md](TEST_GUIDE.md)를 참조하세요.

### 직접 실행

```bash
python main.py
```

Telegram 토큰이 없어도 뉴스 수집은 진행되며, 알림만 건너뜁니다.

### Telegram 봇으로 명령어 실행

Telegram에서 명령어로 뉴스 수집을 실행할 수 있습니다:

```bash
python telegram_bot.py
```

봇이 실행되면 Telegram에서 다음 명령어를 사용할 수 있습니다:
- `/start` - 시작 메시지 표시
- `/collect` - 뉴스 수집 실행
- `/notify` - 알림 대기 중인 기사 전송
- `/status` - 현재 데이터베이스 상태 확인
- `/help` - 도움말 표시

### OpenClaw 에이전트로 실행

OpenClaw 에이전트 설정 파일(`agent.yaml`)을 사용하여 주기적으로 실행할 수 있습니다.

```bash
# OpenClaw가 설치되어 있다면
openclaw run agent.yaml
```

### Cron으로 직접 실행 (OpenClaw 없이)

```bash
# crontab 편집
crontab -e

# 다음 줄 추가 (한국 시간 기준 하루 2회)
0 9 * * * cd /path/to/queernews && /usr/bin/python3 main.py
0 18 * * * cd /path/to/queernews && /usr/bin/python3 main.py
```

## 커스터마이징

### 검색 쿼리 수정

`news_collector.py` 파일의 `QUEER_QUERIES` 리스트를 수정하여 검색 쿼리를 변경할 수 있습니다:

```python
QUEER_QUERIES = [
    '("LGBTQ" OR "퀴어") AND (정책 OR policy)',
    # 원하는 쿼리 추가
]
```

### 하이라이트 키워드 변경

`notifier.py` 파일의 `highlight_keywords` 리스트를 수정:

```python
highlight_keywords = ['광주', '청소년', 'youth', 'student']
```

### 알림 개수 조정

`main.py`의 `get_new_articles(limit=10)` 부분을 수정하여 알림 개수를 조정할 수 있습니다.

## 데이터베이스

SQLite 데이터베이스(`news.db`)에 수집된 기사가 저장됩니다.

- **테이블 구조**: `articles` 테이블에 기사 정보 저장
- **중복 방지**: URL 기반으로 중복 체크
- **알림 상태**: `is_notified` 플래그로 알림 전송 여부 추적

## 보안 주의사항

⚠️ **중요**: OpenClaw는 격리 환경(VM/컨테이너)에서 실행하는 것을 권장합니다.

자세한 보안 가이드는 [SECURITY.md](SECURITY.md)를 참조하세요.

- API 키와 토큰은 환경 변수로 관리
- 최소 권한 원칙 준수
- 주기적으로 토큰 교체 권장
- `.env` 파일은 절대 Git에 커밋하지 않기

## 문제 해결

### GDELT API 오류
- GDELT API는 무료이지만 Rate limiting이 있을 수 있습니다
- 네트워크 연결 확인
- 쿼리 문법 확인

### Telegram 알림이 오지 않음
- 봇 토큰 확인
- 채팅 ID 확인 (봇과 대화를 시작했는지 확인)
- 봇이 차단되지 않았는지 확인

### 중복 알림
- 데이터베이스 파일(`news.db`)이 정상적으로 생성되었는지 확인
- 파일 권한 확인

## 라이선스

MIT License
