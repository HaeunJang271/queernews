"""
설정 파일(.env) 검증 스크립트
"""
import os
import sys
from dotenv import load_dotenv

load_dotenv()


def check_bot_token(token):
    """봇 토큰 형식 검증"""
    if not token:
        return False, "토큰이 비어있습니다"
    
    # 공백 제거
    token_clean = token.strip()
    
    # 공백이 있는지 확인
    if ' ' in token_clean:
        return False, f"토큰에 공백이 포함되어 있습니다: '{token_clean[:20]}...'"
    
    # 형식 확인 (숫자:문자열)
    if ':' not in token_clean:
        return False, "토큰 형식이 올바르지 않습니다 (콜론(:)이 없음)"
    
    parts = token_clean.split(':')
    if len(parts) != 2:
        return False, "토큰 형식이 올바르지 않습니다 (콜론이 여러 개이거나 형식 오류)"
    
    if not parts[0].isdigit():
        return False, "토큰의 첫 부분이 숫자가 아닙니다"
    
    if len(parts[1]) < 10:
        return False, "토큰의 두 번째 부분이 너무 짧습니다"
    
    return True, token_clean


def check_chat_id(chat_id_str):
    """채팅 ID 검증"""
    if not chat_id_str:
        return False, "채팅 ID가 비어있습니다"
    
    chat_id_clean = chat_id_str.strip()
    
    # 공백 제거
    if ' ' in chat_id_clean:
        return False, f"채팅 ID에 공백이 포함되어 있습니다: '{chat_id_clean}'"
    
    # 숫자 확인
    try:
        chat_id = int(chat_id_clean)
        return True, str(chat_id)
    except ValueError:
        return False, f"채팅 ID가 유효한 숫자가 아닙니다: '{chat_id_clean}'"


def main():
    print("=" * 50)
    print("설정 파일(.env) 검증")
    print("=" * 50)
    
    # .env 파일 존재 확인
    if not os.path.exists('.env'):
        print("\n[ERROR] .env 파일이 없습니다!")
        print("\n.env 파일을 생성하고 다음을 추가하세요:")
        print("TELEGRAM_BOT_TOKEN=your_bot_token_here")
        print("TELEGRAM_CHAT_ID=your_chat_id_here")
        return 1
    
    print("\n[OK] .env 파일 발견")
    
    # 토큰 확인
    bot_token = os.getenv('TELEGRAM_BOT_TOKEN')
    print(f"\n봇 토큰 확인 중...")
    
    if not bot_token:
        print("[ERROR] TELEGRAM_BOT_TOKEN이 설정되지 않았습니다")
        print("\n.env 파일에 다음을 추가하세요:")
        print("TELEGRAM_BOT_TOKEN=your_bot_token_here")
        return 1
    
    # 토큰 검증
    is_valid, result = check_bot_token(bot_token)
    if not is_valid:
        print(f"[ERROR] 봇 토큰 오류: {result}")
        print("\n올바른 형식:")
        print("TELEGRAM_BOT_TOKEN=123456789:ABCdefGHIjklMNOpqrsTUVwxyz")
        print("\n주의사항:")
        print("- 콜론(:) 앞뒤에 공백이 없어야 합니다")
        print("- 따옴표로 감싸지 마세요")
        print("- BotFather가 준 토큰을 그대로 복사하세요")
        
        # 공백이 있는 경우 수정 제안
        if ' ' in bot_token:
            token_fixed = bot_token.replace(' ', '').replace(':', ':', 1)
            print(f"\n수정 제안:")
            print(f"TELEGRAM_BOT_TOKEN={token_fixed}")
        
        return 1
    
    print(f"[OK] 봇 토큰 형식 올바름: {result[:20]}...")
    
    # 채팅 ID 확인
    chat_id_str = os.getenv('TELEGRAM_CHAT_ID')
    print(f"\n채팅 ID 확인 중...")
    
    if not chat_id_str:
        print("[WARN] TELEGRAM_CHAT_ID가 설정되지 않았습니다")
        print("\n채팅 ID를 얻으려면:")
        print("1. Telegram에서 봇을 찾아서 /start 명령어 전송")
        print("2. python get_chat_id.py 실행")
        return 1
    
    # 채팅 ID 검증
    is_valid, result = check_chat_id(chat_id_str)
    if not is_valid:
        print(f"[ERROR] 채팅 ID 오류: {result}")
        print("\n올바른 형식:")
        print("TELEGRAM_CHAT_ID=123456789")
        print("\n주의사항:")
        print("- 숫자만 입력하세요 (따옴표 없이)")
        print("- 공백이 없어야 합니다")
        return 1
    
    print(f"[OK] 채팅 ID 형식 올바름: {result}")
    
    # 최종 확인
    print("\n" + "=" * 50)
    print("[OK] 모든 설정이 올바릅니다!")
    print("=" * 50)
    print("\n다음 단계:")
    print("1. python test_telegram.py - 연결 테스트")
    print("2. python main.py - 뉴스 수집 및 알림")
    
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\n\n취소되었습니다.")
        sys.exit(1)
