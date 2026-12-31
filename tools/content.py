# -*- coding: utf-8 -*-
"""Fixed content of the ECSL website. Lists that change often (news, publications, patents, projects,
awards, members, album, home photos) come from the shared Google Sheet; the lists here are only shown
when the sheet cannot be read."""

SITE = dict(
    name='ECSL',
    full='Energy Conversion System Lab',
    ko='에너지변환시스템연구실',
    univ='인천대학교 전기공학과',
    univ_en='Department of Electrical Engineering, Incheon National University',
    slogan='Design & Control',
    en_name='Energy Conversion System Lab',
    tagline='전기기기 기술의 개발 및 연구를 통해 지속가능한 친환경 사회를 선도합니다.',
    phone='032-835-8965',
    email='dwkang@inu.ac.kr',
    address='(22012) 인천광역시 연수구 아카데미로 119 인천대학교 송도캠퍼스 공과대학 9호관 303호',
    hours='평일 09:00 - 17:00',
)

# Google Sheet ID (the code between /d/ and /edit in the sheet address). Empty = built-in lists only.
SHEET_ID = ''   # 시트 주소는 저장소에 적지 않습니다: GitHub Actions 비밀값 SHEET_ID (tools/sync_sheet.py)
# Visitor count in the footer (today / total). Web app of the Apps Script project '홈페이지 방문자 카운터'
# in the Future Mobility Research Institute sheet; counts are kept in its '방문자수' tab. Empty hides the line.
VISITS_URL = 'https://script.google.com/macros/s/AKfycbx3ZthEzVrM2WKEsbFbuOA_D8acsczNWlWNGltBz0-UmN7NcF7SELRd2gDjHccGukvC/exec'

# Header logo (Google Drive file shared "anyone with the link"). crop = logo box inside the picture,
# measured on a 1200 px wide copy: (width, height, left, top, right, bottom).
LOGO = dict(drive_id='10XBe-a36bPo2iY14KIub4fx7rwucFRzf', crop=(1200, 643, 438, 245, 706, 339))

NAV = [('index.html', 'Home'), ('team.html', 'Team'), ('research.html', 'Research'),
       ('achievements.html', 'Achievements'), ('news.html', 'News'), ('contact.html', 'Contact')]

INTRO = ('ECS-Lab은 2016년 개설되어 2025년부터 인천대학교 공과대학 전기공학과에서 전기기기 분야의 다양한 연구를 수행하고 있습니다. '
         '최근 수요가 급격히 늘고 있는 전기기기 분야에서 전문적인 설계 역량과 제어 경험을 갖춘 고급 인력을 양성합니다. '
         '전기기기 기술에 관심이 있는 모든 분들의 방문을 환영합니다.')

# (from, to, note) - the home "vision" list
VISION = [
    ('Goal', '아이디어에서', '최적 설계로', '전기기기를 최적 설계하고 제어 기법까지 함께 개발해 실제 제품에 적용합니다.'),
    ('Approach 1', '단일 물리 해석에서', '다물리 연동 해석으로', '전자기·열·구조를 연동한 정밀 해석으로 신뢰성을 높이는 설계를 합니다.'),
    ('Approach 2', '시뮬레이션에서', '시작품과 시험으로', '전자기장 요소해석을 시작품 제작과 시험으로 검증하고 고장 원인을 분석합니다.'),
    ('Application', '자동차에서', '로봇과 모빌리티로', '전기차 구동, 자동차 전장 액추에이터, 모바일 로봇 구동 시스템에 적용합니다.'),
]

AREAS = [
    dict(key='design', title='전기기기 최적 설계 및 제어', en='Optimal design and control of electric machines',
         text='PMSM, PMa-SynRM, 유도전동기, 축방향 자속 모터, 스페리컬 모터 등 다양한 전기기기를 목적에 맞게 최적 설계하고 센서리스·고장 대응 제어까지 함께 개발합니다.',
         tags=['PMSM · IPMSM', 'PMa-SynRM', 'Axial-flux motor', 'Spherical motor', 'Sensorless control']),
    dict(key='multi', title='물리장 연동 정밀 해석 및 신뢰성 강화 설계', en='Multiphysics analysis and reliability-driven design',
         text='전자기·열·응력을 연동한 해석으로 감자, 와전류 손실, 회전자 응력 같은 신뢰성 문제를 설계 단계에서 예측하고 개선합니다.',
         tags=['Electromagnetic-thermal', 'Demagnetization', 'Rotor stress', 'Hairpin winding', 'Loss analysis']),
    dict(key='fea', title='전자기장 요소해석 기반 신뢰성 정밀 분석', en='FEA-based reliability analysis',
         text='유한요소해석으로 착자 공정, 영구자석 특성, 고장 모드를 분석하고 희토류 저감·재활용 자석을 적용한 설계를 연구합니다.',
         tags=['Finite element analysis', 'Post-assembly magnetization', 'Rare-earth reduction', 'Recycled magnets', 'Fault diagnosis']),
]
APPLICATIONS = ['미래형 모빌리티용 전기추진 구동 시스템', '자동차 전장용 스마트 액추에이터 및 전장 시스템', '모바일 로봇용 액추에이터 및 전기추진 구동 시스템']

