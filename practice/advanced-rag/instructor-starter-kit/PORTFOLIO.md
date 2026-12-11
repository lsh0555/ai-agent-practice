
# My Safety RAG Portfolio

## Chapter 01 — Basic RAG Baseline

- 실습 일자: 2026.12.09
- 프로젝트명: My Safety AI Assistant
- 교육 과정: KANT AX 2기 Advanced RAG

## 1. 서비스 목적 및 대상 사용자

산업안전 관련 공식 문서를 기반으로 사용자의 질문에 답변하고,
검색된 문서의 출처와 페이지를 제공하는 RAG 기반 AI 서비스이다.

### 대상 사용자

- 산업 현장 작업자
- 안전관리 담당자
- 산업안전 관련 정보를 확인하고자 하는 사용자

본 서비스는 교육용 파일럿이며 실제 현장의 안전 판단을 대체하지 않는다.
충분한 근거가 없는 경우 답변을 보류하도록 구성하였다.

## 2. 전체 아키텍처

### 문서 적재 과정

PDF → 문서 파싱 → 청킹 → OpenAI Embedding
→ Supabase PostgreSQL/pgvector → 벡터 저장

### 질문 처리 과정

React → FastAPI → LangGraph
→ Route → Retrieve → Specialist
→ 답변 및 검색 후보 반환

### 관측 및 검증

- LangSmith: 실행 과정 및 입력·출력 추적
- Fixture: 검색, 답변, 근거, 보류 판단 평가
- pytest / unittest: 기능 및 회귀 테스트
- Vercel: Preview 배포 예정

## 3. 기술 스택

| 구분 | 사용 기술 |
|---|---|
| Frontend | React, Vite |
| Backend | Python, FastAPI |
| Database | Supabase, PostgreSQL |
| Vector Database | pgvector |
| DB Connection | psycopg |
| AI Framework | LangChain, LangGraph |
| Embedding | text-embedding-3-small |
| LLM | OpenAI ChatOpenAI |
| PDF Parser | pypdf, pypdfium2 |
| Monitoring | LangSmith |
| Version Control | Git, GitHub |
| Deployment | Vercel |

## 4. 직접 수정한 기능 및 파일

| 파일 | 수정 내용 |
|---|---|
| scripts/personal_db.py | 개인 DB 연결 및 청크 저장 기능 구현 |
| scripts/ingest.py | 개인 DB 기반 문서 적재 방식 개선 |
| api/index.py | 개인 DB 기반 벡터 검색 및 RAG 실행 개선 |
| src.jsx | 서비스 디자인 및 검색 후보 근거 표시 기능 추가 |
| requirements.txt | PostgreSQL 연결 라이브러리 추가 |

### 개인 DB 환경 개선

공용 Supabase 프로젝트에서 다른 사용자의 데이터와
분리된 개인 스키마를 사용하도록 기존 RAG 코드를 개선하였다.

- 개인 DB 계정 및 스키마 기반 연결
- pgvector 테이블 및 검색 함수 구성
- psycopg 기반 청크 저장 및 검색
- 합성 벡터를 활용한 저장 및 검색 검증
- 타인 RAG 테이블 접근 권한 확인
- 기존 CRUD 기능과의 연결 구조 유지

## 5. 실제 PDF 데이터 처리

### 사용 데이터

- 한국산업안전보건공단 안전대 ABC OPS 자료
- 웹용 및 인쇄용 PDF 추출 품질 비교
- 실제 적재 대상: 웹용 PDF 1개
- 문서 식별: SHA-256

### 문서 처리 결과

| 항목 | 결과 |
|---|---|
| 실제 적재 문서 | 1개 |
| 문서 페이지 | 3페이지 |
| 최종 파서 | pypdfium2 |
| Chunk Size | 1000자 |
| Chunk Overlap | 200자 |
| 생성된 청크 | 3개 |
| 임베딩 차원 | 1536 |
| 검색 방식 | Cosine Similarity |
| Top-K 설정 | 4 |
| 데이터 모드 | legacy |
| 저장 결과 | PASS |

