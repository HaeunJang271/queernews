"""
뉴스 기사 저장 및 중복 제거를 위한 데이터베이스 모듈
"""
import sqlite3
import hashlib
from datetime import datetime
from typing import Optional, List, Dict
import json


class NewsDatabase:
    def __init__(self, db_path: str = "news.db"):
        self.db_path = db_path
        self._init_db()
    
    def _init_db(self):
        """데이터베이스 테이블 초기화"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS articles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                url TEXT UNIQUE NOT NULL,
                source TEXT NOT NULL,
                published_at TEXT,
                fetched_at TEXT NOT NULL,
                summary TEXT,
                tags TEXT,
                matched_query TEXT,
                content_hash TEXT,
                is_notified INTEGER DEFAULT 0
            )
        """)
        
        # 인덱스 생성 (빠른 검색을 위해)
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_url ON articles(url)
        """)
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_published_at ON articles(published_at)
        """)
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_fetched_at ON articles(fetched_at)
        """)
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_content_hash ON articles(content_hash)
        """)
        
        conn.commit()
        conn.close()
    
    def _generate_content_hash(self, title: str, source: str, published_at: Optional[str]) -> str:
        """기사 고유 해시 생성 (중복 체크용)"""
        content = f"{title}|{source}|{published_at or ''}"
        return hashlib.md5(content.encode('utf-8')).hexdigest()
    
    def article_exists(self, url: str) -> bool:
        """URL로 기사 존재 여부 확인"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT 1 FROM articles WHERE url = ?", (url,))
        exists = cursor.fetchone() is not None
        conn.close()
        return exists
    
    def article_exists_by_hash(self, content_hash: str) -> bool:
        """콘텐츠 해시로 기사 존재 여부 확인 (제목+소스+날짜 기반)"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT 1 FROM articles WHERE content_hash = ?", (content_hash,))
        exists = cursor.fetchone() is not None
        conn.close()
        return exists
    
    def add_article(self, title: str, url: str, source: str, 
                   published_at: Optional[str] = None, summary: Optional[str] = None,
                   tags: Optional[List[str]] = None, matched_query: Optional[str] = None) -> bool:
        """
        새 기사 추가 (중복 체크 포함)
        Returns: True if added, False if already exists
        """
        # URL 중복 체크
        if self.article_exists(url):
            return False
        
        # 콘텐츠 해시 생성 및 중복 체크 (제목+소스+날짜 기반)
        content_hash = self._generate_content_hash(title, source, published_at)
        if self.article_exists_by_hash(content_hash):
            return False
        
        fetched_at = datetime.now().isoformat()
        tags_json = json.dumps(tags) if tags else None
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                INSERT INTO articles 
                (title, url, source, published_at, fetched_at, summary, tags, matched_query, content_hash)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (title, url, source, published_at, fetched_at, summary, tags_json, matched_query, content_hash))
            conn.commit()
            return True
        except sqlite3.IntegrityError:
            # URL 중복
            return False
        finally:
            conn.close()
    
    def get_new_articles(self, since: Optional[datetime] = None, limit: int = 10) -> List[Dict]:
        """
        새 기사 조회 (알림 미전송 기사)
        """
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        query = "SELECT * FROM articles WHERE is_notified = 0"
        params = []
        
        if since:
            query += " AND fetched_at > ?"
            params.append(since.isoformat())
        
        query += " ORDER BY fetched_at DESC LIMIT ?"
        params.append(limit)
        
        cursor.execute(query, params)
        rows = cursor.fetchall()
        
        articles = []
        for row in rows:
            article = dict(row)
            if article['tags']:
                article['tags'] = json.loads(article['tags'])
            articles.append(article)
        
        conn.close()
        return articles
    
    def mark_as_notified(self, article_id: int):
        """기사를 알림 전송 완료로 표시"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("UPDATE articles SET is_notified = 1 WHERE id = ?", (article_id,))
        conn.commit()
        conn.close()
    
    def get_stats(self) -> Dict:
        """통계 정보 조회"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("SELECT COUNT(*) FROM articles")
        total = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM articles WHERE is_notified = 1")
        notified = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM articles WHERE is_notified = 0")
        pending = cursor.fetchone()[0]
        
        conn.close()
        
        return {
            'total': total,
            'notified': notified,
            'pending': pending
        }
