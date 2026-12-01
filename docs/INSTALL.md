# 설치·검증·원복

1. 기존 Pipeline/규칙/Stream 연결과 Processor 설정을 백업합니다.
2. releases/weguardia-content-pack-r1.json을 System > Content Packs에서 Upload/Install합니다.
3. 서버 컴파일 오류 확인 후 src/pipeline.txt와 설치 Pipeline을 대조합니다.
4. 해당 장비 전용 Stream에서 이전 parser 연결을 해제하고 신규 Pipeline 하나만 연결합니다. Input/Stream/Index Set/매핑은 자동 생성·변경하지 않습니다.
5. Stream 판정에 필요한 Message Filter Chain / Stream Rule Processor가 Pipeline보다 먼저 실행되게 합니다. 다른 Pipeline 의존성도 점검합니다.
6. 신규 실제 Input 메시지로 유형별 정상/부분/미지원, 필드 값/타입, 원문 보존, processing/indexing errors를 확인합니다. Simulator는 별도 Resolver 실행 검증을 대체하지 않습니다.
7. 원복은 신규 연결 해제 후 기존 Pipeline 재연결입니다. 기존 Pack을 먼저 Uninstall하지 마십시오.

r1의 GeoIP 연계는 미검증입니다. 별도 테스트 전 다른 장비 수정본과 동일하게 동작한다고 가정하지 마십시오.