pypdf에서 한글 추출 품질 문제가 발생하여
pypdfium2를 이용한 대체 파싱을 수행하였다.

DRY-RUN을 통해 문서 품질과 청킹 결과를 확인한 후
실제 임베딩 및 개인 Supabase 스키마 적재를 진행하였다.

## 6. 실제 RAG 실행 결과

| 검증 항목 | 결과 |
|---|---|
| HTTP 상태 | 200 |
| 실행 모드 | LIVE |
| 질문 분기 | prevention |
| 실제 임베딩 호출 | 1회 |
| 실제 LLM 호출 | 1회 |
| 검색 후보 반환 | 3개 |
| 출처 및 페이지 반환 | 성공 |
| 개인 DB 검색 | 성공 |
| 답변 생성 | 성공 |
| 원문 기반 답변 정확성 | 미검증 |

실제 PDF를 기반으로 벡터 검색과 답변 생성이
정상적으로 연결되는 것을 확인하였다.

단, HTTP 200과 검색 후보 반환만으로
답변의 정확성을 보장할 수 없으므로 원문 대조 평가가 필요하다.

## 7. LangSmith 실행 추적

### 검증 결과

- 개인 API 키 발급 및 연결 설정
- API 서버 리전 불일치로 발생한 HTTP 403 오류 해결
- PROJECT와 AGENT_ID 설정 충돌 해결
- 합성 데이터 기반 테스트 Trace 생성 성공
- MOCK 기반 LangGraph 자동 추적 성공

### 확인한 실행 노드

1. LangGraph
2. route
3. retrieve
4. prevention

각 실행 노드와 입력·출력 정보를 LangSmith에서 확인하였다.

실제 문서 기반 LIVE Trace는 외부 전송 범위 확인 후
추가 검증할 예정이다.

## 8. Fixture 평가 결과

데이터셋: fixture-v1

| 평가 항목 | 결과 |
|---|---|
| 단일 질문 검색 | PASS |
| 복합 질문 검색 | PASS |
| 무관한 질문 답변 보류 | PASS |
| 답변 정확성 | 5/5 |
| 근거 정확성 | 5/5 |
| 답변 보류 판단 | 5/5 |
| 자동 평가 | 5/5 |
| 단위 테스트 | 7/7 |
| 모델 API 호출 | 0회 |

Fixture 평가 결과는 합성 데이터 기반 검증 결과이며
실제 RAG 서비스의 정확도를 의미하지 않는다.

## 9. React UI 개선

### 변경 사항

- 서비스 제목을 My Safety AI Assistant로 변경
- 연한 파란색 배경 적용
- 둥근 모서리 및 여백 적용
- 검색 후보 근거 표시 영역 추가
- 검색 문서의 파일명과 페이지 표시 기능 구현
- 검색 후보가 없는 경우 안내 문구 표시
- 기존 HTTP 상태 및 JSON 출력 유지
- 기존 안전 안내 문구 유지

### 검증 결과

| 항목 | 결과 |
|---|---|
| React 실행 | PASS |
| FastAPI 연결 | PASS |
| MOCK 질문 실행 | PASS |
| 검색 후보 빈 상태 표시 | PASS |
| 기존 JSON 출력 유지 | PASS |
| LIVE 검색 후보 UI | NOT_RUN |
| React Build | PASS |

## 10. 테스트 및 빌드 결과

| 테스트 | 결과 |
|---|---|
| 기존 REST 경로 pytest 회귀 테스트 | 350 passed |
| 개인 DB 합성 데이터 저장 검증 | PASS |
| 개인 DB 실제 RAG 실행 | PASS |
| Fixture 자동 평가 | 5/5 |
| Fixture unittest | 7/7 |
| React Build | PASS |
| Vite 버전 | 6.4.6 |
| 빌드 시간 | 440ms |
| 변환된 모듈 | 23개 |
| 빌드 오류 | 0건 |

기존 pytest 결과는 REST 경로의 회귀 검증이며,
개인 DB 경로 전체에 대한 단위 테스트 결과와 구분한다.

