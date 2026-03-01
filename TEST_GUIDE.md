# 테스트 가이드

이 가이드는 퀴어 뉴스 수집 시스템을 테스트하는 방법을 설명합니다.

## 빠른 테스트 (권장)

### 1. 기본 테스트 스크립트 실행

```bash
python test.py
```

이 스크립트는 다음을 테스트합니다:
- ✅ 데이터베이스 모듈 (저장, 중복 제거)
- ✅ 뉴스 수집 모듈 (GDELT API, RSS)
- ✅ Telegram 알림 모듈 (토큰이 있을 때만)
- ✅ 통합 테스트 (수집 + 저장)

### 2. 실제 뉴스 수집 테스트 (알림 없이)

Telegram 토큰 없이도 수집 기능을 테스트할 수 있습니다:

```bash
python main.py
```

`.env` 파일이 없어도 뉴스 수집은 진행되며, 알림만 건너뜁니다.

## 단계별 상세 테스트

### 단계 1: 환경 설정 확인

```bash
# Python 버전 확인 (3.8 이상 필요)
python --version

# 의존성 설치
pip install -r requirements.txt
```

### 단계 2: 데이터베이스 테스트

```python
from database import NewsDatabase

db = NewsDatabase("test.db")
# 기사 추가 테스트
db.add_article(
    title="테스트 기사",
    url="https://example.com/test",
    source="Test Source"
)
# 새 기사 조회
articles = db.get_new_articles()
print(f"새 기사: {len(articles)}개")
```

### 단계 3: 뉴스 수집 테스트

```python
from news_collector import NewsCollector

collector = NewsCollector()
# GDELT에서 수집
articles = collector.collect_from_gdelt("LGBTQ", max_results=5)
print(f"수집된 기사: {len(articles)}개")

# RSS에서 수집
rss_articles = collector.collect_from_rss(
    "http://feeds.bbci.co.uk/news/rss.xml",
    max_results=3
)
print(f"RSS 기사: {len(rss_articles)}개")
```

### 단계 4: Telegram 알림 테스트

#### 4-1. Telegram 봇 생성

1. Telegram에서 [@BotFather](https://t.me/botfather) 찾기
2. `/newbot` 명령어 전송
3. 봇 이름과 사용자명 설정
4. 받은 토큰을 `.env` 파일에 저장:
   ```
   TELEGRAM_BOT_TOKEN=your_token_here
   ```

#### 4-2. 채팅 ID 확인

방법 1: @userinfobot 사용
- [@userinfobot](https://t.me/userinfobot)에게 메시지 전송
- 표시된 ID를 `.env`에 저장:
  ```
  TELEGRAM_CHAT_ID=your_chat_id_here
  ```

방법 2: API 사용
- 브라우저에서 다음 URL 접속 (토큰 교체):
  ```
  https://api.telegram.org/bot<YOUR_BOT_TOKEN>/getUpdates
  ```
- `"chat":{"id":123456789}` 부분의 숫자가 채팅 ID

#### 4-3. 알림 테스트

```python
from notifier import TelegramNotifier

notifier = TelegramNotifier()
test_article = {
    'title': '테스트 알림',
    'url': 'https://example.com',
    'source': 'Test',
    'published_at': '2024-01-01'
}
notifier.send_article(test_article)
```

### 단계 5: 전체 시스템 테스트

```bash
# 전체 파이프라인 테스트
python main.py
```

예상 출력:
```
==================================================
퀴어 뉴스 수집 및 알림 시스템 시작
==================================================
✓ Telegram 알림 활성화
✓ RSS 피드 0개 로드
✓ GDELT 쿼리 4개 사용

뉴스 수집 중...
Collecting from GDELT: ("LGBT" OR "LGBTQ" OR "퀴어" OR "성소수자")...
수집된 기사: 15개
새로 저장된 기사: 12개
알림 대기 중인 기사: 12개

알림 전송 중...
...
```

## 문제 해결

### GDELT API가 기사를 반환하지 않음

- 네트워크 연결 확인
- 쿼리 문법 확인 (특수문자 이스케이프)
- API 응답 확인:
  ```python
  import requests
  response = requests.get(
      "https://api.gdeltproject.org/api/v2/doc/doc",
      params={'query': 'LGBTQ', 'mode': 'artlist', 'format': 'json'}
  )
  print(response.text)
  ```

### 데이터베이스 오류

- 파일 권한 확인
- SQLite3 설치 확인
- 데이터베이스 파일 삭제 후 재시도:
  ```bash
  rm news.db
  python main.py
  ```

### Telegram 알림이 오지 않음

- 봇 토큰 확인
- 채팅 ID 확인 (봇과 대화를 시작했는지 확인)
- 봇이 차단되지 않았는지 확인
- 테스트 메시지 전송:
  ```python
  from notifier import TelegramNotifier
  notifier = TelegramNotifier()
  notifier.send_article({
      'title': '테스트',
      'url': 'https://example.com',
      'source': 'Test',
      'published_at': ''
  })
  ```

## 테스트 체크리스트

- [ ] `python test.py` 실행 - 모든 테스트 통과
- [ ] `.env` 파일 생성 및 토큰 설정
- [ ] `python main.py` 실행 - 뉴스 수집 확인
- [ ] Telegram 알림 수신 확인
- [ ] 데이터베이스에 기사 저장 확인 (`news.db` 파일 확인)
- [ ] 중복 기사가 재알림되지 않는지 확인 (같은 스크립트 2회 실행)

## 다음 단계

테스트가 완료되면:

1. **OpenClaw로 배포**: `agent.yaml` 설정으로 주기 실행
2. **RSS 피드 추가**: `rss_feeds.txt`에 원하는 피드 추가
3. **쿼리 커스터마이징**: `news_collector.py`의 `QUEER_QUERIES` 수정
4. **모니터링**: 로그 파일 확인 및 정기 점검
