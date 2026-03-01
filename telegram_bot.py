"""
Telegram 봇 명령어 처리 스크립트
명령어로 뉴스 수집을 실행할 수 있습니다.
"""
import os
import sys
import asyncio
from datetime import datetime
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes
from telegram.error import TelegramError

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


def collect_news(send_notification: bool = False) -> dict:
    """뉴스 수집 함수 (main.py의 로직 재사용)"""
    result = {
        'total_collected': 0,
        'new_count': 0,
        'sent_count': 0,
        'error': None
    }
    
    try:
        # 데이터베이스 초기화
        db = NewsDatabase()
        
        # 수집기 초기화
        collector = NewsCollector()
        
        # RSS 피드 로드
        rss_feeds = load_rss_feeds()
        
        # 뉴스 수집
        all_articles = collector.collect_all(
            gdelt_queries=QUEER_QUERIES,
            rss_feeds=rss_feeds,
            max_per_source=20
        )
        
        result['total_collected'] = len(all_articles)
        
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
        
        result['new_count'] = new_count
        
        # 새 기사 조회 (알림 미전송)
        new_articles = db.get_new_articles(limit=10)
        
        # 알림 전송
        if send_notification and new_articles:
            try:
                notifier = TelegramNotifier()
                sent_count = notifier.send_all_notifications(
                    articles=new_articles,
                    max_count=10,
                    total_collected=len(all_articles),
                    new_articles=new_count
                )
                result['sent_count'] = sent_count
                
                # 전송 완료 표시
                for article in new_articles[:sent_count]:
                    db.mark_as_notified(article['id'])
            except Exception as e:
                result['error'] = f"알림 전송 오류: {e}"
        
        # 통계
        stats = db.get_stats()
        result['stats'] = stats
        
    except Exception as e:
        result['error'] = str(e)
        import traceback
        result['traceback'] = traceback.format_exc()
    
    return result


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """봇 시작 명령어"""
    message = "👋 퀴어 뉴스 수집 봇에 오신 것을 환영합니다!\n\n"
    message += "사용 가능한 명령어:\n"
    message += "/start - 시작 메시지 표시\n"
    message += "/collect - 뉴스 수집 실행\n"
    message += "/status - 현재 상태 확인\n"
    message += "/help - 도움말 표시\n"
    
    await update.message.reply_text(message)


async def collect_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """뉴스 수집 명령어"""
    await update.message.reply_text("📰 뉴스 수집을 시작합니다...\n잠시만 기다려주세요.")
    
    try:
        # 뉴스 수집 실행 (동기 함수를 비동기로 실행)
        try:
            result = await asyncio.to_thread(collect_news, False)
        except AttributeError:
            # Python 3.8 이하 호환
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(None, collect_news, False)
        except Exception as e:
            # 오류 발생 시 직접 실행 시도
            print(f"[WARN] 비동기 실행 오류, 직접 실행 시도: {e}")
            result = collect_news(False)
        
        if result.get('error'):
            error_msg = result['error']
            if 'traceback' in result:
                print(f"[ERROR] 수집 오류 상세:\n{result['traceback']}")
            await update.message.reply_text(
                f"❌ 오류 발생:\n{error_msg[:500]}"  # 메시지 길이 제한
            )
            return
        
        # 결과 메시지 생성
        message = "✅ 뉴스 수집 완료!\n\n"
        message += f"📊 수집 통계:\n"
        message += f"  • 수집된 기사: {result.get('total_collected', 0)}개\n"
        message += f"  • 새로 저장된 기사: {result.get('new_count', 0)}개\n"
        
        if 'stats' in result:
            message += f"  • 알림 대기 중: {result['stats'].get('pending', 0)}개\n"
            message += f"  • 전체 기사: {result['stats'].get('total', 0)}개\n"
        
        if result.get('new_count', 0) > 0:
            message += f"\n💡 새 기사 {result['new_count']}개가 발견되었습니다!"
            message += f"\n알림을 받으려면 /notify 명령어를 사용하세요."
        
        await update.message.reply_text(message)
        
    except Exception as e:
        error_detail = str(e)
        import traceback
        traceback_str = traceback.format_exc()
        print(f"[ERROR] collect_command 오류:\n{traceback_str}")
        await update.message.reply_text(
            f"❌ 수집 중 오류 발생:\n{error_detail[:500]}"
        )


