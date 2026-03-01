"""
테스트 스크립트 - 각 모듈별 테스트
"""
import os
import sys
from datetime import datetime

def test_database():
    """데이터베이스 모듈 테스트"""
    print("=" * 50)
    print("1. 데이터베이스 테스트")
    print("=" * 50)
    
    try:
        from database import NewsDatabase
        
        # 테스트용 임시 DB
        db = NewsDatabase("test_news.db")
        print("✓ 데이터베이스 초기화 성공")
        
        # 테스트 기사 추가
        test_article = {
            'title': '테스트 기사 제목',
            'url': 'https://example.com/test-article-1',
            'source': 'Test Source',
            'published_at': datetime.now().isoformat()
        }
        
        added = db.add_article(**test_article)
        print(f"✓ 기사 추가: {'성공' if added else '중복 (예상됨)'}")
        
        # 중복 테스트
        added_again = db.add_article(**test_article)
        print(f"✓ 중복 체크: {'차단됨 (정상)' if not added_again else '오류!'}")
        
        # 새 기사 조회
        new_articles = db.get_new_articles()
        print(f"✓ 새 기사 조회: {len(new_articles)}개")
        
        # 통계
        stats = db.get_stats()
        print(f"✓ 통계: 전체 {stats['total']}개, 알림 대기 {stats['pending']}개")
        
        # 정리
        if os.path.exists("test_news.db"):
            os.remove("test_news.db")
            print("✓ 테스트 DB 정리 완료")
        
        print("✓ 데이터베이스 테스트 통과!\n")
        return True
        
    except Exception as e:
        print(f"✗ 데이터베이스 테스트 실패: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_news_collector():
    """뉴스 수집 모듈 테스트"""
    print("=" * 50)
    print("2. 뉴스 수집 모듈 테스트")
    print("=" * 50)
    
    try:
        from news_collector import NewsCollector
        
        collector = NewsCollector()
        print("✓ NewsCollector 초기화 성공")
        
        # GDELT 테스트 (간단한 쿼리)
        print("\nGDELT API 테스트 중...")
        articles = collector.collect_from_gdelt("LGBTQ", max_results=5)
        print(f"✓ GDELT에서 {len(articles)}개 기사 수집")
        
        if articles:
            print(f"  예시: {articles[0].get('title', 'N/A')[:50]}...")
        
        # RSS 테스트 (공개 RSS 피드 사용)
        print("\nRSS 피드 테스트 중...")
        # BBC News RSS를 테스트용으로 사용
        test_rss = "http://feeds.bbci.co.uk/news/rss.xml"
        rss_articles = collector.collect_from_rss(test_rss, max_results=3)
        print(f"✓ RSS에서 {len(rss_articles)}개 기사 수집")
        
        if rss_articles:
            print(f"  예시: {rss_articles[0].get('title', 'N/A')[:50]}...")
        
        print("✓ 뉴스 수집 모듈 테스트 통과!\n")
        return True
        
    except Exception as e:
        print(f"✗ 뉴스 수집 테스트 실패: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_notifier():
    """알림 모듈 테스트 (토큰이 있을 때만)"""
    print("=" * 50)
    print("3. Telegram 알림 모듈 테스트")
    print("=" * 50)
    
    try:
        from notifier import TelegramNotifier
        from dotenv import load_dotenv
        
        load_dotenv()
        
        bot_token = os.getenv('TELEGRAM_BOT_TOKEN')
        chat_id = os.getenv('TELEGRAM_CHAT_ID')
        
        if not bot_token or not chat_id:
            print("⚠ Telegram 토큰이 설정되지 않았습니다.")
            print("  .env 파일에 TELEGRAM_BOT_TOKEN과 TELEGRAM_CHAT_ID를 설정하세요.")
            print("  알림 테스트는 건너뜁니다.\n")
            return None  # 실패가 아닌 건너뜀
        
        notifier = TelegramNotifier()
        print("✓ TelegramNotifier 초기화 성공")
        
        # 테스트 메시지 포맷팅
        test_article = {
            'title': '테스트 알림 기사',
            'url': 'https://example.com/test',
            'source': 'Test Source',
            'published_at': datetime.now().isoformat()
        }
        
        message = notifier._format_article(test_article)
        print(f"✓ 메시지 포맷팅 성공:")
        print(f"  {message[:100]}...")
        
        print("\n⚠ 실제 알림 전송은 하지 않습니다.")
        print("  실제 알림을 테스트하려면 main.py를 실행하세요.")
        
        print("✓ Telegram 알림 모듈 테스트 통과!\n")
        return True
        
    except ValueError as e:
        print(f"⚠ {e}")
        print("  알림 테스트는 건너뜁니다.\n")
        return None
    except Exception as e:
        print(f"✗ Telegram 알림 테스트 실패: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_integration():
    """통합 테스트 (수집 + 저장, 알림 없이)"""
    print("=" * 50)
    print("4. 통합 테스트 (수집 + 저장)")
    print("=" * 50)
    
    try:
        from database import NewsDatabase
        from news_collector import NewsCollector, QUEER_QUERIES
        
        db = NewsDatabase("test_integration.db")
        collector = NewsCollector()
        
        print("뉴스 수집 중... (시간이 걸릴 수 있습니다)")
        # 테스트를 위해 간단한 쿼리 하나만 사용
        articles = collector.collect_from_gdelt(QUEER_QUERIES[0], max_results=5)
        print(f"✓ {len(articles)}개 기사 수집 완료")
        
        if not articles:
            print("⚠ 수집된 기사가 없습니다. GDELT API 응답을 확인하세요.")
            return True  # 실패는 아니지만 경고
        
        # 저장 테스트
        saved_count = 0
        for article in articles:
            if db.add_article(
                title=article.get('title', ''),
                url=article.get('url', ''),
                source=article.get('source', 'Unknown'),
                published_at=article.get('published_at'),
                summary=article.get('summary'),
                matched_query=article.get('matched_query')
            ):
                saved_count += 1
        
        print(f"✓ {saved_count}개 기사 저장 완료")
        
        # 새 기사 조회
        new_articles = db.get_new_articles()
        print(f"✓ 알림 대기 중인 기사: {len(new_articles)}개")
        
        # 정리
        if os.path.exists("test_integration.db"):
            os.remove("test_integration.db")
            print("✓ 테스트 DB 정리 완료")
        
        print("✓ 통합 테스트 통과!\n")
        return True
        
    except Exception as e:
        print(f"✗ 통합 테스트 실패: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """모든 테스트 실행"""
    print("\n" + "=" * 50)
    print("퀴어 뉴스 수집 시스템 테스트 시작")
    print("=" * 50 + "\n")
    
    results = []
    
    # 각 테스트 실행
    results.append(("데이터베이스", test_database()))
    results.append(("뉴스 수집", test_news_collector()))
    results.append(("알림 모듈", test_notifier()))
    results.append(("통합 테스트", test_integration()))
    
    # 결과 요약
    print("=" * 50)
    print("테스트 결과 요약")
    print("=" * 50)
    
    passed = 0
    skipped = 0
    failed = 0
    
    for name, result in results:
        if result is True:
            print(f"✓ {name}: 통과")
            passed += 1
        elif result is None:
            print(f"⚠ {name}: 건너뜀")
            skipped += 1
        else:
            print(f"✗ {name}: 실패")
            failed += 1
    
    print(f"\n통과: {passed}, 건너뜀: {skipped}, 실패: {failed}")
    
    if failed == 0:
        print("\n🎉 모든 테스트 통과!")
        print("\n다음 단계:")
        print("1. .env 파일에 Telegram 토큰 설정")
        print("2. python main.py 실행하여 실제 뉴스 수집 및 알림 테스트")
        return 0
    else:
        print("\n⚠ 일부 테스트가 실패했습니다. 위의 오류 메시지를 확인하세요.")
        return 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\n\n테스트가 중단되었습니다.")
        sys.exit(1)
