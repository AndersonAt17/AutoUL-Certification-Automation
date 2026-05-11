# AutoUL — Automated UL Certification Data Scraper & Excel Report Generator

> **English Summary**: AutoUL is an **Engineering Process Automation (RPA)** solution designed to automate the collection of UL (Underwriters Laboratories) certification data. It replaces the manual search-and-copy workflow by programmatically accessing member-only web portals, extracting specific safety standards using RegEx, and auto-populating complex Excel templates without losing pre-existing formulas.

## 🚀 Key Highlights
* **Web Scraping & Authentication**: Automated secure session handling and data extraction from member-only portals using Python.
* **Regex-based Data Parsing**: Implemented sophisticated Regular Expressions to clean and select specific certification fields from unstructured HTML/JSON data.
* **Excel Workflow Automation**: Leveraged `openpyxl` to inject data into professional-grade Excel report formats, preserving existing business logic and styles.
* **Efficiency Boost**: Significantly reduced manual labor hours for safety specification documentation for industrial electrical components.

## 🛠 Tech Stack
* **Language**: Python 3.11+
* **Libraries**: Requests, BeautifulSoup4, Openpyxl, Pandas, RegEx
* **Format**: Automated CSV-to-XLSX Pipeline

---


# AutoUL — UL 인증 데이터 자동 수집 및 엑셀 자동화 솔루션

## 개요

AutoUL은 전기·전자 부품의 UL(Underwriters Laboratories) 인증 업무를 자동화하는 솔루션입니다. 기존에는 담당자가 UL 웹사이트에 직접 로그인하여 부품별 인증 정보를 수작업으로 검색·복사·붙여넣기하는 방식으로 안전규격집을 작성했습니다. AutoUL은 이 전 과정을 자동화하여, 회원전용 웹페이지에서 필요한 데이터를 정규식으로 검색·선별·수집하고, 기존 엑셀 서식에 자동으로 채워넣는 엔지니어링 자동화 도구입니다.

## Problem

의뢰 고객사는 공장이나 시설공사에 필요한 전기·전자 부품 및 재료에 대한 안전규격집을 외주로 작성하는 업체입니다. 업무 특성상 매우 높은 빈도로 UL 규격을 직접 조사하고, 표로 채우고, 규격집을 작성해야 합니다. 이 반복 작업의 자동화 필요성을 느끼고 본인(유정호)에게 개발을 의뢰하였습니다.

## Solution

1. **데이터 수집**: UL.com 회원전용 페이지에서 로그인 후, 부품 카테고리·제조사·모델명 등을 기반으로 필요한 인증 데이터를 자동 검색합니다.
2. **데이터 정제**: 수집된 HTML/JSON 데이터에서 정규식을 활용하여 필요한 필드(인증번호, 규격, 제조사, 모델명, 등급 등)를 추출합니다.
3. **엑셀 자동화**: `openpyxl` 라이브러리를 활용하여 기존 엑셀 서식(고객사 양식)에 데이터를 자동으로 채워넣습니다. CSV 중간 변환을 통해 수식과 함수가 손실되지 않도록 처리합니다.
4. **실행 파일 배포**: 의뢰사는 배포를 원하지 않았으므로 단순히 실행파일을 만들어서 전달하는 것으로 납품을 완료하였습니다.

## 디렉토리 구조

```
01_AutoUL/
├── README.md
├── requirements.txt
├── src/
│   ├── main.py              # 메인 실행 스크립트
│   ├── scraper.py           # UL 웹페이지 데이터 수집 모듈
│   ├── parser.py            # 데이터 파싱 및 정제 모듈
│   └── excel_writer.py      # 엑셀 자동 작성 모듈
├── data/
│   ├── input/
│   │   └── sample_parts_list.csv    # 샘플 부품 목록
│   └── output/
│       └── (자동 생성되는 결과 엑셀)
└── docs/
    └── architecture.md      # 시스템 아키텍처 설명
```

## Tech Stack

- **Python 3.11+**
- `requests` / `beautifulsoup4` — 웹 스크래핑
- `openpyxl` — 엑셀 읽기/쓰기
- `re` — 정규식 기반 데이터 파싱
- `pandas` — 데이터 정제

## 실행 방법

```bash
pip install -r requirements.txt
python src/main.py --input data/input/sample_parts_list.csv --output data/output/result.xlsx
```

## 참고

본 프로젝트는 의뢰인의 동의 하에 포트폴리오 목적으로 코드를 재현한 것입니다. 실제 UL.com 로그인 및 크롤링은 계정 정보가 필요하므로, 본 저장소에서는 샘플 HTML 응답을 기반으로 파싱 및 엑셀 자동화 파이프라인을 시연합니다.
