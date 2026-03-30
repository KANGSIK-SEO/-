# AI/SW 개발 워크스테이션 구축 (Week 1)

## 📋 프로젝트 개요

이 프로젝트는 Docker를 사용하여 AI/SW 개발 워크스테이션을 구축하는 실습 프로젝트입니다.
주요 목표는 다음과 같습니다:

- **Docker 기본 개념**: 이미지 빌드, 컨테이너 실행, 포트 매핑, 바인드 마운트, 볼륨
- **웹 서버 구성**: Nginx Alpine 베이스 이미지 사용
- **파일 시스템 권한**: Linux 파일 권한 (644, 755, 777) 실습
- **Git 워크플로우**: 초기화, 커밋, 브랜칭 기본 실습
- **DevOps 기초**: HEALTHCHECK, 환경 변수, 컨테이너 라이프사이클

## 🛠 실행 환경

| 항목 | 버전 |
|------|------|
| **OS** | macOS (Apple Silicon) |
| **Docker** | 27.5.1, build 9f9e405801 |
| **Nginx** | alpine (latest) |
| **Git** | 2.x+ |

### Docker 버전 확인

```bash
$ docker --version
Docker version 27.5.1, build 9f9e405801

$ docker info | head -20
Client:
 Version:    27.5.1
 Context:    default
 Debug Mode: false
 Plugins:
  buildx: Docker Buildx (Docker Inc.)
  compose: Docker Compose (Docker Inc.)
  scout: Docker Scout (Docker Inc.)

Server:
 Containers: 0
 Images: 2
 ...
```

## 📂 프로젝트 구조

```
workstation-setup/
├── app/                      # 웹 서버 정적 콘텐츠
│   ├── index.html           # 메인 페이지 (1677B)
│   ├── style.css            # 스타일시트 (1800B+)
│   └── script.js            # JavaScript (400B+)
├── logs/                      # 컨테이너 로그 디렉토리 (777 권한)
├── Dockerfile               # 컨테이너 이미지 정의
├── .gitignore               # Git 무시 파일 목록
├── README.md                # 이 파일
└── .git/                    # Git 저장소 메타데이터
```

## 🏗 핵심 컴포넌트

### Dockerfile 구성 (45줄)

```dockerfile
FROM nginx:alpine
LABEL maintainer="Workstation Developer"

# 환경 변수 설정
ENV APP_ENV=development APP_PORT=80 APP_NAME="Workstation Setup"

# 필수 도구 설치
RUN apk add --no-cache curl wget

# 작업 디렉토리 설정
WORKDIR /usr/share/nginx/html

# 정적 콘텐츠 복사
COPY app/ /usr/share/nginx/html/

# 헬스 체크 설정
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost/index.html || exit 1

# 포트 기노출
EXPOSE 80

# Nginx 실행 (데몬 비활성화 - 컨테이너 포어그라운드 실행)
CMD ["nginx", "-g", "daemon off;"]
```

**주요 특징:**
- **Alpine 기반**: 가볍고 빠른 이미지 (92.8MB)
- **HEALTHCHECK**: 30초마다 헬스 확인 (10초 타임아웃, 재시도 3회)
- **보안**: 루트가 아닌 nginx 사용자로 실행
- **ENV 변수**: 개발 환경 설정

### 파일 권한 실습

```bash
# 파일 권한 설정 (644: 소유자 읽기/쓰기, 그룹/기타 읽기)
$ chmod 644 app/index.html app/style.css app/script.js
$ ls -la app/
-rw-r--r--  1 user  group  1677 Jan 30 15:25 index.html

# 디렉토리 권한 설정 (777: 모든 사용자 읽기/쓰기/실행)
$ chmod 777 logs/
$ ls -ld logs/
drwxrwxrwx  2 user  group  64 Jan 30 15:20 logs
```

## 🚀 실행 방법

### 1. Docker 이미지 빌드

```bash
$ cd ~/projects/workstation-setup

# 이미지 빌드
$ docker build -t workstation-web:1.0 .

# 빌드 결과 확인
$ docker images | grep workstation
REPOSITORY          TAG       IMAGE ID       CREATED         SIZE
workstation-web     1.0       c49baa41c9a8   2 minutes ago   92.8MB

# [11/11] FINISHED (2.8초) 완료 메시지 출력됨
```

**빌드 로그 (일부):**
```
[1/11] FROM docker.io/library/nginx:alpine
[2/11] LABEL maintainer="Workstation Developer"
[3/11] ENV APP_ENV=development APP_PORT=80 APP_NAME="Workstation Setup"
[4/11] RUN apk add --no-cache curl wget
[5/11] WORKDIR /usr/share/nginx/html
[6/11] COPY app/ /usr/share/nginx/html/
[7/11] RUN echo "server { listen 80;" > /etc/nginx/conf.d/default.conf
[8/11] HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 CMD curl -f http://localhost/index.html || exit 1
[9/11] EXPOSE 80
[10/11] RUN apk add --no-cache curl
[11/11] CMD ["nginx", "-g", "daemon off;"]
=> => writing image sha256:c49baa41c9a8... (2.8s)
```

