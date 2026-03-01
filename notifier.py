"""
Telegram 알림 전송 모듈
"""
import os
from typing import List, Dict, Optional
from telegram import Bot
from telegram.error import TelegramError
import asyncio
from dotenv import load_dotenv

load_dotenv()


class TelegramNotifier:
    def __init__(self, bot_token: Optional[str] = None, chat_id: Optional[str] = None):
        bot_token_raw = bot_token or os.getenv('TELEGRAM_BOT_TOKEN')
        chat_id_str = chat_id or os.getenv('TELEGRAM_CHAT_ID')
        
        if not bot_token_raw:
            raise ValueError("TELEGRAM_BOT_TOKEN 환경 변수가 설정되지 않았습니다.")
        if not chat_id_str:
            raise ValueError("TELEGRAM_CHAT_ID 환경 변수가 설정되지 않았습니다.")
        
        # 봇 토큰 정리 (공백 제거, 따옴표 제거)
        self.bot_token = bot_token_raw.strip().strip('"').strip("'")
        
        # 토큰에 공백이 있는지 확인
        if ' ' in self.bot_token:
            # 공백 제거 시도
            token_parts = self.bot_token.split()
            # 콜론을 기준으로 합치기
            fixed_token = ':'.join(part.strip(':') for part in token_parts if part.strip(':'))
            if ':' in fixed_token and fixed_token.count(':') == 1:
                print(f"[WARN] 봇 토큰에서 공백을 제거했습니다")
                print(f"  이전: {self.bot_token[:30]}...")
                print(f"  수정: {fixed_token[:30]}...")
                self.bot_token = fixed_token
            else:
                raise ValueError(
                    f"봇 토큰에 공백이 포함되어 있습니다: '{self.bot_token[:30]}...'\n"
                    f".env 파일에서 공백을 제거하세요:\n"
                    f"TELEGRAM_BOT_TOKEN={self.bot_token.replace(' ', '')}"
                )
        
        # 토큰 형식 검증
        if ':' not in self.bot_token:
            raise ValueError("봇 토큰 형식이 올바르지 않습니다 (콜론(:)이 없음)")
        
        parts = self.bot_token.split(':')
        if len(parts) != 2:
            raise ValueError("봇 토큰 형식이 올바르지 않습니다 (콜론이 여러 개이거나 형식 오류)")
        
        if not parts[0].isdigit():
            raise ValueError("봇 토큰의 첫 부분이 숫자가 아닙니다")
        
        # 채팅 ID를 정수로 변환 (문자열일 수 있음)
        chat_id_clean = chat_id_str.strip().strip('"').strip("'")
        if ' ' in chat_id_clean:
            raise ValueError(
                f"채팅 ID에 공백이 포함되어 있습니다: '{chat_id_clean}'\n"
                f".env 파일에서 공백을 제거하세요"
            )
        
        try:
            self.chat_id = int(chat_id_clean)
        except ValueError:
            raise ValueError(f"TELEGRAM_CHAT_ID가 유효한 숫자가 아닙니다: {chat_id_str}")
        
        self.bot = Bot(token=self.bot_token)
    
    async def test_connection(self) -> bool:
        """봇과 채팅 연결 테스트"""
        import asyncio
        
        try:
            # 타임아웃 설정 (30초)
            # getMe로 봇 정보 확인
            try:
                bot_info = await asyncio.wait_for(
                    self.bot.get_me(),
                    timeout=30.0
                )
                print(f"[OK] 봇 연결 성공: @{bot_info.username}")
            except asyncio.TimeoutError:
                print("[ERROR] 봇 연결 타임아웃 (30초 초과)")
                print("  인터넷 연결 또는 방화벽 설정을 확인하세요")
                return False
            
            # 테스트 메시지 전송으로 채팅 접근 확인
            try:
                await asyncio.wait_for(
                    self.bot.send_message(
                        chat_id=self.chat_id,
                        text="🔔 뉴스 수집 시스템 테스트 메시지입니다."
                    ),
                    timeout=30.0
                )
                print(f"[OK] 채팅 ID {self.chat_id}로 메시지 전송 성공")
            except asyncio.TimeoutError:
                print("[ERROR] 메시지 전송 타임아웃 (30초 초과)")
                return False
            
            return True
        except TelegramError as e:
            error_msg = str(e)
            if "chat not found" in error_msg.lower() or "not found" in error_msg.lower():
                print(f"[ERROR] 채팅을 찾을 수 없습니다!")
                print(f"  채팅 ID: {self.chat_id}")
                print(f"  해결 방법:")
                print(f"  1. Telegram에서 봇을 찾아서 열기")
                print(f"  2. 봇에게 /start 명령어 전송")
                print(f"  3. python get_chat_id.py 실행하여 올바른 채팅 ID 확인")
            elif "unauthorized" in error_msg.lower():
                print(f"[ERROR] 봇 토큰이 유효하지 않습니다!")
                print(f"  BotFather에게서 받은 토큰이 올바른지 확인하세요.")
            else:
                print(f"[ERROR] 연결 테스트 실패: {error_msg}")
            return False
        except Exception as e:
            print(f"[ERROR] 연결 테스트 중 오류: {e}")
            return False
    
    def _format_article(self, article: Dict) -> str:
        """기사를 Telegram 메시지 형식으로 포맷팅"""
        title = article.get('title', '제목 없음')
        url = article.get('url', '')
        source = article.get('source', 'Unknown')
        published_at = article.get('published_at', '')
        
        # 날짜 포맷팅
        date_str = ''
        if published_at:
            try:
                from dateparser import parse
                dt = parse(published_at)
                if dt:
                    date_str = dt.strftime('%Y-%m-%d')
            except:
                date_str = published_at[:10] if len(published_at) >= 10 else published_at
        
        # 특정 키워드 매칭 시 별표 추가
        highlight_keywords = ['광주', '청소년', 'youth', 'student']
        highlight = ''
        title_lower = title.lower()
        for keyword in highlight_keywords:
            if keyword.lower() in title_lower:
                highlight = '⭐ '
                break
        
        message = f"{highlight}[{source}]\n{title}"
        if date_str:
            message += f" ({date_str})"
        if url:
            message += f"\n{url}"
        
        return message
    
    async def send_article_async(self, article: Dict, retry_count: int = 3) -> bool:
        """단일 기사 알림 전송 (비동기, 재시도 포함)"""
        import asyncio
        
        message = self._format_article(article)
        
        for attempt in range(retry_count):
            try:
                await asyncio.wait_for(
                    self.bot.send_message(
                        chat_id=self.chat_id,
                        text=message,
                        disable_web_page_preview=False
                    ),
                    timeout=30.0
                )
                return True
            except asyncio.TimeoutError:
                if attempt < retry_count - 1:
                    wait_time = (attempt + 1) * 2  # 2초, 4초, 6초
                    print(f"[WARN] 전송 타임아웃, {wait_time}초 후 재시도 ({attempt + 1}/{retry_count})")
                    await asyncio.sleep(wait_time)
                    continue
                else:
                    print(f"[ERROR] 전송 실패: 타임아웃 ({retry_count}회 시도)")
                    return False
            except TelegramError as e:
                error_msg = str(e)
                if "chat not found" in error_msg.lower() or "not found" in error_msg.lower():
                    print(f"[ERROR] 채팅을 찾을 수 없습니다 (채팅 ID: {self.chat_id})")
                    print(f"  봇과 대화를 시작했는지 확인하세요: /start")
                elif "unauthorized" in error_msg.lower():
                    print(f"[ERROR] 봇 토큰이 유효하지 않습니다")
                else:
                    print(f"[ERROR] Telegram 전송 오류: {error_msg}")
                return False
    
    def send_article(self, article: Dict) -> bool:
        """단일 기사 알림 전송 (동기 래퍼)"""
        try:
            return asyncio.run(self.send_article_async(article))
        except Exception as e:
            print(f"[ERROR] 알림 전송 오류: {e}")
            return False
    
    def test_connection_sync(self) -> bool:
        """연결 테스트 (동기 래퍼)"""
        try:
            return asyncio.run(self.test_connection())
        except Exception as e:
            print(f"[ERROR] 연결 테스트 오류: {e}")
            return False
    
    async def send_articles_async(self, articles: List[Dict], max_count: int = 10) -> int:
        """여러 기사 알림 전송 (비동기)"""
        import asyncio
        sent_count = 0
        
        for article in articles[:max_count]:
            if await self.send_article_async(article):
                sent_count += 1
                # Rate limiting 방지
                await asyncio.sleep(0.5)
        
        return sent_count
    
    def send_articles(self, articles: List[Dict], max_count: int = 10) -> int:
        """여러 기사 알림 전송 (동기 래퍼)"""
        try:
            return asyncio.run(self.send_articles_async(articles, max_count))
        except RuntimeError as e:
            # 이미 실행 중인 이벤트 루프가 있는 경우
            if "Event loop is closed" in str(e) or "asyncio.run() cannot be called from a running event loop" in str(e):
                # 기존 이벤트 루프 사용 시도
                try:
                    loop = asyncio.get_event_loop()
                    if loop.is_closed():
                        loop = asyncio.new_event_loop()
                        asyncio.set_event_loop(loop)
                    return loop.run_until_complete(self.send_articles_async(articles, max_count))
                except:
                    # 완전히 새로운 이벤트 루프 생성
                    loop = asyncio.new_event_loop()
                    asyncio.set_event_loop(loop)
                    try:
                        return loop.run_until_complete(self.send_articles_async(articles, max_count))
                    finally:
                        loop.close()
            else:
                print(f"[ERROR] 알림 전송 오류: {e}")
                return 0
        except Exception as e:
            print(f"[ERROR] 알림 전송 오류: {e}")
            return 0
    
    async def send_summary_async(self, total_collected: int, new_articles: int, sent_count: int):
        """수집 요약 메시지 전송"""
        try:
            message = f"📰 뉴스 수집 완료\n\n"
            message += f"수집된 기사: {total_collected}개\n"
            message += f"새 기사: {new_articles}개\n"
            message += f"알림 전송: {sent_count}개"
            
            await self.bot.send_message(
                chat_id=self.chat_id,
                text=message
            )
        except TelegramError as e:
            print(f"요약 메시지 전송 오류: {e}")
    
    async def send_all_notifications_async(self, articles: List[Dict], max_count: int = 10,
                                           total_collected: int = 0, new_articles: int = 0) -> int:
        """모든 알림을 한 번에 전송 (기사 + 요약)"""
        import asyncio
        sent_count = await self.send_articles_async(articles, max_count)
        if sent_count > 0:
            await self.send_summary_async(total_collected, new_articles, sent_count)
        return sent_count
    
    def send_all_notifications(self, articles: List[Dict], max_count: int = 10,
                              total_collected: int = 0, new_articles: int = 0) -> int:
        """모든 알림을 한 번에 전송 (동기 래퍼)"""
        try:
            return asyncio.run(self.send_all_notifications_async(articles, max_count, total_collected, new_articles))
        except RuntimeError as e:
            # 이미 실행 중인 이벤트 루프가 있는 경우
            if "Event loop is closed" in str(e) or "asyncio.run() cannot be called from a running event loop" in str(e):
                try:
                    loop = asyncio.get_event_loop()
                    if loop.is_closed():
                        loop = asyncio.new_event_loop()
                        asyncio.set_event_loop(loop)
                    return loop.run_until_complete(self.send_all_notifications_async(articles, max_count, total_collected, new_articles))
                except:
                    # 완전히 새로운 이벤트 루프 생성
                    loop = asyncio.new_event_loop()
                    asyncio.set_event_loop(loop)
                    try:
                        return loop.run_until_complete(self.send_all_notifications_async(articles, max_count, total_collected, new_articles))
                    finally:
                        loop.close()
            else:
                print(f"[ERROR] 알림 전송 오류: {e}")
                return 0
        except Exception as e:
            print(f"[ERROR] 알림 전송 오류: {e}")
            return 0
    
    def send_summary(self, total_collected: int, new_articles: int, sent_count: int):
        """수집 요약 메시지 전송 (동기 래퍼) - 사용하지 않음, send_all_notifications 사용 권장"""
        try:
            asyncio.run(self.send_summary_async(total_collected, new_articles, sent_count))
        except RuntimeError as e:
            # 이미 실행 중인 이벤트 루프가 있는 경우
            if "Event loop is closed" in str(e) or "asyncio.run() cannot be called from a running event loop" in str(e):
                try:
                    loop = asyncio.get_event_loop()
                    if loop.is_closed():
                        loop = asyncio.new_event_loop()
                        asyncio.set_event_loop(loop)
                    loop.run_until_complete(self.send_summary_async(total_collected, new_articles, sent_count))
                except:
                    # 완전히 새로운 이벤트 루프 생성
                    loop = asyncio.new_event_loop()
                    asyncio.set_event_loop(loop)
                    try:
                        loop.run_until_complete(self.send_summary_async(total_collected, new_articles, sent_count))
                    finally:
                        loop.close()
            else:
                print(f"[ERROR] 요약 메시지 전송 오류: {e}")
        except Exception as e:
            print(f"[ERROR] 요약 메시지 전송 오류: {e}")
