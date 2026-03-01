"""
Telegram 연결 테스트 스크립트
"""
import os
import sys
from dotenv import load_dotenv
from notifier import TelegramNotifier

load_dotenv()


def main():
    print("=" * 50)
    print("Telegram 연결 테스트")
    print("=" * 50)
    
    try:
        notifier = TelegramNotifier()
        print(f"\n봇 토큰: {notifier.bot_token[:10]}... (일부만 표시)")
        print(f"채팅 ID: {notifier.chat_id}")
        
        print("\n연결 테스트 중...\n")
        success = notifier.test_connection_sync()
        
        if success:
            print("\n" + "=" * 50)
            print("[OK] 모든 테스트 통과!")
            print("=" * 50)
            print("\n이제 python main.py를 실행하면 알림이 정상적으로 전송됩니다.")
            return 0
        else:
            print("\n" + "=" * 50)
            print("[ERROR] 연결 테스트 실패")
            print("=" * 50)
            print("\n문제 해결 방법:")
            print("1. .env 파일의 TELEGRAM_BOT_TOKEN과 TELEGRAM_CHAT_ID 확인")
            print("2. Telegram에서 봇을 찾아서 /start 명령어 전송")
            print("3. python get_chat_id.py 실행하여 올바른 채팅 ID 확인")
            return 1
            
    except ValueError as e:
        print(f"\n[ERROR] 설정 오류: {e}")
        print("\n.env 파일에 다음이 설정되어 있는지 확인하세요:")
        print("  TELEGRAM_BOT_TOKEN=your_bot_token")
        print("  TELEGRAM_CHAT_ID=your_chat_id")
        return 1
    except Exception as e:
        print(f"\n[ERROR] 오류 발생: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\n\n취소되었습니다.")
        sys.exit(1)
