# GHeSS 문서 AI 솔루션 재설계

## RAGAS 품질 검수 기준안 2026년 12월 14일

- [품질 측정 및 관리 가이드 Word](docs/RAGAS_품질_측정_및_관리_가이드.docx) · [편집 원본](docs/RAGAS_품질_측정_및_관리_가이드.md)
- F·AR·CP·CR 각각의 전체 평균과 주요 질문 유형별 평균에 0.70 이상을 제안한다. 7개 유형 200문항의 골든셋 구성안, 기준 선정 근거와 내부 검증 절차, 지표별 개선 방법 및 검수 양식을 담았다. 내부 실증 전이며 예시 점수는 가상 값이다.
- Word 재생성은 기존 문서 환경에서 `python3 capacity/export_ontology_docx.py --source docs/RAGAS_품질_측정_및_관리_가이드.md`로 실행한다. Noto Sans KR 글꼴과 페이지 나눔을 확인한다.

## 고객 검토용 제안서 2026년 11월 19일

- [온톨로지 구축 기반 및 서비스 확장 제안서 DOCX](docs/온톨로지_기반_업무지식_활용_및_운영_제안서.docx) · [편집 원본](docs/온톨로지_기반_업무지식_활용_및_운영_제안서.md): 고객 검토용 v1.7. G-HeSS의 확정 문서를 온톨로지로 구축·갱신·조회하는 기반을 제안한다. 용어의 정의와 문서 참조로 지식 구조를 설명하며, LLM Wiki → 파일 기반 RDF/SPARQL → Fuseki 또는 Neo4j의 단계별 확장을 제시한다. 고객 아이디어를 수집해 서비스를 구체화하고, 실시간 현황·계획·서로 다른 업무의 데이터를 연결하는 능동적 분석 에이전트로 확장하는 방향을 담았다. 13개 시각 자료를 포함하며 LLM Wiki 조사 내용은 아래 참조 Markdown에만 보관한다. 제안 범위이며 실제 구현·자원 확보·성능 검증 결과를 의미하지 않는다.
- [LLM Wiki 조사 및 온톨로지 적용 검토](docs/LLM_Wiki_조사_및_온톨로지_적용_검토.md): 원안, 공개 구현 3종, 비교 연구의 일차 자료를 검토하고 확인된 기능·추가 설계·사내 적용성 검증 항목을 구분한다.
- 도식 재생성: 기존 Pillow 환경에서 `python3 capacity/build_proposal_visuals.py` 실행. Noto Sans KR 글꼴 경로는 `--font`로 지정할 수 있다. 도식 원본 코드는 위 스크립트, 출력은 `docs/assets/ontology-proposal/`에 있다.
- DOCX 재생성: 기존 문서 의존성 환경에서 `python3 capacity/export_ontology_docx.py --source docs/온톨로지_기반_업무지식_활용_및_운영_제안서.md` 실행. Noto Sans KR 글꼴과 렌더링 결과를 확인한다. 제안된 Neo4j·RDFLib·Fuseki는 문서 작성 의존성이 아니며 이 저장소에 설치하지 않는다.

## 현업 적용과 지속 운영 설계 보완 2026년 11월 16일

- [현업 적용형 온톨로지 운영 설계안 DOCX](docs/현업_적용형_온톨로지_운영_설계안.docx) · [편집 원본](docs/현업_적용형_온톨로지_운영_설계안.md): 업무 질문과 승인 사례, 현업 수정 흐름, 개정 영향 비교, 승인 지식의 배포 구조와 7개월 적용 순서를 구체화한다. 아래 후속 프로젝트 제안의 운영 설계 보완이며, 기존 사업 범위를 확대하지 않는다.
- DOCX 재생성: 기존 문서 의존성 환경에서 `python3 capacity/export_ontology_docx.py` 실행. 한글 글꼴은 Noto Sans KR을 사용하며 다른 환경에서는 설치된 한글 글꼴로 조정 후 레이아웃을 확인한다.

## 후속 프로젝트 제안 (2026-11-06)

- [제출용 PDF 초안](docs/온톨로지_업무지식_플랫폼_제안서_제출초안.pdf) · [도식형 Markdown](docs/온톨로지_업무지식_플랫폼_제안서_제출초안.md): 서비스별 입력·화면 동작·저장 결과, PC·모바일 화면 예시, 내부망 제약, 7개월 일정과 검수 기준을 25장으로 구성했다.

- [온톨로지 기반 현장 업무지식 서비스 구축 제안서](docs/온톨로지_기반_업무지식_활용플랫폼_제안서.md): 개발자 4명·7개월(28인월)의 단독 웹 서비스 제안이다. 기존 정형 결과·RAG·Agent와 G-HeSS를 재사용하며 S1~S5, 관리 콘솔, 내부망 모바일 웹, 자체 작업 이력·결과 요약을 제공한다. 타 업무시스템 커넥터와 네이티브 앱은 범위에서 제외한다. 아래 과거 계획과 구분한다.

2026-09-30 기준. 기존 PDF의 전제를 현재 구현과 사내 제약에 맞춰 갱신한 설계안이다. 원본 PDF는 보존했다.

**최신 용량 산정은 Milvus를 제외하고 파일 첨부·필요 시 DeDRM·파싱/OCR·DOCX/PPTX 초안 생성을 포함한다.** 일일 15,000요청, 피크 5요청/초, 첨부 30%·초안 20%, CPU/모델 이용률 60%, 파일 작업자 1개 장애 여유를 둔 보수적 가정이다. 역할별 **354 vCPU·804GiB**, 플랫폼 예약 포함 호스트 풀 편성 **448 vCPU·1,024GiB 이상**, 신규 논리 저장·독립 백업 합계 **24TiB**, 작업자 임시 SSD 합계 **2,900GiB**를 계획한다. 사내 LLM·임베딩 추론 하드웨어 및 객체 저장소 서버는 CPU/RAM 합계에서 제외한다. 높은 첨부/OCR 사용량을 가정한 검증 시작 예산이며 실측 확정값이 아니다.