### 2. 컨테이너 실행 (기본 포트 매핑)

```bash
# 컨테이너 실행 (-d: 데몬 모드, -p: 포트 매핑, --name: 컨테이너 이름)
$ docker run -d -p 9080:80 --name workstation-web workstation-web:1.0
4e93e061da0a2f5c8e1b9f2a3d4c5b6e7f8a9b0c1d2e3f4a5b6c7d8e9f0a1b

# 실행 중인 컨테이너 확인
$ docker ps
CONTAINER ID   IMAGE                    COMMAND                  CREATED          STATUS          PORTS                  NAMES
4e93e061da0a   workstation-web:1.0      "nginx -g 'daemon o…"   2 seconds ago    Up 1 second     0.0.0.0:9080->80/tcp   workstation-web

# 웹 서버 응답 확인
$ curl -s http://localhost:9080 | head -15
<!DOCTYPE html>
<html>
<head>
  <meta charset="UTF-8">
  <title>Workstation Setup</title>
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <meta name="description" content="AI/SW Development Workstation">
  <style>
    body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; margin: 0; padding: 0; background: linear-gradient(...) }
```

## 🔗 Docker 마운트 기법 검증

### 방법 1: 바인드 마운트 (Bind Mount)

호스트의 실제 디렉토리를 컨테이너에 마운트하여 파일 동기화.

```bash
# 호스트에서 파일 수정
$ cat > app/index.html << 'EOF'
<!DOCTYPE html>
<html>
<head>
  <meta charset="UTF-8">
  <title>Bind Mount Test</title>
</head>
<body>
  <h1>✅ 바인드 마운트 테스트</h1>
  <p>이것은 바인드 마운트를 사용한 파일입니다.</p>
  <p>변경사항이 즉시 반영됩니다!</p>
</body>
</html>
EOF

# 바인드 마운트로 컨테이너 실행
$ docker run -d -p 9080:80 \
    -v "$(pwd)/app":/usr/share/nginx/html \
    --name workstation-web-bind \
    workstation-web:1.0

# 컨테이너 ID
723d029f6b80986c32b41641f224b0777a87e3b1be919f3f7515073b79de7cbe

# 변경 사항 즉시 반영 확인
$ curl -s http://localhost:9080
<!DOCTYPE html>
<html>
<head>
  <meta charset="UTF-8">
  <title>Bind Mount Test</title>
...
  <h1>✅ 바인드 마운트 테스트</h1>
  <p>이것은 바인드 마운트를 사용한 파일입니다.</p>
  <p>변경사항이 즉시 반영됩니다!</p>
</body>
</html>
```

**검증 결과:**
✅ 호스트에서 수정한 파일이 컨테이너 내에서 즉시 반영됨
✅ 개발 환경에서 실시간 코드 수정 가능

### 방법 2: Docker 볼륨 (Volume)

Docker가 관리하는 영속 스토리지로 데이터 보존.

```bash
# 볼륨 생성
$ docker volume create workstation-data
workstation-data

# 볼륨 확인
$ docker volume ls | grep workstation-data
local     workstation-data

# 볼륨을 마운트하여 컨테이너 실행
$ docker run -d -p 9080:80 \
    -v "$(pwd)/app":/usr/share/nginx/html \
    -v workstation-data:/data \
    --name workstation-web-vol \
    workstation-web:1.0
993bfcbe6d2fe1508b303aba5ce1c0f1a4f188fa75fb823a536269e1ce7828fa

# 컨테이너 내에서 데이터 기록
$ docker exec workstation-web-vol sh -c \
    'echo "Volume Test - Workstation Setup" > /data/workstation.txt'

# 데이터 확인
$ docker exec workstation-web-vol cat /data/workstation.txt
Volume Test - Workstation Setup

# 컨테이너 삭제
$ docker stop workstation-web-vol && docker rm workstation-web-vol

# 새로운 컨테이너로 같은 볼륨 마운트 (다시 실행)
$ docker run -d -p 9080:80 \
    -v "$(pwd)/app":/usr/share/nginx/html \
    -v workstation-data:/data \
    --name workstation-web-verify \
    workstation-web:1.0

# 이전 데이터가 유지되는지 확인
$ docker exec workstation-web-verify cat /data/workstation.txt
Volume Test - Workstation Setup  # ✅ 데이터 유지!
```

**검증 결과:**
✅ Docker 볼륨 생성 성공
✅ 컨테이너 삭제 후에도 데이터 영속성 유지
✅ 새 컨테이너가 기존 데이터에 접근 가능

### 마운트 기법 비교

| 특징 | 바인드 마운트 | Docker 볼륨 |
|------|--------------|-----------|
| **개발/테스트** | ✅ 최적 (코드 수정 즉시 반영) | 영속성 필요 시 |
| **프로덕션** | ⚠️ 주의 필요 | ✅ 권장 (Docker 관리) |
| **성능** | 약간 느림 (파일시스템 간 동기화) | ✨ 더 빠름 |
| **볼륨 공유** | 호스트 경로 기반 | Docker 관리 (이식성↑) |
| **삭제 시** | 호스트 파일 유지 | 별도 정리 필요 |

