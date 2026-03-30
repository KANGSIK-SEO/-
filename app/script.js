// 페이지 로드 시 실행 시간 표시
document.addEventListener('DOMContentLoaded', function() {
    const now = new Date();
    const timeString = now.toLocaleString('ko-KR', {
        year: 'numeric',
        month: '2-digit',
        day: '2-digit',
        hour: '2-digit',
        minute: '2-digit',
        second: '2-digit',
        hour12: false
    });

    const containers = `
        <p><strong>현재 시간:</strong> ${timeString}</p>
        <p><strong>호스트명:</strong> Docker Container</p>
        <p><strong>상태:</strong> ✅ 정상 실행 중</p>
    `;

    const infoElement = document.getElementById('info');
    if (infoElement) {
        infoElement.innerHTML = containers;
    }

    console.log('✅ Workstation Setup Page Loaded');
});

// 콘솔 로그
console.log('🐳 Docker 개발 워크스테이션 시작');
console.log('📚 학습 목표: 터미널, Docker, Git 활용');