async def notify_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """알림 전송 명령어"""
    await update.message.reply_text("📤 알림을 전송합니다...")
    
    try:
        db = NewsDatabase()
        new_articles = db.get_new_articles(limit=10)
        
        if not new_articles:
            await update.message.reply_text("📭 알림할 새 기사가 없습니다.")
            return
        
        notifier = TelegramNotifier()
        sent_count = notifier.send_all_notifications(
            articles=new_articles,
            max_count=10,
            total_collected=0,
            new_articles=len(new_articles)
        )
        
        # 전송 완료 표시
        for article in new_articles[:sent_count]:
            db.mark_as_notified(article['id'])
        
        await update.message.reply_text(
            f"✅ {sent_count}개의 알림을 전송했습니다!"
        )
        
    except Exception as e:
        await update.message.reply_text(
            f"❌ 알림 전송 오류:\n{str(e)}"
        )


async def status_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """상태 확인 명령어"""
    try:
        db = NewsDatabase()
        stats = db.get_stats()
        
        message = "📊 현재 상태\n\n"
        message += f"• 전체 기사: {stats['total']}개\n"
        message += f"• 알림 전송 완료: {stats['notified']}개\n"
        message += f"• 알림 대기: {stats['pending']}개\n"
        
        if stats['pending'] > 0:
            message += f"\n💡 {stats['pending']}개의 새 기사가 알림을 기다리고 있습니다."
            message += f"\n/notify 명령어로 알림을 받을 수 있습니다."
        
        await update.message.reply_text(message)
        
    except Exception as e:
        await update.message.reply_text(
            f"❌ 상태 확인 오류:\n{str(e)}"
        )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """도움말 명령어"""
    message = "📖 도움말\n\n"
    message += "사용 가능한 명령어:\n\n"
    message += "/start - 시작 메시지 표시\n"
    message += "/collect - 뉴스 수집 실행 (GDELT API + RSS)\n"
    message += "/notify - 알림 대기 중인 기사 전송\n"
    message += "/status - 현재 데이터베이스 상태 확인\n"
    message += "/help - 이 도움말 표시\n\n"
    message += "💡 팁:\n"
    message += "• /collect로 뉴스를 수집한 후\n"
    message += "• /notify로 새 기사 알림을 받을 수 있습니다."
    
    await update.message.reply_text(message)


def main():
    """봇 실행"""
    bot_token = os.getenv('TELEGRAM_BOT_TOKEN')
    if not bot_token:
        print("[ERROR] TELEGRAM_BOT_TOKEN 환경 변수가 설정되지 않았습니다.")
        print(".env 파일에 봇 토큰을 설정하세요.")
        return 1
    
    # 토큰에서 공백 제거
    bot_token = bot_token.strip().strip('"').strip("'")
    if ' ' in bot_token:
        token_parts = bot_token.split()
        bot_token = ':'.join(part.strip(':') for part in token_parts if part.strip(':'))
    
    print("=" * 50)
    print("Telegram 봇 시작 중...")
    print("=" * 50)
    print(f"봇 토큰: {bot_token[:10]}... (일부만 표시)")
    print("\n명령어를 사용하려면 Telegram에서 봇에게 메시지를 보내세요:")
    print("  /start - 시작")
    print("  /collect - 뉴스 수집")
    print("  /notify - 알림 전송")
    print("  /status - 상태 확인")
    print("\n봇을 중지하려면 Ctrl+C를 누르세요.")
    print("=" * 50)
    
    # Application 생성
    try:
        application = Application.builder().token(bot_token).build()
    except Exception as e:
        print(f"[ERROR] Application 생성 실패: {e}")
        return 1
    
    # 명령어 핸들러 등록
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("collect", collect_command))
    application.add_handler(CommandHandler("notify", notify_command))
    application.add_handler(CommandHandler("status", status_command))
    application.add_handler(CommandHandler("help", help_command))
    
    # 봇 시작 (polling)
    try:
        print("\n[OK] 봇이 실행 중입니다...")
        print("[INFO] Telegram에서 봇에게 /start 명령어를 보내보세요.")
        application.run_polling(
            allowed_updates=Update.ALL_TYPES,
            drop_pending_updates=True  # 시작 시 대기 중인 업데이트 무시
        )
    except KeyboardInterrupt:
        print("\n\n봇이 중지되었습니다.")
        return 0
    except Exception as e:
        print(f"\n[ERROR] 봇 실행 오류: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\n\n취소되었습니다.")
        sys.exit(1)
