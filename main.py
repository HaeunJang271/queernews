"""
퀴어 뉴스 수집 및 알림 메인 스크립트
"""
import os
import sys
from datetime import datetime
from dotenv import load_dotenv

# Windows 콘솔 인코딩 설정
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except AttributeError:
        # Python 3.6 이하에서는 reconfigure가 없음
        import codecs
        sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
        sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')

from database import NewsDatabase
from news_collector import NewsCollector, QUEER_QUERIES, DEFAULT_RSS_FEEDS
from notifier import TelegramNotifier

load_dotenv()


def load_rss_feeds(file_path: str = "rss_feeds.txt") -> list:
    """RSS 피드 목록 파일에서 읽기"""
    feeds = []
    if os.path.exists(file_path):
        with open(file_path, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#'):
                    feeds.append(line)
    return feeds or DEFAULT_RSS_FEEDS


def main():
    """메인 실행 함수"""
    print("=" * 50)
    print("퀴어 뉴스 수집 및 알림 시스템 시작")
    print("=" * 50)
    
    # 데이터베이스 초기화
    db = NewsDatabase()
    
    # 수집기 초기화
    collector = NewsCollector()
    
    # 알림기 초기화 (선택적 - 토큰이 없으면 알림 없이 수집만)
    notifier = None
    try:
        notifier = TelegramNotifier()
        print("[OK] Telegram 알림 초기화 완료")
        
        # 연결 테스트
        print("Telegram 연결 테스트 중...")
        if not notifier.test_connection_sync():
            print("[WARN] Telegram 연결 테스트 실패 - 알림이 전송되지 않을 수 있습니다")
            print("  뉴스 수집은 계속 진행됩니다")
            notifier = None  # 연결 실패 시 알림 비활성화
        else:
            print("[OK] Telegram 알림 활성화")
    except ValueError as e:
        print(f"[WARN] Telegram 알림 비활성화: {e}")
        print("  (뉴스 수집은 계속 진행됩니다)")
    
    # RSS 피드 로드
    rss_feeds = load_rss_feeds()
    print(f"[OK] RSS 피드 {len(rss_feeds)}개 로드")
    print(f"[OK] GDELT 쿼리 {len(QUEER_QUERIES)}개 사용")
    
    # 뉴스 수집
    print("\n뉴스 수집 중...")
    all_articles = collector.collect_all(
        gdelt_queries=QUEER_QUERIES,
        rss_feeds=rss_feeds,
        max_per_source=20
    )
    
    print(f"수집된 기사: {len(all_articles)}개")
    
    # 데이터베이스에 저장 (중복 제거 포함)
    new_count = 0
    for article in all_articles:
        if db.add_article(
            title=article.get('title', ''),
            url=article.get('url', ''),
            source=article.get('source', 'Unknown'),
            published_at=article.get('published_at'),
            summary=article.get('summary'),
            matched_query=article.get('matched_query')
        ):
            new_count += 1
    
    print(f"새로 저장된 기사: {new_count}개")
    
    # 새 기사 조회 (알림 미전송)
    new_articles = db.get_new_articles(limit=10)
    print(f"알림 대기 중인 기사: {len(new_articles)}개")
    
    # 알림 전송 (모든 알림을 한 번에 전송하여 이벤트 루프 문제 방지)
    sent_count = 0
    if notifier and new_articles:
        print("\n알림 전송 중...")
        # 모든 알림을 한 번의 이벤트 루프에서 전송
        sent_count = notifier.send_all_notifications(
            articles=new_articles,
            max_count=10,
            total_collected=len(all_articles),
            new_articles=new_count
        )
        
        # 전송 완료 표시
        for article in new_articles[:sent_count]:
            db.mark_as_notified(article['id'])
    
    # 통계 출력
    stats = db.get_stats()
    print("\n" + "=" * 50)
    print("수집 완료 통계:")
    print(f"  전체 기사: {stats['total']}개")
    print(f"  알림 전송 완료: {stats['notified']}개")
    print(f"  알림 대기: {stats['pending']}개")
    print("=" * 50)
    
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\n\n사용자에 의해 중단되었습니다.")
        sys.exit(1)
    except Exception as e:
        print(f"\n오류 발생: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
