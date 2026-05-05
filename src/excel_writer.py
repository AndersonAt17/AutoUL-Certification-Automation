"""
excel_writer.py — 엑셀 자동 작성 모듈

파싱된 UL 인증 데이터를 고객사 엑셀 서식에 자동으로 채워넣습니다.
openpyxl을 사용하여 기존 서식의 수식과 함수가 손실되지 않도록 처리합니다.

핵심 로직:
1. 기존 엑셀 서식을 CSV로 변환하지 않고 openpyxl로 직접 읽기
2. 템플릿 모드를 활용하여 서식(스타일, 수식) 보존
3. 지정된 셀 위치에 데이터를 채워넣기
4. 원본 서식을 유지한 채 결과 파일 저장
"""

import openpyxl
from openpyxl.styles import Font, Alignment, Border, Side, PatternFill
from openpyxl.utils import get_column_letter
from typing import Optional
import logging
import os

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ExcelWriter:
    """UL 인증 데이터 엑셀 자동 작성기"""

    # 엑셀 컬럼 매핑 (고객사 서식 기준)
    COLUMN_MAP = {
        "A": "part_id",
        "B": "category",
        "C": "manufacturer",
        "D": "model",
        "E": "cert_number",
        "F": "ccn_code",
        "G": "standards",
        "H": "status",
        "I": "issue_date",
        "J": "file_number",
        "K": "voltage",
        "L": "current",
    }

    # 헤더 한글명
    HEADERS = {
        "A": "No.",
        "B": "제품 카테고리",
        "C": "제조사",
        "D": "모델/시리즈",
        "E": "인증번호",
        "F": "CCN 코드",
        "G": "적용 규격",
        "H": "인증 상태",
        "I": "발급일",
        "J": "파일번호",
        "K": "정격전압",
        "L": "정격전류",
    }

    def __init__(self, template_path: Optional[str] = None):
        """
        Args:
            template_path: 기존 엑셀 서식 파일 경로 (없으면 새로 생성)
        """
        if template_path and os.path.exists(template_path):
            self.wb = openpyxl.load_workbook(template_path)
            logger.info(f"기존 서식 로드: {template_path}")
        else:
            self.wb = openpyxl.Workbook()
            logger.info("새 워크북 생성")

    def create_template(self, sheet_name: str = "UL Certification") -> None:
        """고객사 서식 기반 엑셀 템플릿을 생성합니다."""
        if sheet_name in self.wb.sheetnames:
            ws = self.wb[sheet_name]
        else:
            ws = self.wb.active
            ws.title = sheet_name

        # 스타일 정의
        header_font = Font(name="맑은 고딕", size=11, bold=True, color="FFFFFF")
        header_fill = PatternFill(start_color="2F5496", end_color="2F5496", fill_type="solid")
        header_alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        thin_border = Border(
            left=Side(style="thin"),
            right=Side(style="thin"),
            top=Side(style="thin"),
            bottom=Side(style="thin"),
        )

        # 타이틀 행
        ws.merge_cells("A1:L1")
        title_cell = ws["A1"]
        title_cell.value = "UL 인증 부품 목록 (안전규격집)"
        title_cell.font = Font(name="맑은 고딕", size=16, bold=True, color="2F5496")
        title_cell.alignment = Alignment(horizontal="center", vertical="center")
        ws.row_dimensions[1].height = 40

        # 부제목 행
        ws.merge_cells("A2:L2")
        subtitle_cell = ws["A2"]
        subtitle_cell.value = "AutoUL 자동 생성 문서"
        subtitle_cell.font = Font(name="맑은 고딕", size=10, italic=True, color="808080")
        subtitle_cell.alignment = Alignment(horizontal="center", vertical="center")
        ws.row_dimensions[2].height = 25

        # 헤더 행 (3행)
        for col_letter, header_text in self.HEADERS.items():
            cell = ws[f"{col_letter}3"]
            cell.value = header_text
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = header_alignment
            cell.border = thin_border

        ws.row_dimensions[3].height = 30

        # 열 너비 설정
        col_widths = {
            "A": 6, "B": 20, "C": 15, "D": 18, "E": 18,
            "F": 12, "G": 25, "H": 12, "I": 14, "J": 15,
            "K": 20, "L": 15,
        }
        for col, width in col_widths.items():
            ws.column_dimensions[col].width = width

        logger.info("엑셀 템플릿 생성 완료")

    def write_records(
        self,
        records: list[dict],
        sheet_name: str = "UL Certification",
        start_row: int = 4,
    ) -> int:
        """
        파싱된 레코드를 엑셀에 기록합니다.

        Args:
            records: 파싱된 인증 데이터 레코드 리스트
            sheet_name: 대상 시트명
            start_row: 데이터 시작 행 번호

        Returns:
            기록된 레코드 수
        """
        ws = self.wb[sheet_name]

        # 데이터 스타일
        data_font = Font(name="맑은 고딕", size=10)
        data_alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        thin_border = Border(
            left=Side(style="thin"),
            right=Side(style="thin"),
            top=Side(style="thin"),
            bottom=Side(style="thin"),
        )

        # 상태별 색상
        status_colors = {
            "Active": PatternFill(start_color="C6EFCE", end_color="C6EFCE", fill_type="solid"),
            "Expired": PatternFill(start_color="FFC7CE", end_color="FFC7CE", fill_type="solid"),
            "Pending": PatternFill(start_color="FFEB9C", end_color="FFEB9C", fill_type="solid"),
        }

        written = 0
        for i, record in enumerate(records):
            row = start_row + i
            for col_letter, field_key in self.COLUMN_MAP.items():
                cell = ws[f"{col_letter}{row}"]
                cell.value = record.get(field_key, "")
                cell.font = data_font
                cell.alignment = data_alignment
                cell.border = thin_border

                # 인증 상태 셀에 조건부 색상 적용
                if field_key == "status":
                    status = record.get("status", "")
                    if status in status_colors:
                        cell.fill = status_colors[status]

            ws.row_dimensions[row].height = 25
            written += 1

        # 요약 행 추가
        summary_row = start_row + len(records) + 1
        ws.merge_cells(f"A{summary_row}:D{summary_row}")
        summary_cell = ws[f"A{summary_row}"]
        summary_cell.value = f"총 {written}건 조회 완료"
        summary_cell.font = Font(name="맑은 고딕", size=10, bold=True, color="2F5496")
        summary_cell.alignment = Alignment(horizontal="right", vertical="center")

        # 건수 수식 (동적)
        ws[f"E{summary_row}"].value = f'=COUNTA(E{start_row}:E{start_row + len(records) - 1})'
        ws[f"E{summary_row}"].font = Font(name="맑은 고딕", size=10, bold=True)

        logger.info(f"총 {written}건 엑셀 기록 완료")
        return written

    def save(self, output_path: str) -> None:
        """결과 엑셀 파일을 저장합니다."""
        os.makedirs(os.path.dirname(output_path) if os.path.dirname(output_path) else ".", exist_ok=True)
        self.wb.save(output_path)
        logger.info(f"엑셀 파일 저장: {output_path}")