최종 UI 변경 이후의 전체 회귀 테스트는 STEP 11에서 진행한다.

## 11. 배포 상태

- 로컬 FastAPI 실행: 완료
- 로컬 React 실행: 완료
- React 빌드: 완료
- 개인 브랜치 커밋 및 Push: 예정
- Vercel MOCK Preview: 예정
- Preview URL: NOT_RUN

## 12. 문제 해결 경험

### PDF 한글 추출 오류

pypdf에서 한글이 정상적으로 추출되지 않는 문제가 발생하였다.
pypdfium2로 파서를 변경하여 텍스트 추출 문제를 해결하였다.

### 공용 DB 환경 연결 문제

기존 REST 기반 적재 및 검색 방식을 개인 DB 계정과
스키마를 이용하는 psycopg 기반 방식으로 개선하였다.

### LangSmith HTTP 403 오류

API 서버 리전과 실제 계정 리전이 일치하지 않는 문제를
확인하고 ENDPOINT를 변경하여 연결에 성공하였다.

### 검색 후보 UI 미표시 문제

검색 후보 표시 코드가 PDF 등록 컴포넌트에 삽입되어
메인 질문 영역에 표시되지 않는 문제가 발생하였다.

코드 삽입 위치를 메인 질문 응답 영역으로 이동하여 해결하였다.

## 13. 미완료 항목 및 향후 개선 방향

- [ ] 강의 기준 소스 SHA 일치 여부 최종 확인
- [ ] 실제 LIVE 답변과 원본 PDF 비교
- [ ] 실제 LIVE LangSmith Trace 검증
- [ ] 공통 개발셋 기준선 평가
- [ ] LIVE 검색 후보 UI 검증
- [ ] 기존 CRUD 기능 회귀 검증
- [ ] 최종 API 및 회귀 테스트
- [ ] 개인 브랜치 Commit 및 Push
- [ ] Vercel MOCK Preview 배포 확인

다음 Chapter에서는 LangChain 기반 구성 요소에 대한 이해를 높이고
검색 정확도, 프롬프트 구성 및 답변 근거의 신뢰성을 개선하고자 한다.

## 14. 학습 소감

이번 실습을 통해 RAG가 단순히 AI 모델에 질문을 전달하는 것이 아니라,
문서 파싱, 청킹, 임베딩, 벡터 저장, 검색, 답변 생성 및 검증으로
구성된 하나의 시스템이라는 것을 이해하였다.

특히 개인 DB 환경에 맞게 기존 코드를 수정하고,
실제 데이터 적재부터 답변 생성까지 연결하는 경험을 하였다.

또한 LangSmith를 통해 실행 흐름을 확인하면서
AI 서비스에서도 실행 관측과 오류 추적이 중요하다는 것을 학습하였다.



## 15. STEP 11 최종 회귀 검증

| 검증 항목 | 결과 |
|---|---|
| M01 법령 질문 | PASS |
| M02 예방 질문 | PASS |
| M03 빈 질문 차단 | HTTP 422 |
| M04 LIVE 요청 차단 | HTTP 403 |
| pytest REST 경로 회귀 테스트 | 350/350 PASS |
| pytest 실행 시간 | 19.88초 |
| 기존 INSERT 기능 | HTTP 201 PASS |
| React Build | PASS |
| .env Git 제외 확인 | PASS |
| 소스 코드 비밀정보 1차 검사 | PASS |

- 실습 브랜치: day1-ui
- Vercel 배포 모드: MOCK 예정
- Production 배포: 실습 범위 제외
- 실제 LIVE Trace 및 개발셋 평가: 보충 예정



## 16. STEP 12 Vercel Preview 배포 결과

- 브랜치: day1-ui
- 배포 검증 Commit SHA: df4aa24
- 배포 환경: Preview
- 배포 상태: Ready
- 배포 시간: 20초

### Preview 검증 결과

