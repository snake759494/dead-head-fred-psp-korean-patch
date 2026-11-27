# 데드 헤드 프레드 ~목 없는 탐정의 악몽~ (PSP) 비공식 한글패치

<p align="center"><img src="docs/images/01_title.png" width="480" alt="타이틀"></p>

PSP 일본판 **デッドヘッドフレッド ~首なし探偵の悪夢~ (Dead Head Fred, ULJS-00136 v1.03)** 비공식 한국어 패치입니다. 이 저장소에는 제작 도구와 기술 문서만 있고, 패치 파일(xdelta)은 [Releases](../../releases)에서 받을 수 있습니다. 게임 원본·일본어 원문·번역 대본은 포함하지 않습니다.

## 적용 방법

1. 아래 해시와 일치하는 **원본 `.iso`** 를 준비합니다. (CSO·CHD 등으로 변환한 이미지에는 적용할 수 없습니다.)
   - PowerShell: `Get-FileHash -Algorithm MD5 -LiteralPath '.\Dead Head Fred - Kubinashi Tantei no Akumu (Japan) (v1.03).iso'`
2. xdeltaUI 같은 도구로 원본 `.iso` 에 `DeadHeadFred_KR_v1.0.xdelta` 를 적용합니다. (Patch = xdelta, Source File = 원본 ISO, Output File = 새 파일명)
   - 명령줄: `xdelta3 -d -s "Dead Head Fred - Kubinashi Tantei no Akumu (Japan) (v1.03).iso" DeadHeadFred_KR_v1.0.xdelta "Dead Head Fred - Kubinashi Tantei no Akumu (Korean).iso"`
3. 만들어진 ISO를 PPSSPP 또는 커스텀 펌웨어(PSP·PS Vita Adrenaline 등)에서 실행합니다.

| 항목 | 값 |
| --- | --- |
| 원본 ISO 크기 | 1,629,650,944 바이트 |
| 원본 ISO MD5 | `1dd862159ff19975b81c6494ee7b9974` |
| 원본 ISO SHA-256 | `7c7608d9de640f67a04117b1d549847ff146b6564213faa18d1b0699211af519` |
| xdelta SHA-256 | `e2da9fa1dfb4e74fd7d80d1f995400208043732c26fb047bb118f5af933d0249` |
| 결과 ISO 크기 | 1,629,650,944 바이트 |
| 결과 ISO MD5 | `966eacf53fe13c56b244e27af9bf91c0` |
| 결과 ISO SHA-256 | `31422fda1c94531515e0134bb2daa3b3f803675c7292d6db93b649c8ff16b2cf` |

## 주의
- 일본판 v1.03(ULJS-00136) 원본 전용입니다.
- 실행 파일(BOOT.BIN)은 건드리지 않고 데이터 파일(DATA.PAK)과 PARAM.SFO 제목만 바꿨습니다. ISO 크기는 원본과 같습니다.
- 원본에서 만든 **상태저장(세이브 스테이트)** 은 불러오지 마세요. 일반 세이브 데이터는 그대로 쓸 수 있습니다.
- xdelta는 2차 압축을 쓰지 않은 형식입니다(약 7.6MB).

## 한글화 내용
- 대사·컷신 자막·메뉴·튜토리얼·미션·수첩·아이템·머리 강화·시스템 메시지 등 **게임 문자열 4,367개(약 9만 8천 자) 전체 직접 번역** (기계 번역 사용하지 않음)
- 전체 문장을 원문과 다시 대조 검수(오역·인물별 말투·용어 통일)
- 게임 글꼴(일본어판 공용 글꼴 1,811자 표)에 한글 1,093자 추가
  - 원본 둥근 고딕·흰 글자+검은 외곽선에 맞춰 나눔스퀘어네오 Regular를 힌팅 적용 원래 크기(14px)로 그려 획을 픽셀에 맞추고 1px 외곽선을 둠
- 그림 글자 한글화 (텍스처 4,426개 중 언어별·UI 텍스처 전수 확인, 일본어가 있던 것은 타이틀 로고뿐)
  - 타이틀 로고 부제 「목 없는 탐정의 악몽」: 원본 8글자의 중심 좌표·곡선·기울기·높이·색을 측정해 같은 자리에 다시 그림
  - 로고 안 작은 가타카나 「데드 / 헤드 / 프레드」: 갈무리7로 원본 계단 배치에 맞춤
- PSP 홈 화면·세이브 데이터에 보이는 게임 제목(PARAM.SFO)을 「데드 헤드 프레드」로 변경

## 그대로 둔 것
- 영어 음성, 영어로 된 스태프 롤 이름·직함, 회사 로고
- 레벨 배경 안의 영어 간판 등 소품 글씨(원판부터 영어)
- 로고의 영어 「Dead Head Fred」

## 검증 범위
PPSSPP에서 타이틀·프로필 선택·삭제 확인·옵션·스태프 롤, 오프닝과 컷신 자막, 튜토리얼 안내, 일시정지 메뉴(수첩·아이템 가방·튜토리얼·조작 설명·옵션·머리 강화·세이브/로드/종료 확인)를 실제로 확인했습니다. 번역문 전체에 대해 미번역(0개), 글꼴에 없는 글자(0개), 화면 폭을 넘는 줄(0개), 줄바꿈·이름/숫자 자리 기호 보존을 기계 검사했습니다. 튜토리얼 이후 중후반 구간, 상점 화면, 실기 PSP는 직접 확인하지 못했습니다. 문제를 발견하면 Issues로 알려 주세요.

## 스크린샷
<p>
<img src="docs/images/02_profile.png" width="400"> <img src="docs/images/03_options.png" width="400">
<img src="docs/images/04_opening.png" width="400"> <img src="docs/images/05_cutscene.png" width="400">
<img src="docs/images/06_intro_subtitle.png" width="400"> <img src="docs/images/07_tutorial.png" width="400">
<img src="docs/images/08_pause.png" width="400"> <img src="docs/images/09_mission_notebook.png" width="400">
</p>

## 문서
- [CHANGELOG.md](CHANGELOG.md) — 변경 기록
- [docs/TECHNICAL.md](docs/TECHNICAL.md) — 파일 형식과 한글화 방법
- [docs/BUILD.md](docs/BUILD.md) — 직접 빌드하는 방법
- [docs/TRANSLATION_GUIDE.md](docs/TRANSLATION_GUIDE.md) — 번역 지침
- [docs/FONT_CREDITS.md](docs/FONT_CREDITS.md) — 글꼴
- [RIGHTS.md](RIGHTS.md) — 권리 및 외부 자료
