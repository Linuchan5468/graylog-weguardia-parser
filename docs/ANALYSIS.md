# Weguardia 분석 및 파싱 설계

## 입력과 설계
Syslog decoder 후 message가 `<장비명> log|<유형>|key=value...`인 형식을 전제로 합니다. 남아 있는 raw syslog header는 추가 처리 필요. header와 마지막 description/message 자유문을 분리하여 본문의 등호/파이프/줄바꿈을 보존합니다. terminal 필드 이후 구조화 필드가 오는 미래 포맷은 별도 검토가 필요합니다.
sip/dip→srcip/dstip, sport/dport→srcport/dstport, protocol→proto, act→action, description→msg. 요청/응답 byte/packet은 sent/received 공통 필드로 매핑합니다.
r_sip/r_dip는 reply 방향 주소로 보존하고 NAT라고 단정하지 않습니다. create_time/end_time은 숫자로 보존하며 관측 timestamp와의 차이를 근거로 시간 보정은 보류했습니다. user 표본은 관리자 웹 세션이므로 admin_audit로 분류하며 다른 사용자 이벤트 일반화는 미검증입니다.
빈 값 미생성, 숫자 0 유지, 잘못된 주소/숫자는 partial 표시. event/event_code의 의미를 과도하게 추론하지 않습니다. message/full_message/timestamp/source 보존. 임시 _wg_* 최종 제거.

## 검증과 한계
기반 r1만 제공하며 새 리비전을 임의 생성하지 않았습니다. 로컬에서 Python 정규식과 필드 값을 검사했습니다. Graylog DSL 컴파일/함수 타입/Simulator/인덱싱은 실행하지 않았습니다.
중요: r1은 to_ip() 객체를 저장합니다. OPNsense/AXGATE에서 확인한 GeoIP 자료형 호환 수정은 Weguardia에 아직 적용·실수신 검증되지 않았습니다. GeoIP가 필요한 경우 독립 시험 후 다음 revision으로 관리하십시오. 배포 추천 매핑 ip와 Pipeline 객체 타입은 다릅니다.
필드 사전은 원본 매핑 중심이며 모든 메타데이터/파생 필드를 포함한 완전한 사전이라고 주장하지 않습니다.