| 검증 항목 | 결과 |
|---|---|
| Vercel Preview 배포 | PASS |
| Health API | PASS |
| MOCK API | HTTP 200 PASS |
| 개인화 UI 반영 | PASS |
| 검색 후보 빈 상태 표시 | PASS |
| 승인 없는 LIVE 요청 차단 | HTTP 403 PASS |
| 임베딩 호출 | 0회 |
| LLM 호출 | 0회 |

### 특이사항

- PowerShell 외부 요청에서 HTTP 401 발생
- Preview의 /docs 접근 시 HTTP 404 발생
- 로그인된 브라우저의 UI에서 API 검증 성공
- LIVE_ENABLED 실제 설정값은 Secret 유형으로 직접 확인 불가
- 기존 Production 배포 유지

### 남은 보충 실습

- 실제 LIVE LangSmith Trace 검증
- 실제 답변과 원문 비교
- 공통 개발셋 기준선 평가
- LIVE 검색 후보 UI 검증
- 강의 기준 SHA 일치 여부 확인


---

# Chapter 02 — LangChain 기초

- 실습 기간: 2026.12.09 ~ 2026.12.11
- 교육 과정: KANT AX 2기 Advanced RAG
- 프로젝트: My Safety AI Assistant
- 작업 브랜치: ch02-lcel-integration

## 1. 학습 목표

- LangChain Message 및 Prompt Template 이해
- Runnable 및 LCEL 파이프라인 구현
- Pydantic 기반 구조화 출력 검증
- 모델 어댑터 및 공통 실행 인터페이스 이해
- invoke, batch, async, stream 비교
- 기존 산업안전 RAG 서비스에 LCEL 적용
- 기존 API 계약 유지 및 회귀 검증

## 2. 실습 환경

| 항목 | 버전 및 결과 |
|---|---|
| Python | 3.12.10 |
| langchain-core | 1.9.0 |
| pydantic | 2.14.4 |
| langchain-openai | 1.8.6 |
| pgvector | 0.8.2 |
| pip check | PASS |

## 3. 기본 실습 결과

| STEP | 실습 내용 | 결과 |
|---|---|---|
| S01 | 환경 확인 | PASS |
| S02 | Message 확인 | PASS |
| S03 | Prompt Template 변수 치환 | PASS |
| S04 | 가상 Chat Model 응답 | PASS |
| S05 | 단계별 입출력 확인 | PASS |
| S06 | LCEL 연결 실행 | PASS |
| S07 | 직접 Python과 LCEL 비교 | PASS |
| S08 | 구조화 출력 | PASS |
| S09 | Pydantic 검증 및 실패 사례 | PASS |
| S10 | 모델 어댑터 교체 | PASS |
| S11 | invoke 및 batch | PASS |
| S12 | async 및 stream | PASS |
| S13 | 자동 테스트 | 23 passed |
| S14 | 수정 전 서비스 회귀 | 기준 결과 확보 |

### 단계별 자료형

dict → ChatPromptValue → AIMessage → TextAccessor

- isinstance(x, str): True
- 합성 실제 수량: 8개
- 합성 필요 수량: 10개
- 무관한 질문: 근거 부족으로 보류
- 직접 Python과 LCEL 결과 일치

### 구조화 출력 검증

| 사례 | 형식 검증 | 내용 일치 |
|---|---|---|
| 정상 답변 | ACCEPTED | True |
| 필수 필드 누락 및 자료형 오류 | REJECTED | 검사하지 않음 |
| 잘못된 수량 99개 | ACCEPTED | False |

형식 검증과 의미 근거 검증은 서로 다른 과정이다.

## 4. 확장 실습 결과

| 구분 | 실습 내용 | 결과 |
|---|---|---|
| B0 | 개인 DB 계정 및 스키마 확인 | 주요 항목 확인 |
| B1 | 근거 포함 LCEL 체인 | PASS |
| B2 | 실제 모델 구조화 출력 | 정식 LIVE HOLD |
| B3 | 실행 방식 측정 | PASS |
| B4 | LangSmith 합성 Trace | 일부 검증 |
| B5 | 기존 RAG LCEL 연동 | 필수 테스트 6개 PASS |
| B6 | 회귀 및 배포 검증 | 진행 중 |

