# Graylog WEGUARDIA Parser

WEGUARDIA 로그 구조 분석에서 작성한 독립 파서 프로젝트입니다. 본 저장소는 다른 장비 파서를 함께 설치하는 통합 Pack이 아닙니다.

- 최신 배포: **Content Pack r1**, 101개 규칙 / 단일 Pipeline
- 제작 기준: Graylog 7.1.9. 7.2.2 운영 관련 검증 범위는 문서에서 별도 표기.
- 기존 Input/Stream/Index Set에 연결하며 다른 장비 Stream이나 All messages에 연결하지 않습니다.
- message/full_message 보존, 실패/미지원 로그 상태 표시, 의미 없는 일괄 필드 삭제 방지.

## 자료
- [분석 결과](docs/ANALYSIS.md)
- [필드 사전](docs/FIELD_DICTIONARY.md) / [CSV](docs/field_dictionary.csv)
- [설치와 원복](docs/INSTALL.md)
- [검증 범위](validation/README.md)
- `src/`: 최신 배포본에서 추출한 실제 Rule/Pipeline
- `releases/`: 설치용 최신 JSON과 필요한 기반 리비전
- `authoring/`: 기존 파서 생성 코드. 최신 배포본과의 관계는 authoring/README.md 참조
- `tools/`: 독립 구조 검증, src 재생성 및 ZIP 생성

```bash
python tools/validate.py
python tools/package.py
```

원본 로그와 실데이터 표본은 공개 묶음에서 제외했습니다. 분석 수치와 과거 로컬 검증을 운영 서버 성공률로 해석하지 마십시오. 라이선스는 LICENSE_POLICY.md 참고.

## 2026-12-01 패키지 갱신

로컬 원본과 배포 산출물을 다시 확인했으며 더 높은 파서 리비전은 발견되지 않았습니다. 이번 갱신은 문서·CSV 형식·검증 자료와 ZIP 정리에 한정하며 Content Pack JSON과 리비전은 유지했습니다. [버전 확인 결과](docs/VERSION_AUDIT_20261201.md)를 참고하십시오.
