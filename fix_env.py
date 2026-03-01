"""
.env 파일의 봇 토큰 공백 자동 수정 스크립트
"""
import os
import re


def fix_env_file():
    """.env 파일의 봇 토큰에서 공백 제거"""
    env_file = '.env'
    
    if not os.path.exists(env_file):
        print("[ERROR] .env 파일이 없습니다.")
        return False
    
    print("=" * 50)
    print(".env 파일 수정 중...")
    print("=" * 50)
    
    # 파일 읽기
    with open(env_file, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    modified = False
    new_lines = []
    
    for line in lines:
        original_line = line
        line = line.rstrip('\n\r')
        
        # TELEGRAM_BOT_TOKEN 라인 찾기
        if line.startswith('TELEGRAM_BOT_TOKEN='):
            value = line.split('=', 1)[1]
            
            # 공백이 있는지 확인
            if ' ' in value:
                # 공백 제거
                value_fixed = value.replace(' ', '')
                
                # 따옴표 제거
                value_fixed = value_fixed.strip('"').strip("'")
                
                print(f"\n[수정] 봇 토큰에서 공백 제거:")
                print(f"  이전: {line[:60]}...")
                print(f"  수정: TELEGRAM_BOT_TOKEN={value_fixed[:60]}...")
                
                line = f"TELEGRAM_BOT_TOKEN={value_fixed}"
                modified = True
        
        # TELEGRAM_CHAT_ID 라인도 확인
        elif line.startswith('TELEGRAM_CHAT_ID='):
            value = line.split('=', 1)[1]
            
            # 공백이 있는지 확인
            if ' ' in value:
                value_fixed = value.replace(' ', '').strip('"').strip("'")
                print(f"\n[수정] 채팅 ID에서 공백 제거:")
                print(f"  이전: {line}")
                print(f"  수정: TELEGRAM_CHAT_ID={value_fixed}")
                line = f"TELEGRAM_CHAT_ID={value_fixed}"
                modified = True
        
        new_lines.append(line + '\n')
    
    if modified:
        # 백업 생성
        backup_file = '.env.backup'
        with open(backup_file, 'w', encoding='utf-8') as f:
            f.writelines(lines)
        print(f"\n[OK] 백업 파일 생성: {backup_file}")
        
        # 수정된 내용 저장
        with open(env_file, 'w', encoding='utf-8') as f:
            f.writelines(new_lines)
        
        print("[OK] .env 파일이 수정되었습니다!")
        return True
    else:
        print("\n[OK] 수정할 내용이 없습니다. .env 파일이 올바릅니다.")
        return True


if __name__ == "__main__":
    try:
        fix_env_file()
    except Exception as e:
        print(f"\n[ERROR] 오류 발생: {e}")
        import traceback
        traceback.print_exc()
