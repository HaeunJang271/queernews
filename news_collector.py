"""
뉴스 수집 모듈: GDELT API와 RSS 피드에서 뉴스 수집
"""
import requests
import feedparser
from typing import List, Dict, Optional
from datetime import datetime, timedelta
import dateparser
import time


class NewsCollector:
    def __init__(self):
        self.gdelt_base_url = "https://api.gdeltproject.org/api/v2/doc/doc"
        self.user_agent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    
    def collect_from_gdelt(self, query: str, max_results: int = 50) -> List[Dict]:
        """
        GDELT API에서 뉴스 수집
        
        Args:
            query: 검색 쿼리 (예: "LGBTQ OR 퀴어")
            max_results: 최대 결과 수
        
        Returns:
            기사 리스트
        """
        articles = []
        
        try:
            # GDELT API 파라미터
            params = {
                'query': query,
                'mode': 'artlist',
                'maxrecords': max_results,
                'format': 'json',
                'sort': 'date'
            }
            
            response = requests.get(
                self.gdelt_base_url,
                params=params,
                headers={'User-Agent': self.user_agent},
                timeout=30
            )
            
            if response.status_code == 200:
                # 응답이 텍스트인지 확인 (에러 메시지일 수 있음)
                response_text = response.text.strip()
                
                # 에러 메시지 체크
                if response_text.startswith('The specified phrase is too short'):
                    print(f"[WARN] GDELT 쿼리가 너무 짧습니다: {query[:50]}...")
                    print("  (이 쿼리는 건너뜁니다)")
                    return articles
                
                if response_text.startswith('Error') or response_text.startswith('No results'):
                    print(f"[WARN] GDELT API 오류 또는 결과 없음: {response_text[:100]}")
                    return articles
                
                try:
                    data = response.json()
                except ValueError:
                    # JSON 파싱 실패 시 텍스트 응답일 수 있음
                    print(f"[WARN] GDELT API 응답이 JSON 형식이 아닙니다: {response_text[:200]}")
                    return articles
                
                # GDELT API 응답 형식 처리 (여러 형식 지원)
                article_list = []
                if isinstance(data, list):
                    article_list = data
                elif isinstance(data, dict):
                    if 'articles' in data:
                        article_list = data['articles']
                    elif 'results' in data:
                        article_list = data['results']
                    elif 'docs' in data:
                        article_list = data['docs']
                
                for article in article_list:
                    try:
                        # 다양한 필드명 지원
                        title = article.get('title') or article.get('headline') or article.get('snippet', '')[:100]
                        url = article.get('url') or article.get('web_url') or article.get('link', '')
                        source = article.get('source') or article.get('sourcecommonname') or article.get('domain', 'Unknown')
                        published_at = article.get('seendate') or article.get('published') or article.get('datetime', '')
                        summary = article.get('snippet') or article.get('summary') or article.get('description', '')
                        
                        parsed_article = {
                            'title': title,
                            'url': url,
                            'source': source,
                            'published_at': published_at,
                            'summary': summary[:500] if summary else '',  # 요약 길이 제한
                            'matched_query': query
                        }
                        
                        # URL이 있으면 추가
                        if parsed_article['url'] and parsed_article['title']:
                            articles.append(parsed_article)
                    except Exception as e:
                        print(f"Error parsing article: {e}")
                        continue
            else:
                print(f"GDELT API 오류: HTTP {response.status_code}")
                if response.text:
                    print(f"응답 내용: {response.text[:200]}")
            
            # Rate limiting 방지
            time.sleep(1)
            
        except Exception as e:
            print(f"Error collecting from GDELT: {e}")
        
        return articles
    
    def collect_from_rss(self, feed_url: str, max_results: int = 20) -> List[Dict]:
        """
        RSS 피드에서 뉴스 수집
        
        Args:
            feed_url: RSS 피드 URL
            max_results: 최대 결과 수
        
        Returns:
            기사 리스트
        """
        articles = []
        
        try:
            feed = feedparser.parse(feed_url)
            
            for entry in feed.entries[:max_results]:
                try:
                    # 날짜 파싱
                    published_at = None
                    if hasattr(entry, 'published'):
                        parsed_date = dateparser.parse(entry.published)
                        if parsed_date:
                            published_at = parsed_date.isoformat()
                    elif hasattr(entry, 'updated'):
                        parsed_date = dateparser.parse(entry.updated)
                        if parsed_date:
                            published_at = parsed_date.isoformat()
                    
                    article = {
                        'title': entry.get('title', ''),
                        'url': entry.get('link', ''),
                        'source': feed.feed.get('title', 'Unknown'),
                        'published_at': published_at,
                        'summary': entry.get('summary', '') or entry.get('description', ''),
                        'matched_query': f'RSS:{feed_url}'
                    }
                    
                    if article['url']:
                        articles.append(article)
                        
                except Exception as e:
                    print(f"Error parsing RSS entry: {e}")
                    continue
                    
        except Exception as e:
            print(f"Error collecting from RSS {feed_url}: {e}")
        
        return articles
    
    def collect_all(self, gdelt_queries: List[str], rss_feeds: List[str], 
                   max_per_source: int = 20, filter_queer: bool = True) -> List[Dict]:
        """
        모든 소스에서 뉴스 수집
        
        Args:
            gdelt_queries: GDELT 검색 쿼리 리스트
            rss_feeds: RSS 피드 URL 리스트
            max_per_source: 소스당 최대 결과 수
            filter_queer: LGBTQ 관련 기사만 필터링할지 여부
        
        Returns:
            중복 제거되고 필터링된 기사 리스트
        """
        all_articles = []
        seen_urls = set()
        
        # GDELT에서 수집
        for query in gdelt_queries:
            print(f"Collecting from GDELT: {query[:60]}...")
            articles = self.collect_from_gdelt(query, max_per_source)
            for article in articles:
                if article['url'] not in seen_urls:
                    seen_urls.add(article['url'])
                    all_articles.append(article)
        
        # RSS에서 수집
        for feed_url in rss_feeds:
            print(f"Collecting from RSS: {feed_url}")
            articles = self.collect_from_rss(feed_url, max_per_source)
            for article in articles:
                if article['url'] not in seen_urls:
                    seen_urls.add(article['url'])
                    all_articles.append(article)
        
        # LGBTQ 관련 기사만 필터링
        if filter_queer:
            before_count = len(all_articles)
            all_articles = self.filter_queer_related(all_articles)
            after_count = len(all_articles)
            if before_count > after_count:
                print(f"[필터링] {before_count}개 중 {after_count}개가 LGBTQ 관련 기사입니다 ({before_count - after_count}개 제외)")
        
        return all_articles
    
    def filter_queer_related(self, articles: List[Dict]) -> List[Dict]:
        """
        LGBTQ 관련 기사만 필터링
        제목이나 요약에 LGBTQ 관련 키워드가 있는 기사만 반환
        """
        # LGBTQ 관련 키워드 (대소문자 구분 없음)
        queer_keywords = [
            # 영어
            'lgbtq', 'lgbt', 'gay', 'lesbian', 'bisexual', 'transgender', 'trans', 
            'queer', 'pride', 'rainbow', 'coming out', 'same-sex', 'same sex',
            'homosexual', 'homosexuality', 'sexual orientation', 'gender identity',
            'non-binary', 'nonbinary', 'asexual', 'pansexual',
            # 한국어
            '퀴어', '성소수자', '동성애', '동성', '프라이드', '레즈비언', '게이',
            '트랜스젠더', '트랜스', '바이섹슈얼', '성적지향', '성정체성',
            '차별금지', '동성결혼', '동성 커플'
        ]
        
        filtered = []
        for article in articles:
            title = article.get('title', '').lower()
            summary = article.get('summary', '').lower()
            text = f"{title} {summary}"
            
            # 키워드 매칭 확인
            is_queer_related = any(keyword.lower() in text for keyword in queer_keywords)
            
            if is_queer_related:
                filtered.append(article)
            else:
                # 디버깅용 (선택적)
                # print(f"[필터링됨] {article.get('title', '')[:50]}...")
                pass
        
        return filtered


