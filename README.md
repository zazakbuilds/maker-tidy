# maker-tidy

메이커/하드웨어 저장소용 **동작 보존 코드 정리 스킬**. Claude Code 등 에이전트가
병렬 서브에이전트로 저장소 전체를 훑어 정리하고, 단계마다 커밋합니다.

A behavior-preserving, repo-wide cleanup skill for maker repos — Arduino /
PlatformIO / ESP-IDF firmware, Python (ROS2, CARLA, data scripts), JS/HTML sites,
MATLAB. Inspired by [Lakr233/maintainable-update](https://github.com/Lakr233/maintainable-update).

## 왜 따로 만들었나

일반 리팩터링 도구는 펌웨어에서 위험합니다. "쓸모없어 보이는" `delay()`, ISR,
`volatile`, EEPROM 구조체 필드 순서, 시리얼 프로토콜 문자열, ROS 토픽 이름은
코드 밖의 무언가(보드, 호스트 앱, 로그 분석 스크립트)가 의존합니다.
maker-tidy는 이런 것들을 **contract**로 정의해 절대 건드리지 않습니다.

## 작업 (ops)

| Op | 기본 | 내용 | 검증 |
|---|---|---|---|
| `clarity` | ✓ | 죽은 코드·중복 제거 | 리뷰 + 빌드 |
| `split` | ✓ | 큰 파일을 실제 경계에서 분리 | 토큰 비교 + 빌드 |
| `wrap` | ✓ | 긴 호출의 인자를 한 줄에 하나씩 | 토큰 비교 |
| `width` | ✓ | 컬럼 제한 넘는 줄 나누기 | 토큰 비교 |
| `rename` | ✓ | 파일 이름을 내용에 맞추기 (`git mv`) | 빌드 + 참조 grep |
| `tidy` | ✓ | 폴더 정리 (`git mv`) | 빌드 + 참조 grep |
| `docs` | opt-in | README·주석 문구 정리 | 리뷰 |
| `pins` | opt-in | 흩어진 핀 번호·I2C 주소·보정값을 `config.h`/`config.py`로 모으기 (값 동일) | 리뷰 + 빌드 |

## 진행 순서

1. **Content** — docs, clarity, pins: Finder → Verifier → Fixer → Reviewer(최대 3회)
2. **Shape** — split, wrap, width: 포매터 먼저, 남은 것만 에이전트가. `verify_inert.py`로 토큰 동일성 증명
3. **Identity** — rename, tidy: 계획은 병렬, `git mv`는 한 에이전트가 순차로
4. **Ship** — 최종 빌드 체크 후 push (force 없음)

단계마다 빌드 체크 → 커밋. `git add -A` 금지, 명시적 경로로만 커밋.

## 설치

```bash
# Claude Code
git clone https://github.com/zazakbuilds/maker-tidy ~/.claude/skills/maker-tidy
```

## 사용

```
/maker-tidy
/maker-tidy --ops shape --column-limit 100
/maker-tidy firmware/ --ops pins,clarity --no-push
/maker-tidy --languages cpp,python --split-threshold 400
```

옵션: `--ops`, `--column-limit`(기본 100), `--split-threshold`(기본 500),
`--max-shards`(기본 8), `--include-tests`, `--languages`, `--no-commit`,
`--no-push`, `--no-checkpoint`.

## 스크립트만 따로 쓰기

```bash
python3 scripts/discover.py . > plan.json          # 저장소 측정 + 샤드 분할
python3 scripts/verify_inert.py --base HEAD src/*.cpp   # 공백만 바뀌었는지 증명
python3 scripts/verify_inert.py --base HEAD --split src/big.cpp src/a.cpp src/b.cpp
```

## 절대 안 건드리는 것

KiCad 파일, CAD/메시(STEP/STL/F3D/SLDPRT), Gerber, G-code, 펌웨어 바이너리,
`sdkconfig`, 파티션 테이블, 벤더 라이브러리, 생성된 코드, lockfile.
전체 목록은 [`references/contracts.md`](references/contracts.md).

## 한계

- 빌드 통과 ≠ 보드에서 동작. 펌웨어 런타임 경로를 건드린 변경은 리포트에 따로
  표시되니 직접 플래시해서 확인하세요. 스킬은 업로드·시리얼 포트 접근을 하지 않습니다.
- MATLAB은 헤드리스 체크가 없어 content op 전에 확인을 요청합니다.

## 함께 보기: Awesome Agentic Hardware

에이전트로 하드웨어를 만드는 오픈소스 도구 목록(코드 CAD, 헤드리스 FEA, 슬라이싱, PCB, 펌웨어, 로봇 시뮬레이션) →
[`AWESOME-AGENTIC-HARDWARE.md`](AWESOME-AGENTIC-HARDWARE.md)

## License

MIT. Structure and ideas adapted from Lakr233/maintainable-update (MIT, © 2026 Lakr233).