### B0. 개인 Supabase 검증

- 개인 계정 및 스키마 일치 확인
- 기존 청크 3개 확인
- extensions USAGE: True
- extensions CREATE: False
- pgvector 0.8.2
- 임베딩 벡터 차원 1536
- 동일 벡터 거리 0.0
- 기존 데이터 추가, 수정, 삭제 없음
- 첫 SQL 이전 read_only 설정 증거는 추가 확인 필요

### B1. 근거 포함 LCEL

- 정상 답변 및 FALL-01 출처 반환
- 검색 후보에 없는 출처 ID 거부
- 빈 근거일 때 답변 보류
- 합성 실습 모델 API 호출 0회
- DB 쓰기 0회

### B2. 실제 모델 구조화 출력

- 환경변수 사전 검증 PASS
- 별도 실제 모델 구조화 출력 확인 경험 있음
- 개정 교안의 공식 LIVE 검증 및 usage 기록은 미완료
- 추가 승인 호출은 HOLD로 기록

### B3. 실행 방식 비교

합성 모델 지연 50ms, 워밍업 2회, 반복 5회.

| 방식 | 중앙값(ms) | 최솟값(ms) | 최댓값(ms) |
|---|---:|---:|---:|
| invoke x3 | 154.54 | 153.74 | 154.72 |
| batch | 106.72 | 105.87 | 107.99 |
| async x3 | 62.49 | 60.48 | 66.26 |

- stream 첫 조각 중앙값: 52.23ms
- stream 전체 중앙값: 65.55ms
- stream 조각 수: 2개
- 모든 결과 일치 확인

합성 모델 지연 0ms 조건에서도 결과 일치를 확인하였다.

| 방식 | 중앙값(ms) | 최솟값(ms) | 최댓값(ms) |
|---|---:|---:|---:|
| invoke x3 | 1.34 | 1.30 | 1.47 |
| batch | 3.56 | 3.22 | 4.00 |
| async x3 | 3.80 | 3.57 | 4.65 |

- stream 첫 조각 중앙값: 0.63ms
- stream 전체 중앙값: 0.67ms

외부 호출 대기 시간이 있을 때 동시 실행의 이점을 확인하였다.
합성 지연 결과이며 실제 LLM의 성능이나 비용을 의미하지 않는다.

### B4. LangSmith Trace

- 합성 Runnable 추적 실행 확인
- 합성 모델 하위 단계 확인
- prompt 및 parser 하위 단계 전체 확인은 미완료
- 실습 종료 후 추적 환경변수 OFF 확인

## 5. B5 — 기존 RAG에 LCEL 연결

### 변경 전

query → LangGraph → route → retrieve → specialist

### 변경 후

query → route → retrieve → LCEL → 출처 검증 → JSON 응답

LCEL 구성:

RunnableLambda | ChatPromptTemplate | Chat Model | PydanticOutputParser

### 주요 구현 사항

- chains/rag_chain.py 분리
- RagAnswer Pydantic 스키마 적용
- 기존 시스템 프롬프트 유지 및 출력 지시 보완
- 검색 후보에 없는 출처 ID 거부
- 중복 출처 및 본문 인용 불일치 차단
- 기존 LangGraph 질의응답 분기를 일반 Python으로 변경
- 기존 개인 DB 검색 및 REST 검색 유지
- 기존 LIVE 인증, 호출 한도, 시간 제한 유지
- 자동 재시도 0회 유지
- 모델 원본 응답 및 usage 집계 유지
- Documents, Agent, MCP, CRUD 코드 유지

### API 응답 계약

기존 필드 유지:

- mode
- route
- answer
- sources
- usage

추가 필드:

- citation_ids: 실제 답변에 사용한 출처 ID
- abstained: 답변 보류 여부

기존 sources는 검색 후보 목록으로 유지하였다.

### 필수 통합 테스트

