"""
간단한 Telegram 봇 테스트 스크립트
봇이 메시지를 받는지 확인
"""
import os
import sys
import asyncio
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

load_dotenv()


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """시작 명령어"""
    await update.message.reply_text("✅ 봇이 정상 작동 중입니다!\n\n/help 명령어로 도움말을 볼 수 있습니다.")


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """도움말"""
    await update.message.reply_text("📖 사용 가능한 명령어:\n/start - 시작\n/help - 도움말\n/echo [메시지] - 메시지 반복")


async def echo_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """에코 명령어"""
    if context.args:
        text = ' '.join(context.args)
        await update.message.reply_text(f"📢 {text}")
    else:
        await update.message.reply_text("사용법: /echo [메시지]")


async def echo_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """일반 메시지 에코"""
    await update.message.reply_text(f"받은 메시지: {update.message.text}")


def main():
    bot_token = os.getenv('TELEGRAM_BOT_TOKEN')
    if not bot_token:
        print("[ERROR] TELEGRAM_BOT_TOKEN 환경 변수가 설정되지 않았습니다.")
        return 1
    
    # 토큰 정리
    bot_token = bot_token.strip().strip('"').strip("'")
    if ' ' in bot_token:
        token_parts = bot_token.split()
        bot_token = ':'.join(part.strip(':') for part in token_parts if part.strip(':'))
    
    print("=" * 50)
    print("간단한 Telegram 봇 테스트")
    print("=" * 50)
    print(f"봇 토큰: {bot_token[:10]}...")
    print("\n이 봇은 메시지를 받으면 반복합니다.")
    print("Telegram에서 봇에게 메시지를 보내보세요.")
    print("=" * 50)
    
    try:
        application = Application.builder().token(bot_token).build()
        
        # 핸들러 등록
        application.add_handler(CommandHandler("start", start_command))
        application.add_handler(CommandHandler("help", help_command))
        application.add_handler(CommandHandler("echo", echo_command))
        application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, echo_message))
        
        print("\n[OK] 봇 시작 중...")
        print("[INFO] Telegram에서 봇에게 메시지를 보내보세요.")
        application.run_polling(drop_pending_updates=True)
        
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
