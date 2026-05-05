"""
scraper.py - UL 사이트 데이터 크롤러

*주의*
본 소스는 포트폴리오 제출용(NDA 준수)으로 작성되었습니다.
실제 API 엔드포인트, 인증 토큰 구조 및 사내 통신 로직은 비공개(demo_mode) 처리되어 있으며, 
포트폴리오 환경에서는 Mock 데이터를 반환합니다.
"""

import os
import time
import hashlib
import logging
import requests
from typing import Optional

logger = logging.getLogger(__name__)

class ULScraper:
    # TODO: 실제 운영 서버 URL은 외부에 노출하지 말 것
    BASE_URL = "https://api.hidden-client-domain.com" if not os.getenv("UL_DEBUG") else "https://iq.ulprospector.com"
    SEARCH_ENDPOINT = "/v1/ul/search"
    
    def __init__(self, api_token: Optional[str] = None, demo_mode: bool = True):
        self.session = requests.Session()
        self.demo_mode = demo_mode
        self.api_token = api_token
        
        # 공통 헤더 셋업
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
            "Accept": "application/json, text/html",
        }
        if self.api_token:
            headers["Authorization"] = f"Bearer {self.api_token}"
            
        self.session.headers.update(headers)
        
        if self.demo_mode:
            logger.info("Demo mode 활성화 - 실제 웹/API 호출을 생략하고 로컬 Mock 객체를 사용합니다.")
        else:
            if not self.api_token:
                logger.warning("API Token이 없습니다. 실제 요청 시 권한 에러가 발생할 수 있습니다.")

    def login(self) -> bool:
        """
        보안 규정(NDA)에 따라 실제 인증 로직(SSO/Token 발급)은 생략됨.
        """
        if self.demo_mode:
            self.is_authenticated = True
            return True
            
        # 원래 코드는 여기서 Auth 서버랑 통신해서 JWT 토큰을 갱신함
        # return auth_manager.refresh_token()
        raise NotImplementedError("프로덕션 로그인 모듈은 포트폴리오에서 제외되었습니다.")

    def search_part(self, category: str, manufacturer: str, model: str) -> str:
        """
        부품 정보를 바탕으로 UL 인증 데이터를 가져옴.
        """
        # 데모 모드: 로컬 Mock 데이터 생성해서 반환
        if self.demo_mode:
            time.sleep(0.2) # API 지연시간 흉내
            return self._get_mock_response(category, manufacturer, model)
            
        # 실제 운영 모드
        url = f"{self.BASE_URL}{self.SEARCH_ENDPOINT}"
        params = {
            'cat': category,
            'mfg': manufacturer,
            'mdl': model
        }
        
        try:
            resp = self.session.get(url, params=params, timeout=10)
            resp.raise_for_status()
            return resp.text
        except requests.RequestException as e:
            logger.error(f"UL 검색 API 호출 실패: {e}")
            return ""

    def fetch_all(self, parts_list: list[dict]) -> list[str]:
        results = []
        for p in parts_list:
            cat = p.get("category", "")
            mfg = p.get("manufacturer", "")
            mdl = p.get("model", "")
            
            logger.info(f"검색 중... [{cat}] {mfg} - {mdl}")
            html = self.search_part(cat, mfg, mdl)
            results.append(html)
        return results

    def _get_mock_response(self, category: str, manufacturer: str, model: str) -> str:
        """
        [Demo 전용] 파서 로직(parser.py) 정상 동작 확인을 위한 가짜 HTML 생성
        """
        seed = f"{category}-{manufacturer}-{model}"
        hash_val = hashlib.md5(seed.encode()).hexdigest()[:8].upper()
        cert_number = f"UL-{hash_val[:4]}-{hash_val[4:]}"

        # 대충 쓸만한 카테고리 매핑
        cat_codes = {
            "COMMUNICATION CARD": "NWGQ", "SEMICONDUCTOR": "QVAX",
            "AIR COOLER": "LNRZ", "POWER SUPPLY": "PSMV"
        }
        ul_cat = cat_codes.get(category, "ZZZZ")
        
        std = "UL 60950-1" if category == "COMMUNICATION CARD" else "UL 94"

        # 실제 파서가 읽어갈 수 있도록 최소한의 DOM 구조 유지
        html = f'''
        <div class="cert-result" data-cert-id="{cert_number}">
            <table class="cert-detail-table">
                <tr><th>Certificate Number</th><td class="cert-number">{cert_number}</td></tr>
                <tr><th>UL Category Code (CCN)</th><td class="ccn-code">{ul_cat}</td></tr>
                <tr><th>Applicant / Manufacturer</th><td class="manufacturer">{manufacturer}</td></tr>
                <tr><th>Model / Series</th><td class="model">{model}</td></tr>
                <tr><th>Product Category</th><td class="category">{category}</td></tr>
                <tr><th>Applicable Standards</th><td class="standards">{std}</td></tr>
                <tr><th>Certification Status</th><td class="status">Active</td></tr>
                <tr><th>Issue Date</th><td class="issue-date">2023-06-15</td></tr>
                <tr><th>File Number</th><td class="file-no">E{hash_val[:6].upper()}</td></tr>
                <tr><th>Voltage Rating</th><td class="voltage">100-240VAC</td></tr>
                <tr><th>Current Rating</th><td class="current">10A Max</td></tr>
            </table>
        </div>
        '''
        return html
