"""
Telegram 채팅 ID 자동 확인 스크립트
"""
import requests
import os
import sys
from dotenv import load_dotenv

load_dotenv()


def get_chat_id():
    """봇과의 대화에서 채팅 ID 추출"""
    bot_token_raw = os.getenv('TELEGRAM_BOT_TOKEN')
    
    if not bot_token_raw:
        print("=" * 50)
        print("오류: TELEGRAM_BOT_TOKEN이 설정되지 않았습니다.")
        print("=" * 50)
        print("\n1. .env 파일을 생성하세요")
        print("2. 다음 내용을 추가하세요:")
        print("   TELEGRAM_BOT_TOKEN=your_bot_token_here")
        print("\n봇 토큰은 @BotFather에게 /newbot 명령어로 받을 수 있습니다.")
        return None
    
    # 토큰에서 공백 제거
    bot_token = bot_token_raw.strip().strip('"').strip("'")
    
    # 공백이 있는지 확인하고 제거
    if ' ' in bot_token:
        print("[WARN] 봇 토큰에 공백이 발견되었습니다. 자동으로 제거합니다...")
        # 공백 제거 시도
        token_parts = bot_token.split()
        # 콜론을 기준으로 합치기
        fixed_token = ':'.join(part.strip(':') for part in token_parts if part.strip(':'))
        if ':' in fixed_token and fixed_token.count(':') == 1:
            print(f"  이전: {bot_token[:30]}...")
            print(f"  수정: {fixed_token[:30]}...")
            bot_token = fixed_token
        else:
            print("[ERROR] 봇 토큰 형식이 올바르지 않습니다.")
            print(f"  현재 토큰: {bot_token[:50]}...")
            print("\n.env 파일에서 공백을 제거하세요:")
            print(f"TELEGRAM_BOT_TOKEN={bot_token.replace(' ', '')}")
            return None
    
    print("=" * 50)
    print("Telegram 채팅 ID 확인 중...")
    print("=" * 50)
    print(f"\n봇 토큰: {bot_token[:10]}... (일부만 표시)")
    
    url = f"https://api.telegram.org/bot{bot_token}/getUpdates"
    
    try:
        # 타임아웃을 30초로 증가하고 재시도 추가
        import time
        max_retries = 3
        for attempt in range(max_retries):
            try:
                response = requests.get(url, timeout=30)
                break
            except requests.exceptions.Timeout:
                if attempt < max_retries - 1:
                    wait_time = (attempt + 1) * 2
                    print(f"[WARN] 연결 타임아웃, {wait_time}초 후 재시도 ({attempt + 1}/{max_retries})")
                    time.sleep(wait_time)
                    continue
                else:
                    print("\n[ERROR] 연결 타임아웃 (30초 초과, 3회 시도 실패)")
                    print("\n가능한 원인:")
                    print("1. 인터넷 연결 문제")
                    print("2. 방화벽이 api.telegram.org를 차단")
                    print("3. 프록시 설정 필요")
                    print("4. VPN 사용 중일 경우 연결 불안정")
                    print("\n해결 방법:")
                    print("- 인터넷 연결 확인")
                    print("- 방화벽/보안 소프트웨어에서 Telegram API 허용")
                    print("- 프록시 설정이 있다면 환경 변수에 설정")
                    return None
        response.raise_for_status()
        data = response.json()
        
        if not data.get('ok'):
            print(f"\n오류: API 응답 오류 - {data.get('description', 'Unknown error')}")
            return None
        
        results = data.get('result', [])
        
        if not results:
            print("\n" + "=" * 50)
            print("봇과 대화를 시작하지 않았습니다!")
            print("=" * 50)
            print("\n다음 단계를 따라하세요:")
            print("1. Telegram 앱/웹에서 봇을 찾아서 열기")
            print("   (봇 사용자명으로 검색하거나 BotFather가 준 링크 사용)")
            print("2. 봇에게 /start 명령어 전송")
            print("   또는 아무 메시지나 보내기 (예: '안녕', '테스트')")
            print("3. 이 스크립트를 다시 실행하세요")
            print("\n봇을 찾는 방법:")
            print("- BotFather에게 /mybots 명령어로 봇 목록 확인")
            print("- 봇 사용자명으로 Telegram에서 검색")
            return None
        
        # 가장 최근 메시지에서 채팅 ID 추출
        print(f"\n발견된 업데이트: {len(results)}개\n")
        
        chat_ids = set()
        for update in results:
            if 'message' in update:
                chat = update['message']['chat']
                chat_id = chat['id']
                chat_ids.add(chat_id)
                
                name = chat.get('first_name', '')
                if chat.get('last_name'):
                    name += ' ' + chat.get('last_name', '')
                name = name.strip() or '이름 없음'
                
                chat_type = chat.get('type', 'unknown')
                
                print(f"채팅 ID: {chat_id}")
                print(f"이름: {name}")
                print(f"타입: {chat_type}")
                print("-" * 50)
        
        if chat_ids:
            # 가장 최근 채팅 ID 사용
            latest_chat_id = list(chat_ids)[-1]
            print(f"\n[OK] 채팅 ID 확인 완료!")
            print(f"\n사용할 채팅 ID: {latest_chat_id}")
            print(f"\n.env 파일에 다음을 추가하세요:")
            print(f"TELEGRAM_CHAT_ID={latest_chat_id}")
            
            # .env 파일이 있으면 자동으로 추가할지 물어보기
            if os.path.exists('.env'):
                print(f"\n.env 파일에 자동으로 추가할까요? (y/n): ", end='')
                try:
                    answer = input().strip().lower()
                    if answer == 'y' or answer == 'yes':
                        # .env 파일 읽기
                        with open('.env', 'r', encoding='utf-8') as f:
                            content = f.read()
                        
                        # TELEGRAM_CHAT_ID가 이미 있으면 업데이트, 없으면 추가
                        if 'TELEGRAM_CHAT_ID' in content:
                            import re
                            content = re.sub(
                                r'TELEGRAM_CHAT_ID=.*',
                                f'TELEGRAM_CHAT_ID={latest_chat_id}',
                                content
                            )
                        else:
                            if not content.endswith('\n'):
                                content += '\n'
                            content += f'TELEGRAM_CHAT_ID={latest_chat_id}\n'
                        
                        with open('.env', 'w', encoding='utf-8') as f:
                            f.write(content)
                        
                        print("[OK] .env 파일에 채팅 ID가 추가되었습니다!")
                except:
                    pass
            
            return latest_chat_id
        
    except requests.exceptions.RequestException as e:
        print(f"\n오류: 네트워크 오류 - {e}")
        print("인터넷 연결을 확인하세요.")
        return None
    except Exception as e:
        print(f"\n오류 발생: {e}")
        import traceback
        traceback.print_exc()
        return None


if __name__ == "__main__":
    try:
        get_chat_id()
    except KeyboardInterrupt:
        print("\n\n취소되었습니다.")
        sys.exit(1)
