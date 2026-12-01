# Weguardia r1 — Graylog 7.1.9

AXGATE r5와 OPNsense 파서의 공통 필드 이름 및 분리된 Pipeline Content Pack 구조를 참조했습니다.

## 설치

1. `weguardia-graylog-7.1.9-content-pack-r1.json`을 System → Content Packs에 업로드하고 설치합니다.
2. 전용 Weguardia 원본 Stream에 `Weguardia syslog parser r1`을 연결합니다. 다른 장비 Stream이나 All messages에는 연결하지 않습니다.
3. Simulator 및 실제 신규 수신 로그로 fw_v4, vpn, user, network, system, mail을 각각 점검합니다.

Content Pack은 Pipeline과 Rule만 포함합니다. Stream 연결, Input, 인덱스 매핑은 포함하지 않습니다. 기존 저장 로그에 소급 적용되지 않습니다.

## 필드와 보존

- sip/dip → srcip/dstip (IP), sport/dport → srcport/dstport (long)
- protocol → proto (long); 1/6/17/58은 ipproto로 icmp/tcp/udp/icmpv6도 생성
- act → action (원본 accept 등 유지), description → msg
- rule_num → policyid, session_id → sessionid, uid → userid (keyword)
- req/res byte·packet → sentbyte/rcvdbyte/sentpkt/rcvdpkt (요청/응답 방향 기준)
- delta_time → duration (원본 단위 검증 필요)
- event → event, event_code → eventcode; 별도 의미 검증 없이 eventaction/authresult로 추론하지 않음
- user 유형은 현재 샘플이 관리자 웹 세션 이벤트이므로 admin_audit로 분류. 다른 사용자 이벤트는 추가 표본으로 검증 필요
- r_sip/r_dip/r_sport/r_dport → weguardia_reply_*; NAT 필드로 간주하지 않음
- create_time/end_time은 weguardia_create_time/weguardia_end_time 숫자로 보존. 표본의 수신 timestamp와 불일치가 있어 starttime/endtime 변환 및 timestamp 보정은 보류
- message/full_message/timestamp/source는 수정하지 않음
- 메일 본문은 weguardia_mail_body에 별도 보존
- 빈 값은 필드 미생성, 숫자 0은 유지; 잘못된 IP/숫자는 공통 필드로 변환하지 않고 partial 표시
- weguardia_parse_status: 알려진 유형 parsed, 변환 실패 partial, 미지원 유형 unsupported. parsed는 해당 유형을 처리했다는 뜻이며 이벤트별 필수 필드 완전성을 보장하지 않음
- weguardia_category, weguardia_parser_version 유지; _wg_* 임시 필드는 최종 제거

자유 텍스트 description/message를 헤더와 분리하여 본문에 포함된 `=`, `|`, 줄바꿈을 보존합니다. 이 두 항목이 마지막 필드인 첨부 형식을 기준으로 합니다.

전용 Stream에서 입력 형식은 `<장비명> log|<유형>|key=value...`로 제한합니다. Syslog Input에서 전처리한 message 기준입니다. syslog 헤더가 원문에 남아 있는 입력은 추가 조정이 필요합니다.

## 검증 범위

validation_summary.json은 로컬 추출 및 값 검증 결과입니다. Graylog 서버의 Import, DSL 컴파일, 함수 타입 검사, Simulator와 실제 인덱싱은 수행하지 않았습니다. 설치 전 공통 필드의 기존 인덱스 타입을 확인하세요. 기존 프로젝트의 타입과 동일한 필드라도 현재 서버 매핑을 자동 변경하지 않습니다.

field_dictionary.csv는 원본 매핑 필드 목록입니다. 모든 메타데이터와 파생 필드를 포함한 전체 사전은 아닙니다.
