# 인수인계 (2026-12-24)

## 새 컴퓨터에서 필요한 것
- python3 + numpy + pycairo, gcc, ffmpeg, `Noto Sans CJK KR` 글꼴. 셰이더 검사는 glslangValidator, 모션과 미리보기는 Blender 5.3.
- **`~/.minecraft/versions/26.3/26.3.jar`**: `pack.py`(바닐라 셰이더를 고쳐 씀)와 `skins.py`(기본 스킨 9종)가 읽는다. 모장 파일이라 저장소에 없다. 내려받으려면 사용자에게 먼저 묻는다.
- 게임 안 시험(`tools/mc`)은 GPU, 설치된 게임, gamescope, xdotool, xclip이 있는 원래 컴퓨터용이다. fps는 원래 컴퓨터에서만 의미가 있다.

## 명령
- 빌드: `python3 build.py` → `dist/ULTRA`. 바뀐 단계만 다시 한다(로직이나 셰이더만 바뀌면 약 40초, 도시까지 전부 약 9분). `--zip`은 `dist/ULTRA.zip`도 만든다.
- `tools/chk.sh`: 빌드된 팩의 셰이더 전부 검사(`gl_VertexIndex` 오류만 정상). `tools/quick.py d|s`, `tools/hot.sh d s`: 켜 둔 시험 월드에 데이터팩/셰이더만 반영
- 계산만으로 하는 시험: `simtest.py`(물리), `tools/npctest.py`(뺏긴 NPC, 차선 합류), `tools/cartest.py`(차가 벽을 뚫거나 겹치는지), `tools/suntest.py`(그림자 광선), `tools/roofs.py`, `tools/leaks.py`, `tools/slits.py`(충돌과 틈), `tools/clash.py <데이터팩 폴더>`(전역 변수 겹침)

## 이번에 고치고 게임에서 확인함
- 나무와 잎, 벽과 모델의 틈, 아파트와 빌라 계단, 창문 없는 방의 검은 얼룩, 움직이는 분수, 운전자 없는 차(3253번 재서 0), 주차된 차에 막히던 차, 고속도로 차선(1차선 11 %, 2차선 48 %, 3차선 41 %), 고속도로 울타리 없앰, 멀리까지 보이는 잔디.
- 옥상: 카메라가 당겨지고 막히던 것, 옥상 출입구와 물탱크와 난간의 충돌.
- 벽을 짚고 오르기: 점프를 누른 채 벽으로 걸으면 바닥에서 약 2.7 m 높이까지.
- 별: 시민 한 명에 하나.

## 확인이 남음
- **fps**: Iris Xe 1080p에서 광장 37, 거리 37~41, 풀밭 50, 빌라 29~34. 목표 60. 광장에서 후처리를 끄면 70. `MESA_SHADER_CACHE_DISABLE=true INTEL_DEBUG=fs`로 게임을 띄우면 `client.log`에 셰이더마다 SIMD 폭과 spill이 나온다. `body`는 SIMD8에 spill이 있다.
- 웅크리면 그림자가 사라진다는 문제는 재현하지 못했다.
- 경찰관 3~4명에 별 5개(값을 42에서 58로 올린 뒤 게임에서 다시 재지 않음), 경찰차가 들이받을 때 벽 뚫기(계산은 `cartest.py` 통과), 달리면서 본 가까운 곳과 먼 곳의 경계.
- 소리는 명령이 나가는 것만 봤고 들어 보지 못했다.
- 총으로 겨눴을 때 시민이 겁먹는 모습, 움직이는 차 쫓기, 은행/경찰서/호텔 직원 자리, 테이저, 배.
- 맨홀 뚜껑이 한낮에 밝다, 섬의 가로등이 바닥을 비추지 않는다, 자동차 전조등 없음.
- 멀티플레이는 아직 없다. `tick`이 `u.play` 태그가 붙은 한 명만 돌린다.

사용자의 `saves/ULTRA`는 예전 빌드 그대로다.
