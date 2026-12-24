# 빌드 방법

글꼴 파일과 원본 ROM은 저장소에 없으므로 아래처럼 준비합니다.

## 준비
- Python 3.11 이상, Pillow
- 원본 `Nobunaga no Yabou - Game Boy Ban 2 (Japan) (SGB Enhanced) (GB Compatible).gbc`(README의 해시와 일치)를 저장소 맨 위 폴더에 둡니다.
- `tools/font/`에 `Galmuri7.bdf`, `Galmuri11.bdf`, `Galmuri11-Condensed.bdf`, `Galmuri14.ttf`를, 저장소 맨 위 폴더에 `SeoulHangangEB.ttf`를 둡니다.

## 순서
1. `cd tools`
2. `python build.py` → 저장소 맨 위 폴더에 `Nobunaga no Yabou - Game Boy Ban 2 (Korean).gbc`를 만듭니다. MD5가 README의 결과 ROM과 같아야 합니다.
3. 차분 파일: `xdelta3 -e -0 -S none -f -s "Nobunaga no Yabou - Game Boy Ban 2 (Japan) (SGB Enhanced) (GB Compatible).gbc" "Nobunaga no Yabou - Game Boy Ban 2 (Korean).gbc" Nobunaga_GB2_KO_v1.2.xdelta`

## 파일
- `ko/msg0.txt`, `ko/msg1.txt`, `ko/fill.txt` — 번역한 메시지 (`번호|한국어`)
- `ko/ui.txt` — 메뉴와 화면 문구 (`뱅크|주소|원본 길이|한국어`), `ko/tab.txt` — 문장에 끼우는 낱말
- `ko/names.txt`, `ko/kuni.txt` — 무장과 구니 이름
- `build.py` — 전체 빌드, `eng.py` — 한글 표시 루틴, `asm.py` — 간단한 SM83 어셈블러
- `extra.py` — 그림 글자, 타이틀 자막, 패배 엔딩 자막
- `ui.py`, `tbl.py` — 메뉴 문구 읽기와 원본 문자표
- `gbdis.py` — SM83 디스어셈블러
