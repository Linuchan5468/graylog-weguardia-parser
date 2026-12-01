# 필드 사전

CSV가 기준 자료입니다. 공개본에서 example/sample 값은 제외했습니다.

| source | field | recommended_mapping |
|---|---|---|
| sip | srcip | ip |
| dip | dstip | ip |
| sport | srcport | long |
| dport | dstport | long |
| protocol | proto | long |
| act | action | keyword |
| event | event | keyword |
| event_code | eventcode | keyword |
| session_id | sessionid | keyword |
| rule_num | policyid | keyword |
| uid | userid | keyword |
| user | user | keyword |
| result | result | keyword |
| loglev | severity | long |
| group | weguardia_group | keyword |
| grouplev | weguardia_grouplev | long |
| req_byte | sentbyte | long |
| res_byte | rcvdbyte | long |
| req_packet | sentpkt | long |
| res_packet | rcvdpkt | long |
| delta_time | duration | long |
| create_time | weguardia_create_time | long |
| end_time | weguardia_end_time | long |
| timeout | weguardia_timeout | long |
| module | weguardia_module | keyword |
| device | weguardia_device | keyword |
| subject | subject | keyword |
| r_sip | weguardia_reply_srcip | ip |
| r_dip | weguardia_reply_dstip | ip |
| r_sport | weguardia_reply_srcport | long |
| r_dport | weguardia_reply_dstport | long |