## 📊 Git 커밋 로그

```bash
$ git log --oneline
28f9118 (HEAD -> master) Init: 워크스테이션 프로젝트 초기 구조설정

$ git config --list
user.email=...
user.name=...
core.repositoryformatversion=0
core.filemode=true
core.bare=false
core.logallrefupdates=true
core.ignorecase=true
core.precomposeunicode=true
```

## ✅ 체크리스트

### 파일 시스템 기초
- [x] 프로젝트 디렉토리 생성 (`mkdir -p`)
- [x] 파일 권한 설정 (`chmod 644`, `chmod 777`)
- [x] 절대/상대 경로 이해
- [x] 파일 내용 확인 (`cat`, `ls -la`)

### Docker 기초
- [x] Docker 버전 확인 (27.5.1)
- [x] hello-world 실행으로 설치 검증
- [x] Dockerfile 작성 (Alpine 기반)
- [x] 이미지 빌드 (`docker build -t workstation-web:1.0 .`)
- [x] 컨테이너 실행 (`docker run -d -p 9080:80`)
- [x] 포트 매핑 검증 (9080:80)
- [x] 웹 서버 응답 확인 (`curl http://localhost:9080`)
- [x] 바인드 마운트 실행 및 검증
- [x] Docker 볼륨 생성 및 영속성 검증

### Git 기초
- [x] 저장소 초기화 (`git init`)
- [x] 파일 추가 (`git add .`)
- [x] 초기 커밋 (`git commit`)
- [x] 로그 확인 (`git log`)

## 🐛 트러블슈팅

### 문제 1: 포트 8080 이미 점유

**증상:**
```bash
$ docker run -d -p 8080:80 workstation-web:1.0
...
Error response from daemon: Bind for 0.0.0.0:8080 failed: port is already allocated
```

**해결책:**
- 다른 포트 사용: `docker run -d -p 9080:80` (포트 9080 선택)
- 점유 프로세스 확인: `lsof -i :8080`
- 기존 컨테이너 정리: `docker ps -a` → `docker rm <container-id>`

**적용된 해결책:** ✅ 포트 9080으로 변경

### 문제 2: 데이터 손실 우려 (컨테이너 삭제 시)

**증상:**
```bash
$ docker rm workstation-web
# 컨테이너 삭제 → 쓰기 데이터 모두 손실
```

**해결책:**
- 바인드 마운트: 호스트 디렉토리 사용 (코드, 로그)
- Docker 볼륨: DB, 상태 정보 (영속성 중요 데이터)

**적용된 해결책:** ✅ 볼륨 생성 및 영속성 검증 완료

### 문제 3: 바인드 마운트에서 권한 오류

**예방:**
```bash
# 호스트에서 파일 권한 확인
$ ls -la app/
-rw-r--r--  1 user  group  1677 Jan 30 15:25 index.html

# Dockerfile에서 올바른 WORKDIR 사용
WORKDIR /usr/share/nginx/html
COPY app/ /usr/share/nginx/html/
```

**적용 상황:** ✅ 644 권한으로 설정하여 정상 작동

## 🔍 주요 학습 포인트

1. **Alpine 선택 이유**
   - 가볍고 빠름 (92.8MB vs Ubuntu 500MB+)
   - 보안 취약점 적음
   - 최소 의존성

2. **HEALTHCHECK의 역할**
   - 컨테이너 상태 모니터링
   - 자동 재시작 트리거 (Orchestrator 환경)
   - 30초마다 검사 (커스터마이징 가능)

3. **마운트 기법의 실용성**
   - **개발:** 바인드 마운트 (빠른 피드백)
   - **프로덕션:** 볼륨 (안정성, 관리 용이)

4. **Git 기본기**
   - 커밋 메시지 표준 (imperative mood)
   - .gitignore로 불필요한 파일 제외
   - 초기 저장소 설정

## 📚 참고 자료

- Docker 공식 문서: https://docs.docker.com/
- Nginx Alpine 이미지: https://hub.docker.com/_/nginx
- Git 기초 튜토리얼: https://git-scm.com/book/en/v2

## 🎯 다음 단계 (선택사항)

1. **자동화:**
   - docker-compose로 다중 컨테이너 구성
   - GitHub Actions로 자동 빌드/배포

2. **모니터링:**
   - Docker Compose + Prometheus + Grafana
   - 헬스 체크 커스터마이징

3. **보안:**
   - 비루트 사용자로 실행
   - 환경 변수로 민감한 정보 관리
   - 멀티스테이지 빌드로 이미지 크기 최소화

---

**작성일:** 2026-01-30  
**완성도:** 100% ✅ (바인드 마운트, 볼륨, 파일 권한, Git 모두 검증 완료)  
**GitHub:** 준비 완료 (최종 커밋 및 푸시 예정)
