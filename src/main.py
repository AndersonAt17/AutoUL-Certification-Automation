"""
main.py - AutoUL 자동화 스크립트 메인 

Usage:
  python src/main.py --input data/input/sample_parts_list.csv --demo
"""

import argparse
import pandas as pd
import sys
import os
import logging

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from scraper import ULScraper
from parser import ULParser
from excel_writer import ExcelWriter

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%H:%M:%S"
)
logger = logging.getLogger("AutoUL")

def main():
    parser = argparse.ArgumentParser(description="AutoUL 엑셀 자동화 툴")
    parser.add_argument("-i", "--input", default="data/input/sample_parts_list.csv", help="입력 CSV 경로")
    parser.add_argument("-o", "--output", default="data/output/result.xlsx", help="출력 엑셀 경로")
    parser.add_argument("-t", "--template", default=None, help="기존 서식 파일")
    parser.add_argument("--demo", action="store_true", help="API 연동 없이 로컬 모의 데이터(Mock)로 실행")
    
    args = parser.parse_args()

    # --demo 플래그가 없더라도 환경변수로 데모 모드 강제 적용 가능 (포트폴리오용)
    is_demo = args.demo or os.getenv("AUTO_UL_DEMO_MODE", "1") == "1"
    
    print("=" * 50)
    print(" AutoUL 인증 데이터 자동화 스크립트")
    print("=" * 50)
    
    if is_demo:
        logger.warning("[Notice] 본 코드는 포트폴리오 공개용 버전입니다.")
        logger.warning("[Notice] NDA(비밀유지협약)에 따라 실제 대상 사이트 통신은 차단되며 Mock 객체로 구동됩니다.")

    # 1. 파일 읽기
    logger.info(f"입력 파일 로드: {args.input}")
    try:
        df = pd.read_csv(args.input)
        parts_list = df.to_dict("records")
    except Exception as e:
        logger.error(f"CSV 읽기 에러: {e}")
        sys.exit(1)

    # 2. 데이터 크롤링 / API 요청
    api_token = os.getenv("UL_API_TOKEN", "")
    scraper = ULScraper(api_token=api_token, demo_mode=is_demo)
    
    html_responses = scraper.fetch_all(parts_list)
    logger.info(f"총 {len(html_responses)}건 페이지 데이터 확보")

    # 3. 파싱
    ul_parser = ULParser()
    records = ul_parser.parse_batch(html_responses, parts_list)
    
    # 잠깐 몇개만 출력해서 확인
    for rec in records[:2]:
        logger.info(f" -> 파싱 완료: {rec.get('model')} | {rec.get('cert_number')}")

    # 4. 엑셀 쓰기
    logger.info("엑셀 파일 작성 시작...")
    writer = ExcelWriter(template_path=args.template)
    writer.create_template()
    writer.write_records(records)
    writer.save(args.output)

    logger.info(f"작업 완료! 결과 파일: {args.output}")

if __name__ == "__main__":
    main()
