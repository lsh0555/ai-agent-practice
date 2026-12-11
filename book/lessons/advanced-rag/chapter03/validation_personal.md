# Chapter 03 - Personal Validation Report

## 1. Environment

- Date: 2026-12-11 16:44:06 KST
- Branch: ch03-rag-integration
- Base commit: 7e3cfd78e103102e805167868afbc4e41204d503
- Python: 3.12.10
- langchain-core: 1.9.0
- langchain-text-splitters: 1.2.0
- pip check: PASS

## 2. Basic Practice

| ID | Result | Status |
|---|---|---|
| S01 | Existing virtual environment reused | PARTIAL |
| S02 | 3 synthetic documents loaded | PASS |
| S03 | PDF 3 pages extracted | PARTIAL |
| S04 | Metadata preserved | PASS |
| S05 | 3 synthetic chunks generated | PASS |
| S06 | Size 10 / overlap 2: 6 chunks | PARTIAL |
| S07 | Fixed window 14 / RCTS 13 chunks | PASS |
| S08 | Synthetic and PDF configurations compared | PARTIAL |
| S09 | Stable IDs and version-specific IDs | PASS |
| S10 | Synthetic embedding dimension 8 | PASS |
| S11 | 3 stored / 2 relevant search results | PARTIAL |
| S12 | 6 documents / 13 chunks / duplicate calls 0 | PASS |
| S13 | Version replacement and revoked filtering | PASS |
| S14 | 4 Documents / query calls 0 to 1 | PASS |
| S15 | 3 Documents / expected order / no score | PASS |
| S16 | Context policies matched expected results | PASS |
| S17 | 4 candidates / 4 context / 1 citation | PASS |
| S18 | Unknown source and invalid output blocked | PASS |
| S19 | All 5 abstention cases matched | PASS |
| S20 | 7 scenarios and 5 evaluation cases matched | PASS |
| S21 | 31 + 15 + 356 tests passed | PASS |

## 3. Extension Practice

| ID | Result | Status |
|---|---|---|
| B1 | pypdf and pypdfium2 compared | PARTIAL |
| B2 | PDF chunk counts: 12, 5, 3 | PARTIAL |
| B3 | Local health and MOCK API verified | PASS |
| B4 | Personal schema / read-only / 3 chunks | PASS |
| B5 | Preview health and MOCK verified; SHA pending | PARTIAL |
| B6 | unchanged A / new C / changed B / removed D | PASS |

## 4. Automated Tests

- ch03_example: 31 passed (0.093s)
- lesson18_lab: 15 passed (0.271s)
- Starter Kit: 356 passed (21.85s)
- Total: 402 passed
- Failures: 0
- Starter Kit regression backend: REST fixture
- Three personal DB test scripts excluded from pytest.

## 5. PDF Comparison

- SHA256: d0b34baa035331385acc5dd6929ce5e0ec5a227505ade3c69f2a37f84b6bd83b
- Pages: 3
- pypdf Hangul ratio: 0.039 / 0.037 / 0.061
- pypdfium2 Hangul ratio: 0.845 / 0.888 / 0.910
- Chunk size 200 / overlap 40: 12 chunks
- Chunk size 500 / overlap 100: 5 chunks
- Chunk size 1000 / overlap 200: 3 chunks
- Full source text comparison: NOT_RUN

## 6. Existing Service Regression

- Local health: PASS
- Local MOCK: PASS
- Preview health: user confirmed
- Preview MOCK: HTTP 200 / prevention / empty sources
- Preview deployment SHA and Ready status: unverified
- Preview URL: https://ai-agent-practice-cjznw0ihv-kant-01.vercel.app
- Personal DB: 3 existing chunks preserved
- External model API calls: 0
- DB writes: 0

## 7. Remaining Verification

- Exact Part 1 requirements: partially unverified
- B1 PDF source comparison: NOT_RUN
- B2 official configuration requirements: unverified
- B5 deployment SHA: unverified
- Semantic grounding: NOT_VERIFIED
- LIVE execution: NOT_RUN
- T1-T3: instructor demonstrations, not executed
- Understanding questions Q1-Q10: NOT_RUN

Existing Chapter 02 implementation preserved.
Chapter 03 examples executed without production integration.
No database reset, migration, or production deployment.
No credentials or raw PDF content included.
