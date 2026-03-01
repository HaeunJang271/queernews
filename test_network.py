"""
네트워크 연결 테스트 스크립트
"""
import requests
import sys
import time


def test_telegram_api():
    """Telegram API 연결 테스트"""
    print("=" * 50)
    print("Telegram API 연결 테스트")
    print("=" * 50)
    
    test_url = "https://api.telegram.org/bot123456789:ABC/getMe"
    
    print("\n1. 기본 연결 테스트 (10초 타임아웃)...")
    try:
        response = requests.get(test_url, timeout=10)
        print(f"[OK] 연결 성공 (상태 코드: {response.status_code})")
        print("   (인증 오류는 정상 - 봇 토큰이 테스트용이므로)")
        return True
    except requests.exceptions.Timeout:
        print("[ERROR] 연결 타임아웃 (10초 초과)")
        return False
    except requests.exceptions.ConnectionError as e:
        print(f"[ERROR] 연결 실패: {e}")
        return False
    except Exception as e:
        print(f"[ERROR] 예상치 못한 오류: {e}")
        return False


def test_internet():
    """일반 인터넷 연결 테스트"""
    print("\n2. 인터넷 연결 테스트...")
    test_urls = [
        "https://www.google.com",
        "https://www.github.com",
    ]
    
    for url in test_urls:
        try:
            response = requests.get(url, timeout=5)
            print(f"[OK] {url} 연결 성공")
            return True
        except Exception as e:
            print(f"[WARN] {url} 연결 실패: {type(e).__name__}")
    
    print("[ERROR] 모든 테스트 사이트 연결 실패")
    return False


def test_telegram_with_timeout():
    """긴 타임아웃으로 Telegram API 테스트"""
    print("\n3. Telegram API 연결 테스트 (30초 타임아웃)...")
    test_url = "https://api.telegram.org/bot123456789:ABC/getMe"
    
    try:
        response = requests.get(test_url, timeout=30)
        print(f"[OK] 연결 성공 (상태 코드: {response.status_code})")
        return True
    except requests.exceptions.Timeout:
        print("[ERROR] 연결 타임아웃 (30초 초과)")
        print("\n가능한 원인:")
        print("1. 방화벽이 api.telegram.org를 차단")
        print("2. 회사/학교 네트워크에서 Telegram API 차단")
        print("3. 프록시 설정 필요")
        print("4. VPN 사용 중일 경우 연결 불안정")
        return False
    except requests.exceptions.ConnectionError as e:
        print(f"[ERROR] 연결 실패: {e}")
        return False


def main():
    print("\n네트워크 진단 시작...\n")
    
    # 1. 일반 인터넷 연결 테스트
    internet_ok = test_internet()
    
    if not internet_ok:
        print("\n" + "=" * 50)
        print("[ERROR] 인터넷 연결에 문제가 있습니다")
        print("=" * 50)
        print("\n해결 방법:")
        print("1. 인터넷 연결 확인")
        print("2. Wi-Fi/이더넷 케이블 확인")
        print("3. 네트워크 설정 확인")
        return 1
    
    # 2. Telegram API 연결 테스트
    telegram_ok = test_telegram_api()
    
    if not telegram_ok:
        # 3. 긴 타임아웃으로 재시도
        telegram_ok = test_telegram_with_timeout()
    
    # 결과 요약
    print("\n" + "=" * 50)
    print("테스트 결과")
    print("=" * 50)
    print(f"인터넷 연결: {'[OK]' if internet_ok else '[ERROR]'}")
    print(f"Telegram API: {'[OK]' if telegram_ok else '[ERROR]'}")
    
    if internet_ok and not telegram_ok:
        print("\n인터넷은 연결되지만 Telegram API에 접근할 수 없습니다.")
        print("\n가능한 해결 방법:")
        print("1. 방화벽/보안 소프트웨어에서 api.telegram.org 허용")
        print("2. 프록시 설정 (필요한 경우)")
        print("3. VPN 사용 중이라면 VPN 연결 확인")
        print("4. 회사/학교 네트워크라면 관리자에게 문의")
        print("5. 모바일 핫스팟 사용 시도")
        return 1
    elif not internet_ok:
        print("\n인터넷 연결에 문제가 있습니다.")
        return 1
    else:
        print("\n[OK] 모든 네트워크 테스트 통과!")
        return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\n\n취소되었습니다.")
        sys.exit(1)
