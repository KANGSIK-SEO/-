# 베이스 이미지: NGINX Alpine (가볍고 안정적)
FROM nginx:alpine

# 메타데이터
LABEL maintainer="Workstation Developer"
LABEL description="AI/SW 개발 워크스테이션 - Docker 학습용 웹 서버"
LABEL version="1.0"

# 환경 변수
ENV APP_ENV=development
ENV APP_PORT=80
ENV APP_NAME="Workstation Setup"

# 기본 우분투 패키지 들 추가 (개발 도구)
# 실제로는 필요 최소한만 설치하는 것이 좋음
RUN apk add --no-cache curl wget

# 작업 디렉토리
WORKDIR /usr/share/nginx/html

# 호스트의 app 폴더 내용을 컨테이너로 복사
COPY app/ /usr/share/nginx/html/

# NGINX 설정 파일 커스텀 (포트 설정 등)
RUN echo "server { listen 80; server_name _; location / { root /usr/share/nginx/html; } }" > /etc/nginx/conf.d/default.conf

# 헬스 체크
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost/index.html || exit 1

# 포트 노출 (문서화 목적)
EXPOSE 80

# NGINX 실행
CMD ["nginx", "-g", "daemon off;"]