- [최신 보수 산정 DOCX](docs/권장_서버_용량_추정.docx) · [보고서 Markdown](docs/권장_서버_용량_추정.md)
- [첨부·문서 생성 산정 입력](capacity/workflow_inputs.json) · [계산 결과 JSON](capacity/workflow_result.json)

- [임베딩 완료 이후: Milvus 프로덕션 마이그레이션·메타데이터 보강·검색 최적화 계획서](docs/Milvus_프로덕션_이관_및_검색_최적화.md)
- [새 설계: 현재 구현, FastAPI 로직, 검색 API 연계, Milvus 운영, 단계별 전환](docs/GHeSS_솔루션_재설계.md)
- [트래픽·리소스 산정 방법과 실측 계획](docs/트래픽_리소스_산정.md)
- [1차 오픈: 09~18시 1,500명 트래픽·서버·레플리카 준비안](docs/1차_오픈_용량_계획.md)
- [시나리오별 계산 결과](docs/산정_결과.md)
- [산정 입력값](capacity/inputs.json)
- [권장 서버 용량 추정 보고서 (DOCX)](docs/권장_서버_용량_추정.docx) · [편집 원본](docs/권장_서버_용량_추정.md)
- [사이드바 가로 텍스트 로고와 브랜드 에셋](brand/g-hess/README.md) · [전체 로고 키트 ZIP](brand/g-hess-logo-kit.zip)

사용자가 확인한 현재 상태는 **DeDRM 완료 문서 약 6.1만 건·95GB**, **WeKnora 파서·청커 포팅**, **이미지 추출 후 PaddleOCRv5**, **2026-09-15 기준 7,585,436개 청크 임베딩 완료**, **기존 Milvus에 별도 샤드 설정 없음**이다. 남은 작업은 **프로덕션 컬렉션 이관, 메타데이터 보강, 샤드·인덱스 및 성능 검증**이다. FastAPI와 사내 GLM-5.3-Flash를 사용하며, 기존 G-HeSS 검색 API 재사용은 검토 중이다. 1차 오픈 예상 이용자는 **09~18시 약 1,500명**으로, 산정에서는 일일 이용자 수로 해석했다.

임베딩 모델은 **BGE-M3**, 현재 유사도 척도는 **COSINE**으로 사용자 확인됐다. BGE-M3의 표준 dense 출력은 1,024차원이다. 실제 컬렉션의 차원·저장 dtype·전처리 설정과 dense 외 출력 보존 여부는 별도 확인한다. [BGE-M3 모델 카드](https://huggingface.co/BAAI/bge-m3).

다음 단계는 원본 서버의 새 컬렉션에서 메타데이터 구조를 정한 뒤 **기존 벡터와 COSINE을 유지해 프로덕션 서버로 이관하고 검증 후 전환**하는 안이다. 기존 벡터의 생성 계약·무결성이 불확실하면 동일 로직 전체 재임베딩을 pilot 비교한다. 샤드 1/2개와 HNSW 등의 비교값은 실험 후보이며, 실제 저장 형식·서버 사양이 확인돼야 확정할 수 있다.

최신 보수 혼합 시나리오는 온라인 **LLM 동시 호출 1,300개·924 RPM·합산 664.4만 TPM**과 첨부·질의 임베딩 **2,167.5만 TPM**을 요구한다. 사내 할당량이 아니라 계획 요구량이다. CPU OCR만 176 vCPU·352GiB이므로 실측 처리량·첨부/OCR 비율에 매우 민감하다. 서버를 늘려도 사내 모델 쿼터가 함께 늘어나지 않는다.

2026-09-29의 [1차 오픈 계획](docs/1차_오픈_용량_계획.md)과 기존 `capacity/inputs.json`·`estimate.py`는 검색·짧은 답변 중심의 과거 비교 기준으로 보존한다. 해당 문서의 API+Milvus 38 vCPU·268GiB 및 모델 쿼터를 최신 첨부·문서 생성 계획과 합산하지 않는다.

계산기는 Python 표준 라이브러리만 사용하며 외부 서비스에 접속하지 않는다.

```bash
python3 capacity/estimate.py --output docs/산정_결과.md
python3 capacity/estimate.py --json
python3 capacity/workflow_estimate.py
python3 capacity/workflow_report.py
python3 -m unittest discover -s capacity -v
```

Word 보고서는 생성된 Markdown에서 내보낸다. `workflow_inputs.json`의 가정을 수정한 뒤 `workflow_report.py`로 Markdown·JSON을 갱신하고, 보고서의 스냅샷 설명·운영 정책도 점검한다. DOCX 내보내기에만 별도 의존성이 필요하다.

```bash
python3 -m pip install -r capacity/requirements-docx.txt
python3 capacity/workflow_report.py
python3 capacity/export_docx.py
```

현재 폴더에는 실제 서비스 구현 코드가 없어, 구현 현황은 사용자 설명을 근거로 기록했다. 실제 모델 성능·Milvus 설정·API 계약을 검증한 운영 확정판은 아니다.

도식형 제출 초안은 `python3 proposal/build_visual_proposal.py`로 SVG·PNG·Markdown·PDF를 함께 재생성한다. Python 3, `rsvg-convert`, `pdfunite` 및 한글 글꼴이 필요하며 글꼴 경로는 `PROPOSAL_FONT_DIR`로 지정할 수 있다.