| 항목 | 결과 |
|---|---|
| 정상 답변 및 출처 반환 | PASS |
| 검색 후보에 없는 출처 거부 | PASS |
| 빈 근거일 때 모델 호출 차단 | PASS |
| 개인 계정 및 스키마 불일치 조건에서 요청 차단 | PASS |
| LIVE 요청 한도 초과 차단 | PASS |
| 모델 실패 시 재시도 없음 | PASS |

실행 결과: 6 passed in 5.25s

가상 HTTP 응답과 네트워크 차단 환경을 사용하였다.
실제 개인 DB 연결을 통한 신규 LCEL LIVE 검증은 미실행이다.
계정 및 스키마 불일치의 정확한 차단 원인과
실제 답변의 의미 근거 대조는 추가 검증이 필요하다.

## 6. B6 — 최종 회귀 검증

### 자동 테스트

| 항목 | 수정 전 S14 | 수정 후 B6 |
|---|---:|---:|
| 기존 자동 테스트 | 350 | 350 |
| 신규 LCEL 테스트 | 0 | 6 |
| 전체 통과 | 350 | 356 |
| 실패 | 0 | 0 |

- pip check: No broken requirements found.
- 최종 실행 결과: 356 passed in 20.57s
- 기존 REST 회귀 테스트 환경 사용
- 개인 DB 접속용 로컬 스크립트 3개 제외

### 로컬 MOCK 검증

- 서버 실행 포트: 8001
- TestClient Health: PASS
- TestClient regulation: PASS
- TestClient prevention: PASS
- 실제 로컬 HTTP prevention: PASS
- 실제 로컬 HTTP health 및 regulation 출력 증거 추가 확인 필요
- sources: 빈 목록
- citation_ids: 빈 목록
- abstained: True
- embedding_calls: 0
- llm_calls: 0

### Vercel Preview

- 수정 전 Preview Ready 및 UI 확인
- 수정 전 커밋: 7f21cd6
- 수정 전 Health 및 MOCK 두 분기 확인
- 수정 후 Preview 검증: NOT_RUN
- Production 변경 없음

## 7. 문제 해결 기록

### 전체 코드 교체 중 API 경로 누락

- 증상: /api/query HTTP 404
- 원인: 전체 교체 코드 일부 누락
- 해결: 원본 백업 복구 후 검증된 부분 변경 적용
- 결과: 기존 API 경로 복구

### PowerShell 한글 인코딩

- 증상: 한글 깨짐 및 U+FEFF 오류
- 해결: BOM 없는 UTF-8 인코딩 및 유니코드 입력 사용

### 기존 테스트 응답 형식 불일치

- 증상: OutputParserException
- 원인: 기존 가상 모델이 일반 문자열 반환
- 해결: 가상 모델 응답을 구조화 JSON으로 변경

### LangGraph 제거 후 회귀 테스트 오류

- 증상: poc.graph AttributeError
- 해결: 오류 발생 테스트 대상을 route 함수로 변경
- 기존 HTTP 503 및 민감정보 보호 검증 유지

최종 회귀 테스트 실패 0건 확인.

## 8. 제출 및 남은 검증

- 변경 사항 및 비밀정보 검사: 진행 중
- GitHub Commit / Push / PR: NOT_RUN
- 신규 Vercel Preview 확인: NOT_RUN
- 승인된 실제 LCEL RAG 호출: HOLD
- 실제 답변과 원문 의미 대조: NOT_RUN
- LangSmith 하위 단계 전체 확인: 미완료

## 9. 학습 결과

LangChain의 공통 인터페이스를 활용하여 기존 RAG의
답변 생성 과정을 LCEL 기반 체인으로 변경하였다.

기존 서비스의 API 계약과 검색 기능을 유지하면서
구조화 출력 및 출처 검증 기능을 추가하였다.

개별 합성 테스트와 전체 회귀 테스트를 통해
코드 변경으로 인한 오류를 발견하고 해결하였다.

자동 테스트 통과는 정해진 기능 계약의 검증 결과이며,
실제 모델 답변의 정확성이나 운영 환경의 안전성을
보장하는 것은 아니다.
