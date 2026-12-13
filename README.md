# ECSL 에너지변환시스템연구실 홈페이지

인천대학교 전기공학과 에너지변환시스템연구실(ECSL) 홈페이지입니다. GitHub Pages로 서비스합니다.

## 내용 수정 — 구글 스프레드시트

자주 바뀌는 내용은 공유 스프레드시트 **ECSL 연구실 홈페이지 입력**에서 고칩니다.
홈페이지는 방문자가 열 때마다 시트를 읽어 오므로, 저장하고 몇 분 뒤 새로고침하면 반영됩니다.
시트를 읽지 못하면 페이지에 들어 있는 기본 내용이 보입니다.

탭 이름 앞부분이 홈페이지 메뉴입니다. 맨 앞의 **사용 안내** 탭에 같은 설명이 있습니다.

| 탭 | 반영되는 곳 |
|---|---|
| Home_기본정보 | 첫 화면 연구실 이름·영문 이름·슬로건·소개 문구, 비전 문장, 연구실 소개, 상단 로고 |
| Home_메인사진 | 첫 화면 배경 사진(5초마다 페이드) |
| Home_연구실비전 | Home > Lab Vision의 단계 카드 |
| Team_교수 | Team 교수 이름·직위·연락처·사진 |
| Team_교수약력 | Team 교수 약력 |
| Team_구성원 | Team 재학생 카드와 졸업생 표 |
| Research_연구분야 | Home·Research의 연구 분야 카드(제목·설명·키워드·그림) |
| Research_응용분야 | Research 응용 분야 목록 |
| Research_연구그림 | Research 아래쪽 그림 모음 |
| Research_연구과제 | Research 연구과제 표 |
| Research_기술이전 | Research 기술이전 목록 |
| Achievements_요약 | Achievements 맨 위 숫자(비워 두면 논문·특허 탭에서 자동 계산) |
| Achievements_논문 | Achievements 논문 목록 |
| Achievements_특허 | Achievements 특허 목록 |
| Achievements_수상 | Team·Achievements 수상 목록 |
| News_소식 | 홈(최신 3건), News |
| News_앨범 | News 사진 앨범 |
| Contact_연락처 | Contact 페이지와 모든 페이지 바닥글의 주소·전화·이메일·지도 |

목록 탭의 **게시** 칸에 N을 넣으면 그 행은 숨겨지고, **순서** 칸이 있으면 숫자 순으로 보입니다.
(선택) Achievements_Scholar 탭을 IMPORTXML로 만들면 Google Scholar 논문이 Scholar 표시와 함께 추가됩니다.

사진은 구글 드라이브에 올리고 **링크가 있는 모든 사용자 · 뷰어**로 공유한 뒤 그 링크를 사진 링크 칸에 넣습니다.
시트의 공유 설정은 **링크가 있는 모든 사용자 · 뷰어**를 유지해야 하고, 탭 이름과 1행 제목은 바꾸지 않습니다.

## 고정 내용과 디자인

연구실 소개, 연구 분야 설명, 교수 약력, 메뉴는 `tools/content.py`에 있습니다. 고친 뒤 실행합니다.

```
python3 tools/build.py
```

`tools/fallback.json`은 시트를 읽지 못할 때 보이는 기본 목록입니다.
