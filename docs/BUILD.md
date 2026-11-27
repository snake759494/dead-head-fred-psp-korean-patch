# 빌드 방법

필요한 것: Python 3, Pillow, NumPy, SciPy, pycdlib. 에뮬레이터 확인용으로 websocket-client.

1. 저장소 루트에 원본 ISO `Dead Head Fred - Kubinashi Tantei no Akumu (Japan) (v1.03).iso` 를 둡니다.
2. 원문을 뽑습니다. `python tools/extract_text.py` → `translation/source.json` (id·일본어·영어 참고문)
3. 번역 대본을 `translation/out/*.json` (`{"id": "번역문"}`) 과 `translation/fixes.json` 에 둡니다. (대본은 저장소에 포함하지 않습니다.)
4. 저장소 루트에 `NanumSquareNeo-bRg.ttf`, `NanumSquareNeo-eHv.ttf`, `Galmuri7.ttf` 를 둡니다.
5. 빌드합니다. `python tools/build.py` → `Dead Head Fred - Kubinashi Tantei no Akumu (Korean).iso`
6. `python tools/qa.py` 로 번역문 검사를 하고, xdelta를 만듭니다.
   `xdelta3 -e -0 -S none -s "원본.iso" "Korean.iso" DeadHeadFred_KR.xdelta`

`tools/emu.py`·`tools/ppsspp_rpc.py` 는 PPSSPP 디버거(WebSocket)로 에뮬레이터를 조작하고 화면을 캡처하는 도구입니다.