PROF = dict(
    name='강동우', name_en='Dong-Woo Kang', photo='prof-kang.jpg', title='인천대학교 전기공학과 부교수 · 연구실 책임교수',
    email='dwkang@inu.ac.kr', phone='032-835-8965',
    cv=[('2027 ~ 2028', '대한전기학회 전기기기 및 에너지변환시스템 부문 학술위원장'),
        ('2027 ~ 2028', '한국자동차공학회 미래자동차통합열관리부문 임원'),
        ('2025 ~ 현재', '인천대학교 전기공학과 부교수'),
        ('2023 ~ 2024', '산업통상자원부 전기차모터 특화단지 R&D 기술위원장'),
        ('2020 ~ 현재', '대구산업경제 혁신성장 거버넌스 워킹그룹 위원'),
        ('2019 ~ 2023', '자율주행전기자동차시스템공학 융합전공 책임교수'),
        ('2018 ~ 현재', '대구 국제 미래자동차 엑스포 (DIFA) 포럼 위원'),
        ('2017 ~ 2019', '한국산업기술평가관리원 소재부품기술개발사업 기술위원회 위원'),
        ('2016 ~ 2018', '대구 신산업선도인력양성사업 협의회 위원'),
        ('2015 ~ 현재', '한국산업기술평가관리원 기술혁신평가단 위원'),
        ('2014 ~ 2025', '계명대학교 전기에너지공학과 부교수'),
        ('2011 ~ 2014', '삼성전자 C&M 사업팀 모터선행개발그룹 / 삼성그룹 미래전략실'),
        ('2007', 'Siemens AG Automation & Drives (High Speed Train Traction Motor / Germany)')],
)

# ---- fallbacks for sheet-managed lists ------------------------------------------------------
AWARDS = [('수상', '2025. 07. 18.', '대한전기학회 하계학술대회 회장상(우수논문상)'),
          ('수상', '2024. 12. 13.', '대한전기학회 하계학술대회 효성중공업 대표이사상(우수논문상)'),
          ('수상', '2023. 12. 08.', '한국동서발전주식회사 사장상(우수논문상)'),
          ('수상', '2023. 11. 22.', '세종도서 학술부문 추천도서 선정'),
          ('수상', '2023. 05. 03.', '대한전기학회 부문회 회장상(논문상)'),
          ('수상', '2022. 12. 27.', '대구시 표창(공로상), 대구시장'),
          ('수상', '2017. 12. 08.', 'KIEE 젊은 연구자상, 대한전기학회'),
          ('수상', '2016. 11. 10.', '한국철도학회 우수논문발표상'),
          ('기술이전', '2021. 01.', '자동차용 스위치드 릴럭턴스 모터 특성 해석 기법'),
          ('기술이전', '2019. 02.', '엔진 쿨링팬용 모터의 센서리스 제어기술'),
          ('기술이전', '2018. 02.', '엔진 쿨링팬용 BLDC 모터 센서리스 FOC 제어 기술'),
          ('기술이전', '2017. 01.', '엔진 쿨링팬용 모터의 센서 에러 보상 제어 기술'),
          ('기술이전', '2015. 12.', '전자제어식 AWD 클러치 제어용 BLDC 모터 제어 소프트웨어 개발')]

NEWS = [('2025-07-18', '대한전기학회 하계학술대회 회장상(우수논문상) 수상', ''),
        ('2025', '강동우 교수, 인천대학교 전기공학과 부임 · 연구실 이전', 'ECS-Lab이 인천대학교 송도캠퍼스 공과대학 9호관 303호로 이전했습니다.'),
        ('2024-12-13', '대한전기학회 하계학술대회 효성중공업 대표이사상(우수논문상) 수상', '')]


# ---- English site (/en/). Sheet "(영문)" columns override these; this is the fallback text. ----
EN = dict(
    tagline='Leading a sustainable, eco-friendly society through research and development of electric machine technology.',
    lead='ECSL brings eco-friendly mobility to life through the design and control of electric machines.',
    intro=('Founded in 2016, ECS-Lab has carried out a wide range of research on electric machines in the Department of Electrical Engineering, '
           'College of Engineering, Incheon National University since 2025. As demand for electric machines grows rapidly, we train engineers with '
           'professional design skills and hands-on control experience. Everyone interested in electric machine technology is welcome to visit.'),
    vision=[('Goal', 'From ideas', 'to optimal design', 'We optimize the design of electric machines, develop their control methods together, and apply them to real products.'),
            ('Approach 1', 'From single-physics analysis', 'to coupled multiphysics analysis', 'Precise coupled electromagnetic, thermal and structural analysis lets us design for higher reliability.'),
            ('Approach 2', 'From simulation', 'to prototypes and testing', 'We verify electromagnetic finite element analysis with prototypes and tests, and analyze the causes of failures.'),
            ('Application', 'From automobiles', 'to robots and mobility', 'Our work is applied to EV traction, automotive electrical actuators and mobile robot drive systems.')],
    prof_title='Associate Professor, Department of Electrical Engineering, Incheon National University · Principal Investigator',
    address='Room 303, Building 9 (College of Engineering), Incheon National University, 119 Academy-ro, Yeonsu-gu, Incheon 22012, Korea',
    hours='Weekdays 09:00 - 17:00',
    join=('We welcome students interested in the design and control of electric machines.',
          "If you would like to join as a master's or Ph.D. student or an undergraduate researcher, please email us with your research interests "
          'and when you plan to start, and we will arrange a meeting.'),
)
