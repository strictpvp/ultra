# ULTRA

Minecraft Java Edition 26.3 싱글플레이 월드. 모드 없이 데이터팩과 리소스팩만 쓰고, Sodium을 켜도 된다. 2.5 × 1.9 km 섬 하나를 통째로 쓴다. 도시와 순환도로, 산이 있고 사방이 바다다. 이 섬을 3인칭이나 1인칭으로 돌아다닌다. 캐릭터는 플레이하는 사람의 스킨을 쓴다.

`dist/ULTRA.zip`을 풀어 나온 `ULTRA` 폴더를 `saves`에 넣고 들어간다.

| 키 | 걸을 때 | 탈것 |
|---|---|---|
| WASD | 카메라 기준 이동 | 가속, 후진, 조향 |
| Ctrl + W | 전력 질주 | |
| Space | 점프 | 핸드브레이크 |
| Shift | 뛰는 중이면 구르기, 아니면 누르는 동안 웅크리기 | |
| F | 1인칭 / 3인칭 | |
| 1 / 2 / 3 | 기관단총 / 권총 / 맨손 | |
| 좌클릭 | 사격, 맨손이면 연속 공격 | |
| 우클릭 | 총을 들면 조준. 의자, 자판기, 계산대, 차 앞이면 사용 | 내리기 |
| Q | 재장전 (예비 탄은 무한) | |

차는 운전석까지 걸어가 문을 열고 탄다. 사람이 타고 있으면 끌어내린다. 차를 빼앗긴 운전자는 플레이어가 보이는 동안 쫓아오고, 차가 서 있으면 문을 열어 플레이어를 끌어내린 뒤 차를 몰고 간다. 경찰은 가까우면 테이저건을 쏜다. `/kill`을 치면 쓰러졌다가 병원 앞에서 다시 시작한다.

`/gamemode creative`를 치면 바닐라 크리에이티브가 되고, `/gamemode adventure`로 돌아온다.

`skins_extra/`에 64×64 스킨 PNG를 넣고 다시 빌드하면 행인이 그 스킨도 입는다.

## 구현

- `rig/`: 모션. `clips.py`가 `rig/work/clips.npz`를 쓴다.
- `city/`: 도시와 소품. `shapes.py`, `core.py`로 면을 만들고 `city.py`(거리), `shops.py`(실내), `props.py`(소품, 차), `terrain.py`와 `outer.py`(순환도로, 산, 바다)가 배치한다. `blend.py`가 Blender에서 빛을 굽는다.
- `town.py`: 구운 도시를 타일로 나눠 세계에 깐다. `sight.py`와 `sight.c`는 자리마다 보이는 조각만 고른다.
- `phys.py`: 스코어보드 강체 물리. `simtest.py`가 만들어진 명령을 그대로 실행해 검사한다.
- `props.py`: 소품 타격과 충돌. `world.py`: 벽, 도시 불러오기.
- `logic.py`: 이동, 카메라. `game.py`: 총, 탈것, NPC, 경찰, 체력. `traffic.py`: 차와 행인이 다니는 길. `mc.py`는 수식을 스코어보드 명령으로 바꾼다.
- `skins.py`, `people.py`: NPC 스킨과 자세. `ui.py`: 화면 글자와 아이콘.
- `sheet.py`: 메시, 재질, 라이트맵을 아이템 텍스처 한 장에 넣는다.
- `shaders/`: 아이템 셰이더가 도시와 NPC를, 후처리가 플레이어, 그림자, 하늘, 색보정, 미니맵, 체력을 그린다. 카메라 행렬과 소품 위치는 미니맵 뒤 픽셀로 전달한다.

소리는 전부 마인크래프트에 들어 있는 것을 조합한다.

## 빌드

26.3 클라이언트 JAR, NumPy, pycairo, FFmpeg, GCC, Blender가 필요하다.

```
python3 rig/clips.py
cd city && python3 tex.py && python3 propdata.py && python3 terrain.py && python3 outer.py && python3 prep.py && blender -b --python blend.py -- bake && cd ..
python3 build.py --zip
```

셰이더나 로직만 고쳤으면 마지막 줄만 실행한다. 거리를 고치면 빛을 다시 구워야 한다. 이 월드 전용 팩이라 다른 월드에서는 쓰지 않는다.