# 퀴어 뉴스 관련 쿼리 정의
# GDELT API는 최소 길이 제한이 있고 한글 검색이 제한적이므로 영어 중심으로 작성
# 더 구체적인 키워드로 오탐 줄이기
QUEER_QUERIES = [
    # 정책/인권 (더 구체적으로)
    '("LGBTQ rights" OR "LGBT rights" OR "gay rights" OR "lesbian rights" OR "transgender rights" OR "queer rights") AND (discrimination OR "anti-discrimination" OR policy OR legislation OR "human rights" OR equality OR "marriage equality")',
    
    # 커뮤니티/행사 (Pride 관련만)
    '("Pride parade" OR "Pride festival" OR "Pride march" OR "gay pride" OR "LGBTQ pride" OR "Pride Month") AND (festival OR parade OR celebration OR event OR march OR month)',
    
    # 청소년/교육 (더 구체적으로)
    '("LGBTQ youth" OR "gay youth" OR "lesbian youth" OR "transgender student" OR "LGBTQ student") AND (youth OR student OR school OR education OR teenager OR "coming out")',
    
    # 트랜스젠더 관련
    '("transgender" OR "trans rights" OR "gender identity" OR "transition") AND (rights OR discrimination OR policy OR healthcare OR "bathroom bill")',
    
    # 한국 관련 (더 구체적으로)
    '("LGBTQ" OR "gay rights" OR "LGBT rights" OR "queer") AND ("South Korea" OR "Korean" OR Seoul) AND (rights OR discrimination OR policy OR news)',
]

# 기본 RSS 피드 (한국어 퀴어 뉴스 관련 - 사용자가 추가 가능)
DEFAULT_RSS_FEEDS = [
    # 예시: 실제 RSS 피드 URL을 여기에 추가
    # "https://example.com/rss/queer-news",
]
