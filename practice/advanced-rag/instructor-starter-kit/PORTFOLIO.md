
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
