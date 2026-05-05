"""
parser.py — UL 인증 데이터 파싱 및 정제 모듈

수집된 HTML 응답에서 정규식과 BeautifulSoup을 활용하여
필요한 인증 필드를 추출하고 정제합니다.
"""

import re
from bs4 import BeautifulSoup
from typing import Optional
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ULParser:
    """UL 인증 HTML 응답 파서"""

    # 추출 대상 필드 정의
    FIELD_MAP = {
        "cert_number": ".cert-number",
        "ccn_code": ".ccn-code",
        "manufacturer": ".manufacturer",
        "model": ".model",
        "category": ".category",
        "standards": ".standards",
        "status": ".status",
        "issue_date": ".issue-date",
        "file_number": ".file-no",
        "voltage": ".voltage",
        "current": ".current",
    }

    # 한글 필드명 매핑 (엑셀 헤더용)
    FIELD_NAMES_KR = {
        "cert_number": "인증번호",
        "ccn_code": "UL 카테고리코드(CCN)",
        "manufacturer": "제조사",
        "model": "모델/시리즈",
        "category": "제품 카테고리",
        "standards": "적용 규격",
        "status": "인증 상태",
        "issue_date": "발급일",
        "file_number": "파일번호",
        "voltage": "정격전압",
        "current": "정격전류",
    }

    def __init__(self):
        self.parsed_records = []

    def parse_single(self, html: str, part_id: Optional[int] = None) -> dict:
        """
        단일 HTML 응답에서 인증 정보를 추출합니다.

        Args:
            html: UL 검색 결과 HTML 문자열
            part_id: 부품 식별 번호

        Returns:
            추출된 인증 정보 딕셔너리
        """
        soup = BeautifulSoup(html, "html.parser")
        record = {"part_id": part_id}

        for field_key, css_selector in self.FIELD_MAP.items():
            element = soup.select_one(css_selector)
            if element:
                raw_text = element.get_text(strip=True)
                record[field_key] = self._clean_text(raw_text, field_key)
            else:
                record[field_key] = ""
                logger.warning(
                    f"Part {part_id}: 필드 '{field_key}' 를 찾을 수 없습니다."
                )

        self.parsed_records.append(record)
        return record

    def parse_batch(self, html_list: list[str], parts_list: list[dict]) -> list[dict]:
        """
        다수의 HTML 응답을 일괄 파싱합니다.

        Args:
            html_list: HTML 응답 문자열 리스트
            parts_list: 원본 부품 목록 (part_id 참조용)

        Returns:
            파싱된 레코드 리스트
        """
        self.parsed_records = []
        for i, html in enumerate(html_list):
            part_id = parts_list[i].get("part_id", i + 1) if i < len(parts_list) else i + 1
            self.parse_single(html, part_id=part_id)
        logger.info(f"총 {len(self.parsed_records)}건 파싱 완료")
        return self.parsed_records

    def _clean_text(self, text: str, field_key: str) -> str:
        """
        필드별 텍스트 정제 로직

        - 불필요한 공백/개행 제거
        - 인증번호 형식 검증
        - 날짜 형식 통일
        """
        # 기본 정제: 다중 공백 → 단일 공백
        text = re.sub(r"\s+", " ", text).strip()

        # 인증번호 형식 검증 (UL-XXXX-XXXX)
        if field_key == "cert_number":
            pattern = r"UL-[A-Z0-9]{4}-[A-Z0-9]{4}"
            match = re.search(pattern, text)
            if match:
                return match.group()
            else:
                logger.warning(f"비표준 인증번호 형식: {text}")
                return text

        # 날짜 형식 통일 (YYYY-MM-DD)
        if field_key == "issue_date":
            date_patterns = [
                (r"(\d{4})-(\d{2})-(\d{2})", r"\1-\2-\3"),
                (r"(\d{2})/(\d{2})/(\d{4})", r"\3-\1-\2"),
                (r"(\d{4})\.(\d{2})\.(\d{2})", r"\1-\2-\3"),
            ]
            for pattern, replacement in date_patterns:
                if re.match(pattern, text):
                    return re.sub(pattern, replacement, text)

        # 전압/전류 단위 정규화
        if field_key in ("voltage", "current"):
            text = text.replace("  ", " ").replace("，", ",")

        return text

    def get_records(self) -> list[dict]:
        """파싱된 전체 레코드를 반환합니다."""
        return self.parsed_records

    def get_field_names_kr(self) -> dict:
        """한글 필드명 매핑을 반환합니다."""
        return self.FIELD_NAMES_KR
