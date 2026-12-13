# -*- coding: utf-8 -*-
"""English text used once to fill the "(영문)" columns of the Google Sheet. After that the sheet is the source."""

NEW_TAGLINE_KO = '전기기기 기술의 개발 및 연구를 통해 지속가능한 친환경 사회를 선도합니다.'

T = {
    # Home_기본정보 values
    NEW_TAGLINE_KO: 'Leading a sustainable, eco-friendly society through research and development of electric machine technology.',
    '전동기 기술의 개발 및 연구를 통해 지속가능한 친환경 사회를 선도합니다.': 'Leading a sustainable, eco-friendly society through research and development of electric machine technology.',
    'ECSL은 전기기기의 설계와 제어로 친환경 모빌리티를 실현합니다.': 'ECSL brings eco-friendly mobility to life through the design and control of electric machines.',
    'ECS-Lab은 2016년 개설되어 2025년부터 인천대학교 공과대학 전기공학과에서 전기기기 분야의 다양한 연구를 수행하고 있습니다. 최근 수요가 급격히 늘고 있는 전기기기 분야에서 전문적인 설계 역량과 제어 경험을 갖춘 고급 인력을 양성합니다. 전기기기 기술에 관심이 있는 모든 분들의 방문을 환영합니다.':
        'Founded in 2016, ECS-Lab has carried out a wide range of research on electric machines in the Department of Electrical Engineering, College of Engineering, Incheon National University since 2025. As demand for electric machines grows rapidly, we train engineers with professional design skills and hands-on control experience. Everyone interested in electric machine technology is welcome to visit.',
    # Home_연구실비전
    '아이디어에서': 'From ideas', '최적 설계로': 'to optimal design',
    '단일 물리 해석에서': 'From single-physics analysis', '다물리 연동 해석으로': 'to coupled multiphysics analysis',
    '시뮬레이션에서': 'From simulation', '시작품과 시험으로': 'to prototypes and testing',
    '자동차에서': 'From automobiles', '로봇과 모빌리티로': 'to robots and mobility',
    '전기기기를 최적 설계하고 제어 기법까지 함께 개발해 실제 제품에 적용합니다.': 'We optimize the design of electric machines, develop their control methods together, and apply them to real products.',
    '전자기·열·구조를 연동한 정밀 해석으로 신뢰성을 높이는 설계를 합니다.': 'Precise coupled electromagnetic, thermal and structural analysis lets us design for higher reliability.',
    '전자기장 요소해석을 시작품 제작과 시험으로 검증하고 고장 원인을 분석합니다.': 'We verify electromagnetic finite element analysis with prototypes and tests, and analyze the causes of failures.',
    '전기차 구동, 자동차 전장 액추에이터, 모바일 로봇 구동 시스템에 적용합니다.': 'Our work is applied to EV traction, automotive electrical actuators and mobile robot drive systems.',
    # Team_교수
    '강동우': 'Dong-Woo Kang',
    '인천대학교 전기공학과 부교수 · 연구실 책임교수': 'Associate Professor, Department of Electrical Engineering, Incheon National University · Principal Investigator',
    # Team_교수약력
    '인천대학교 전기공학과 부교수': 'Associate Professor, Department of Electrical Engineering, Incheon National University',
    '산업통상자원부 전기차모터 특화단지 R&D 기술위원장': 'Chair, R&D Technical Committee, EV Motor Specialized Industrial Complex, Ministry of Trade, Industry and Energy',
    '대구산업경제 혁신성장 거버넌스 워킹그룹 위원': 'Member, Innovative Growth Governance Working Group, Daegu Industry and Economy',
    '자율주행전기자동차시스템공학 융합전공 책임교수': 'Program Director, Interdisciplinary Major in Autonomous Electric Vehicle Systems Engineering',
    '대구 국제 미래자동차 엑스포 (DIFA) 포럼 위원': 'Forum Committee Member, Daegu International Future Auto & Mobility Expo (DIFA)',
    '한국산업기술평가관리원 소재부품기술개발사업 기술위원회 위원': 'Technical Committee Member, Materials and Components Technology Development Program, KEIT',
    '대구 신산업선도인력양성사업 협의회 위원': 'Council Member, Daegu New Industry Leading Workforce Development Program',
    '한국산업기술평가관리원 기술혁신평가단 위원': 'Member, Technology Innovation Evaluation Panel, KEIT',
    '계명대학교 전기에너지공학과 부교수': 'Associate Professor, Department of Electrical Energy Engineering, Keimyung University',
    '삼성전자 C&M 사업팀 모터선행개발그룹 / 삼성그룹 미래전략실': 'Advanced Motor Development Group, C&M Business Team, Samsung Electronics / Corporate Strategy Office, Samsung Group',
    # Team_구성원
    '전동기 설계': 'Motor design', '전동기 제어': 'Motor control', '전기공학': 'Electrical engineering',
    '주식회사 킴': 'KIM Co., Ltd.', '영신정공': 'Youngshin Precision', '한온시스템': 'Hanon Systems', '평화발레오': 'Pyeong Hwa Valeo',
    '경창산업': 'Kyung Chang Industrial', '현대자동차': 'Hyundai Motor Company', '대영전자': 'Daeyoung Electronics', '성림첨단산업': 'Star Group Industrial',
    # Research_연구분야
    'PMSM, PMa-SynRM, 유도전동기, 축방향 자속 모터, 스페리컬 모터 등 다양한 전기기기를 목적에 맞게 최적 설계하고 센서리스·고장 대응 제어까지 함께 개발합니다.':
        'We optimize the design of PMSMs, PMa-SynRMs, induction motors, axial-flux motors, spherical motors and other machines for each purpose, and develop sensorless and fault-tolerant control along with them.',
    '전자기·열·응력을 연동한 해석으로 감자, 와전류 손실, 회전자 응력 같은 신뢰성 문제를 설계 단계에서 예측하고 개선합니다.':
        'Coupled electromagnetic, thermal and stress analysis lets us predict and fix reliability issues such as demagnetization, eddy-current loss and rotor stress at the design stage.',
    '유한요소해석으로 착자 공정, 영구자석 특성, 고장 모드를 분석하고 희토류 저감·재활용 자석을 적용한 설계를 연구합니다.':
        'Using finite element analysis, we study magnetization processes, permanent magnet properties and failure modes, and develop designs with reduced rare-earth and recycled magnets.',
    # Research_응용분야
    '미래형 모빌리티용 전기추진 구동 시스템': 'Electric propulsion drive systems for future mobility',
    '자동차 전장용 스마트 액추에이터 및 전장 시스템': 'Smart actuators and electrical systems for automobiles',
    '모바일 로봇용 액추에이터 및 전기추진 구동 시스템': 'Actuators and electric propulsion drive systems for mobile robots',
    # Research_연구과제
    '48V 기반 중대형 특수·산업 모빌리티용 좌·우 독립 조향 3-in-1(모터-인버터-액추에이터) 통합 구동모듈 기술개발': '48 V 3-in-1 (motor-inverter-actuator) integrated drive module with independent left/right steering for medium and large special and industrial mobility',
    '400V 고효율 어시스트 구동장치 통합형 100kW급 2-in-1 시스템(유도전동기, 인버터) 개발': '100 kW-class 400 V high-efficiency 2-in-1 assist drive system (induction motor and inverter)',
    '폐품회수 희토자석 분말합성기술에 의한 산소농도 1,200ppm 이하 구동모터용 희토자석 기술 개발': 'Rare-earth magnets for traction motors with oxygen content below 1,200 ppm, made by powder synthesis from recycled magnets',
    '복합에너지 시스템(MES) 및 지역에너지커뮤니티(LEC)의 설계 및 운영': 'Design and operation of multi-energy systems (MES) and local energy communities (LEC)',
    '희토류 영구자석 사용량 저감을 위한 PMa-SynRM기반 전기구동모듈 기술 개발': 'PMa-SynRM-based electric drive module for reducing rare-earth permanent magnet use',
    '탄화수소계열 냉매기반 중앙집중형 열관리 시스템용 800v급 고효율 전동 압축기 기술 개발': '800 V-class high-efficiency electric compressor for centralized thermal management systems using hydrocarbon refrigerants',
    '전기추진 차도선 및 이동식 전원공급 시스템 개발': 'Electric propulsion car ferry and mobile power supply system',
    '전력기반차 e-DS (e-Drive System) 핵심부품산업 육성': 'Fostering the core component industry for electric-powered vehicle e-Drive Systems (e-DS)',
    '저가형 영구자석을 적용한 70kW급 전기차용 핵심 기술 개발': 'Core technology for 70 kW-class EV motors using low-cost permanent magnets',
    '차세대 자율주행 로봇 구동용 90도 조향각 제어 가능한 신개념 스페리컬 트랙션 전동기 핵심 기술 개발': 'Novel spherical traction motor with 90-degree steering control for next-generation autonomous robots',
    '미래형자동차산업 혁신대학사업': 'Innovation University Program for the Future Vehicle Industry',
    '연료전지(수소전기자동차)냉각을 위한 스마트밸브 구동용 모터 및 드라이브 시스템 개발': 'Motor and drive system for smart valves cooling fuel cells in hydrogen electric vehicles',
    '안정제어 가능한 12kgf급(4Nm)이상 자동변속기용 변속 제어 전자식 액추에이터 개발': 'Stably controlled electronic shift actuator (12 kgf / 4 Nm or more) for automatic transmissions',
    '저속전기차용 적층된 영구자석 개발 및 이를 이용한 스포크-매입형 영구자석 동기전동기 개발': 'Laminated permanent magnets and a spoke-type interior PM synchronous motor for low-speed EVs',
    '입계 확산 자석 기능 개선을 통한 플러그인 하이브리드 자동차용 트랙션 모터 기술 연구': 'Traction motors for plug-in hybrid vehicles with improved grain-boundary-diffused magnets',
    '오토미션용 Magnet Free 구동모듈 일체형 엑츄에이터 시스템 개발': 'Magnet-free actuator system with integrated drive module for automatic transmissions',
    '준중형급 전기자동차 공조용 전동식 컴프레셔 구동 시스템 개발': 'Electric compressor drive system for air conditioning in compact EVs',
    '자동차 연비 효율 향상을 위한 2.4kW급 기계식 토크 컨버터 일체형 모터제너레이터 시스템 개발': '2.4 kW-class motor-generator integrated with a mechanical torque converter for better fuel efficiency',
    '자율주행 차량용 비상발전 시스템 개발': 'Emergency power generation system for autonomous vehicles',
    '상용차용 엔진쿨링팬 모터시스템 개발': 'Engine cooling fan motor system for commercial vehicles',
    '휴머노이드 비젼 시스템 구동용 ±20˚ 틸팅구동 모터 핵심 기술 개발': '±20° tilting motor for humanoid vision systems',
    '자동차 엔진쿨링 시스템용 고출력, 고응답 전동기 시스템 개발': 'High-power, fast-response motor system for automotive engine cooling',
    '전자제어식 AWD 클러치 제어용 BLDC 모터 제어 소프트웨어 개발': 'BLDC motor control software for electronically controlled AWD clutches',
    '모터권선 가변기술을 이용한 정격대비 180% 가변속 BLDC 모터시스템 개발': 'BLDC motor system with 180% variable speed range using winding-switching technology',
    '중소기업기술정보진흥원': 'TIPA', '한국산업기술기획평가원': 'KEIT', '한국에너지기술평가원': 'KETEP', '한국산업기술평가관리원': 'KEIT',
    '해양수산과학기술진흥원': 'KIMST', '한국산업기술진흥원': 'KIAT', '한국연구재단': 'National Research Foundation of Korea',
    '대구광역시': 'Daegu Metropolitan City', '연구개발특구진흥재단': 'INNOPOLIS Foundation', '한국전자정보통신산업진흥회': 'KEA', '중소벤처기업부': 'Ministry of SMEs and Startups',
    # Research_기술이전
    '자동차용 스위치드 릴럭턴스 모터 특성 해석 기법': 'Characteristic analysis method for automotive switched reluctance motors',
    '엔진 쿨링팬용 모터의 센서리스 제어기술': 'Sensorless control of engine cooling fan motors',
    '엔진 쿨링팬용 BLDC 모터 센서리스 FOC 제어 기술': 'Sensorless FOC of BLDC motors for engine cooling fans',
    '엔진 쿨링팬용 모터의 센서 에러 보상 제어 기술': 'Sensor error compensation control for engine cooling fan motors',
    # Achievements_수상
    '대한전기학회 하계학술대회 회장상(우수논문상)': "Best Paper Award (President's Award), KIEE Summer Conference",
    '대한전기학회 하계학술대회 효성중공업 대표이사상(우수논문상)': 'Best Paper Award (Hyosung Heavy Industries CEO Award), KIEE Summer Conference',
    '한국동서발전주식회사 사장상(우수논문상)': 'Best Paper Award (CEO Award), Korea East-West Power',
    '세종도서 학술부문 추천도서 선정': 'Sejong Book Selection, Academic Category',
    '대한전기학회 부문회 회장상(논문상)': 'Paper Award (Division President Award), KIEE',
    '대구시 표창(공로상), 대구시장': 'Commendation for Distinguished Service, Mayor of Daegu',
    'KIEE 젊은 연구자상, 대한전기학회': 'KIEE Young Researcher Award, Korean Institute of Electrical Engineers',
    '한국철도학회 우수논문발표상': 'Excellent Paper Presentation Award, Korean Society for Railway',
    # Achievements_특허
    '영구자석 부분 자화 특성을 고려한 착자 시스템 및 그 이용 방법': 'Magnetizing system considering partial magnetization of permanent magnets, and method of using the same',
    '회전자 엔드링을 사용하지 않는 다축제어가 가능한 구형 전동기 설계 기술': 'Design of a multi-axis controllable spherical motor without rotor end rings',
    '회전자 앤드링을 사용하지 않는 다축제어가 가능한 구형 전동기 설계 기술': 'Design of a multi-axis controllable spherical motor without rotor end rings',
    '이중 헤어핀 권선 구조를 갖는 트랙션 모터 및 그 제작 방법': 'Traction motor with double hairpin winding and manufacturing method thereof',
    '자석 고온 감자 특성 예측을 위한 분석 기법': 'Analysis method for predicting high-temperature demagnetization of magnets',
    '다축제어 구형 전동기의 틸팅 토크 향상 및 조향 안정성 확대를 위한 설계 기술': 'Design for higher tilting torque and steering stability of multi-axis spherical motors',
    '스테이터 시프팅을 이용한 전동기 장치 및 그 제어 방법': 'Motor device using stator shifting and control method thereof',
    '고정자 비대칭 Shoe를 이용한 전동기 설계 기술': 'Motor design using asymmetric stator shoes',
    'BLDC 모터에서의 홀 센서 고장 보상회로 장치 및 그 방법': 'Hall sensor fault compensation circuit for BLDC motors and method thereof',
    'PM-ASSIST 구조를 이용한 계자권선형 모터 제너레이터 및 그 제작 방법': 'Wound-field motor-generator with PM-assist structure and manufacturing method thereof',
    'PM-ASSIST 구조를 이용한 최적 자석 배치의 회전자를 구비하는 계자권선형 모터 제너레이터 및 그 제작': 'Wound-field motor-generator with PM-assisted rotor of optimal magnet arrangement and manufacturing thereof',
    'ISG 시스템용 계자권선형 모터발전기의 효율 향상을 위한 보조 영구자석을 구비하는 회전자 구조': 'Rotor with auxiliary permanent magnets for a more efficient wound-field motor-generator in ISG systems',
    '전동기의 위치 검출용 회전자 구조': 'Rotor structure for motor position detection',
    '할바흐 실린더 구조를 이용한 자기 프레스 장치 및 그 제어 방법': 'Magnetic press using a Halbach cylinder and control method thereof',
    '위상천이 회로를 이용한 고장난 홀센서 신호 발생 장치 및 그 방법': 'Device and method for generating a failed Hall sensor signal using a phase-shift circuit',
    '자율주행 차량 긴급제동을 위한 ISG 체계 비상발전 시스템 및 그 제어 방법': 'ISG-based emergency power system for emergency braking of autonomous vehicles and control method thereof',
    'BLDC 전동기의 홀 센서 오류 시 효율적으로 고장 난 홀 센서의 검출을 위한 방법': 'Method for efficiently detecting a failed Hall sensor in BLDC motors',
    # News_소식
    'ECS-Lab이 인천대학교 송도캠퍼스 공과대학 9호관 303호로 이전했습니다.': 'ECS-Lab has moved to Room 303, Building 9, College of Engineering, Songdo Campus, Incheon National University.',
    # News_앨범
    'ECCE 2025 필라델피아': 'ECCE 2025, Philadelphia', '2025 대한전기학회 하계학술대회 부산': '2025 KIEE Summer Conference, Busan', '2025 스승의 날': "Teachers' Day 2025",
    '2025 MMM-Intermag 뉴올리언스': '2025 MMM-Intermag, New Orleans', '2024 대한전기학회 하계학술대회 제주': '2024 KIEE Summer Conference, Jeju', 'ICM 2024 볼로냐': 'ICM 2024, Bologna',
    '2024 스승의날': "Teachers' Day 2024", '2024 봄나들이': 'Spring outing 2024', '2023 LG Magne e-Powertrain 인천 방문': 'Visit to LG Magna e-Powertrain, Incheon (2023)',
    '2023 대한전기학회 하계학술대회 용평': '2023 KIEE Summer Conference, Yongpyong', '2023 대한전기학회 춘계학술대회 제주': '2023 KIEE Spring Conference, Jeju', 'CWIEME 2023 베를린': 'CWIEME 2023, Berlin',
    '2022 한국자기학회 추계학술대회 부산': '2022 Korean Magnetics Society Fall Conference, Busan', '2022 한국자기학회 춘계학술대회 제주': '2022 Korean Magnetics Society Spring Conference, Jeju',
    '2021 크리스마스 기념': 'Christmas 2021', '2021 봄나들이': 'Spring outing 2021', '2020 계명산학연구 우수교수상': 'Keimyung Industry-Academia Research Excellence Award 2020',
    '2019 루키 자동차 경진대회': '2019 Rookie Car Competition', '2019 하계 대한 전기학회': '2019 KIEE Summer Conference', '2019 스승의날': "Teachers' Day 2019", '2019 INTERMAG': 'INTERMAG 2019',
    '2018 하계 대한전기학회': '2018 KIEE Summer Conference', '2018 루키 경진대회': '2018 Rookie Competition', '2018 우수교수상': 'Excellent Professor Award 2018', '2018봄나들이': 'Spring outing 2018',
    # Contact_연락처
    '(22012) 인천광역시 연수구 아카데미로 119 인천대학교 송도캠퍼스 공과대학 9호관 303호': 'Room 303, Building 9 (College of Engineering), Incheon National University, 119 Academy-ro, Yeonsu-gu, Incheon 22012, Korea',
    '평일 09:00 - 17:00': 'Weekdays 09:00 - 17:00',
    '전기기기 설계와 제어에 관심 있는 학생을 기다립니다.': 'We welcome students interested in the design and control of electric machines.',
    '석사·박사 과정 진학이나 학부연구생 참여를 원하는 학생은 이메일로 연락해 주세요. 연구 분야와 진학 시기를 함께 적어 주시면 상담 일정을 잡아 드립니다.':
        "If you would like to join as a master's or Ph.D. student or an undergraduate researcher, please email us with your research interests and when you plan to start, and we will arrange a meeting.",
}

# which tabs get which English columns: {tab: [(korean column, english column)]}
EN_COLS = {
    'Home_기본정보': [('내용', '내용(영문)')],
    'Home_연구실비전': [('시작', '시작(영문)'), ('목표', '목표(영문)'), ('설명', '설명(영문)')],
    'Team_교수': [('내용', '내용(영문)')],
    'Team_교수약력': [('내용', '내용(영문)')],
    'Team_구성원': [('연구 분야', '연구 분야(영문)'), ('진로', '진로(영문)')],
    'Research_연구분야': [('설명', '설명(영문)')],
    'Research_응용분야': [('내용', '내용(영문)')],
    'Research_연구과제': [('지원기관', '지원기관(영문)'), ('과제명', '과제명(영문)')],
    'Research_기술이전': [('내용', '내용(영문)')],
    'Achievements_수상': [('내용', '내용(영문)')],
    'Achievements_특허': [('명칭', '명칭(영문)')],
    'News_소식': [('요약', '요약(영문)')],
    'News_앨범': [('제목', '제목(영문)')],
    'Contact_연락처': [('내용', '내용(영문)')],
}
