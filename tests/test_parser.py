import pytest
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))

from parser import ULParser

def test_parse_single_valid_html():
    """정상적인 HTML 응답에서 파싱이 잘 되는지 검증"""
    parser = ULParser()
    mock_html = """
    <html>
        <body>
            <div class="cert-number">UL-1234-ABCD</div>
            <div class="manufacturer">Test Corp   Inc.</div>
            <div class="issue-date">12/31/2023</div>
        </body>
    </html>
    """
    
    record = parser.parse_single(mock_html, part_id=1)
    
    assert record["cert_number"] == "UL-1234-ABCD"
    assert record["manufacturer"] == "Test Corp Inc."  # 다중 공백이 단일 공백으로 정제되어야 함
    assert record["issue_date"] == "2023-12-31"        # 날짜 포맷팅 변경 검증 (MM/DD/YYYY -> YYYY-MM-DD)
    assert record["model"] == ""                       # 누락된 필드는 빈 문자열 처리

def test_clean_text_date_format():
    """날짜 포맷 정규식 변환 검증"""
    parser = ULParser()
    
    # 1. YYYY-MM-DD
    assert parser._clean_text("2024-05-04", "issue_date") == "2024-05-04"
    # 2. MM/DD/YYYY
    assert parser._clean_text("05/04/2024", "issue_date") == "2024-05-04"
    # 3. YYYY.MM.DD
    assert parser._clean_text("2024.05.04", "issue_date") == "2024-05-04"

def test_clean_text_cert_number():
    """인증번호 정규식 포맷 검증"""
    parser = ULParser()
    
    # 정상 인증 번호
    assert parser._clean_text("인증번호: UL-A1B2-C3D4 입니다.", "cert_number") == "UL-A1B2-C3D4"
    
    # 비정상 포맷 (경고를 띄우고 원본 텍스트 반환)
    assert parser._clean_text("UL-123-ABC", "cert_number") == "UL-123-ABC"
