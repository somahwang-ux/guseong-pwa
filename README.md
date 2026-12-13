# 🧭 구성기학 길방위 지도 (PWA)

본명성·월명성·일명성·시명성과 5대 흉살, 연·월·일·시반 중첩, 365일 취기여행 계산표를
지도 위 8방위 오버레이와 함께 보는 구성기학 취기(吉方取り) 앱입니다.
안드로이드 크롬에서 **홈 화면에 추가(앱 설치)** 로 설치해 전체 화면 앱처럼 쓸 수 있습니다.

## 파일 구성

| 파일 | 설명 |
|---|---|
| `index.html` | 앱 전체 (계산 엔진 + UI + 지도 오버레이, 빌드 없는 바닐라 JS) |
| `manifest.webmanifest` | PWA 매니페스트 (이름·아이콘·standalone 표시) |
| `sw.js` | 서비스 워커 — 앱 셸 캐시, 지도 타일·주소 검색은 네트워크로 통과 |
| `icon-192.png` / `icon-512.png` | 앱 아이콘 (나침반·팔방위) |
| `icon-maskable-512.png` | 안드로이드 마스커블 아이콘 |
| `server.py` | 표준 라이브러리만 쓰는 정적 파일 서버 (`0.0.0.0:$PORT`) |
| `.replit` | Replit 실행 설정 |
| `tools/make_icons.py` | 아이콘 생성 스크립트 (Python + Pillow) |

## 로컬 실행

```bash
cd guseong-pwa
PORT=8080 python3 server.py
# → http://localhost:8080/
```

서비스 워커는 `https://` 또는 `localhost` 에서만 동작합니다. 폰에서 테스트하려면
아래처럼 배포한 주소로 접속하세요.

## 배포 방법

### 1) Replit
1. Replit에서 **Import → 파일 업로드**로 이 폴더(또는 `guseong-pwa.zip`)를 올립니다.
2. 자동으로 `python3 server.py` 가 실행됩니다. (`.replit` 에 설정됨)
3. 우측 **Webview** 또는 **Deploy** 로 공개 주소(`https://….replit.app`)를 만듭니다.
4. 안드로이드 크롬에서 그 주소를 열고 **⋮ → 홈 화면에 추가** → 설치.

### 2) GitHub Pages
```bash
cd guseong-pwa
git init && git add . && git commit -m "구성기학 길방위 지도 PWA"
git branch -M main
git remote add origin https://github.com/<사용자>/<저장소>.git
git push -u origin main
```
저장소 **Settings → Pages → Build and deployment → Deploy from a branch → main / (root)** 를 선택하면
`https://<사용자>.github.io/<저장소>/` 로 열립니다. (`server.py` 는 Pages에서 쓰이지 않습니다.)

### 3) Vercel / Netlify
프로젝트 루트를 그대로 올리면 정적 사이트로 배포됩니다. 별도 빌드 명령은 필요 없습니다.
(Vercel은 Framework Preset을 **Other** 로 두세요.)

## 앱 설치(홈 화면 추가) 요건

- HTTPS 주소
- `manifest.webmanifest` + 192px·512px 아이콘
- fetch 를 처리하는 서비스 워커 — 모두 포함되어 있습니다.
- 크롬 주소창 오른쪽 **설치** 아이콘, 또는 ⋮ 메뉴 → **앱 설치 / 홈 화면에 추가**.

## 데이터·개인정보

- 입력한 **주소·생년월일시·설정은 브라우저 `localStorage` 에만** 저장되며 서버로 전송되지 않습니다.
- 기본값은 `1990-01-01 12:00` / 서울특별시청(37.5665, 126.9780)입니다.
- 설정 카드의 **저장된 내 정보 지우기** 로 이 브라우저에 저장된 값을 모두 지울 수 있습니다.
- 주소 검색은 **OpenStreetMap Nominatim**, 지도는 **OpenStreetMap 타일**을 브라우저에서 직접 호출합니다.
  - 지도 타일: `https://tile.openstreetmap.org/{z}/{x}/{y}.png` (실패 시 `a/b/c.tile.openstreetmap.org` 로 재시도)
  - 주소 검색: `https://nominatim.openstreetmap.org/search?format=jsonv2&q=…`
  - 주소를 못 찾거나 서버에 연결하지 못하면 화면에 안내가 뜨고, 위도·경도(예: `37.5665, 126.9780`)를
    직접 입력해 적용할 수 있습니다.
- OpenStreetMap 무료 타일은 **적당한 개인 사용**을 전제로 합니다. 사용자가 많아지면
  [타일 이용 정책](https://operations.osmfoundation.org/policies/tiles/)을 확인하고 유료 타일
  (MapTiler, Stadia, Thunderforest 등)로 바꾸는 것이 안전합니다. 타일 주소는 `index.html` 의
  `TILE_SERVERS` 배열 한 곳만 고치면 됩니다.

## 주요 기능

- **본명성·월명성·일명성·시명성** 계산 (입춘·12절 입절·동지/하지 갑자일 기준, 한국시 −30분 보정 옵션)
- **5대 흉살**(오황살·암검살·파살·본명살·본명적살, 선택 시 월명살)과 **정위대충** 제외
- **연·월·일·시반 4반 중첩(초대길)** 판정, 대길 / 길 / 단기 / 시간 판정
- **지도 오버레이**: 기준점 고정 8방위(30°/60°), 거리 고리(2~500km), 방위선 ON/OFF, 편각 −9°/0°
- **한 손가락 드래그 이동 · 두 손가락 핀치 확대/축소**, 📍 기준점 복귀, ＋/－, 배율 칩(동네/시·구/광역)
- **취기여행 365일 계산표**: 절입일 제외, 가장 좋은 날, 4·7·10·13 응기, 8방위별 초대길·대길·길·단기 일수,
  날짜순/방위순, 월별 접기, 질문·빈출 태그별 정렬, 방위별 기운·장소·음식·행동·출발 시간 안내
- **길시 점프**: 계산표에서 날짜·방위를 누르면 그날 그 방위에 맞는 길시로 지도 탭 이동
- **실시간 시각** 반영(30초마다 갱신, 시각을 직접 고정하면 유지)
