// 메인 애플리케이션 로직
let currentTestId = null;
let pollInterval = null;

// 페이지 로드 시 초기화
document.addEventListener('DOMContentLoaded', async () => {
    await checkAPIHealth();
    await loadTests();

    // 폼 제출 이벤트
    document.getElementById('test-form').addEventListener('submit', handleTestSubmit);
});

// API 헬스 체크
async function checkAPIHealth() {
    try {
        const health = await api.healthCheck();
        console.log('API 서버 상태:', health);
    } catch (error) {
        console.error('API 서버 연결 실패:', error);
        showNotification('API 서버에 연결할 수 없습니다. 서버가 실행 중인지 확인하세요.', 'error');
    }
}

// 테스트 시작
async function handleTestSubmit(e) {
    e.preventDefault();

    const url = document.getElementById('url-input').value;
    const depth = document.getElementById('depth-select').value;
    const screenshots = document.getElementById('screenshots-check').checked;
    const report = document.getElementById('report-check').checked;

    // UI 업데이트
    const startBtn = document.getElementById('start-btn');
    const btnText = document.getElementById('btn-text');
    const btnLoading = document.getElementById('btn-loading');

    startBtn.disabled = true;
    btnText.style.display = 'none';
    btnLoading.style.display = 'inline';

    // 진행 상태 표시
    const progressSection = document.getElementById('progress-section');
    progressSection.style.display = 'block';

    try {
        // 테스트 시작
        const response = await api.startTest(url, depth, screenshots, report);
        currentTestId = response.test_id;

        showNotification(`테스트 시작: ${response.test_id}`, 'success');

        // 진행 상태 폴링
        startPolling(currentTestId);

    } catch (error) {
        console.error('테스트 시작 실패:', error);
        showNotification('테스트 시작에 실패했습니다: ' + error.message, 'error');

        // UI 복원
        startBtn.disabled = false;
        btnText.style.display = 'inline';
        btnLoading.style.display = 'none';
        progressSection.style.display = 'none';
    }
}

// 진행 상태 폴링
function startPolling(testId) {
    let progress = 0;
    const progressFill = document.getElementById('progress-fill');
    const progressText = document.getElementById('progress-text');

    // 즉시 한 번 확인
    checkTestStatus(testId);

    // 2초마다 상태 확인
    pollInterval = setInterval(async () => {
        try {
            const result = await api.getTestResult(testId);

            // 진행률 업데이트 (시뮬레이션)
            if (result.status === 'running' && progress < 90) {
                progress += 10;
                progressFill.style.width = progress + '%';
                progressText.textContent = '테스트 진행 중... ' + progress + '%';
            } else if (result.status === 'completed') {
                progress = 100;
                progressFill.style.width = '100%';
                progressText.textContent = '테스트 완료!';

                // 폴링 중지
                clearInterval(pollInterval);

                // UI 복원
                setTimeout(() => {
                    resetTestForm();
                    showTestResult(testId);
                    loadTests(); // 목록 새로고침
                }, 1000);

            } else if (result.status === 'error' || result.status === 'failed') {
                progressText.textContent = '테스트 실패';
                progressFill.style.background = 'var(--error)';

                clearInterval(pollInterval);

                setTimeout(() => {
                    resetTestForm();
                    showNotification('테스트에 실패했습니다.', 'error');
                    loadTests();
                }, 2000);
            }

        } catch (error) {
            console.error('상태 확인 실패:', error);
        }
    }, 2000);
}

// 테스트 상태 확인
async function checkTestStatus(testId) {
    try {
        const result = await api.getTestResult(testId);
        console.log('테스트 상태:', result.status);
        return result;
    } catch (error) {
        console.error('상태 확인 실패:', error);
        return null;
    }
}

// 폼 리셋
function resetTestForm() {
    const startBtn = document.getElementById('start-btn');
    const btnText = document.getElementById('btn-text');
    const btnLoading = document.getElementById('btn-loading');
    const progressSection = document.getElementById('progress-section');

    startBtn.disabled = false;
    btnText.style.display = 'inline';
    btnLoading.style.display = 'none';
    progressSection.style.display = 'none';

    // 진행률 리셋
    document.getElementById('progress-fill').style.width = '0%';
    document.getElementById('progress-fill').style.background = 'var(--accent)';
}

// 테스트 목록 로드
async function loadTests() {
    try {
        const data = await api.getTestList(20);
        const tbody = document.getElementById('tests-tbody');

        tbody.innerHTML = '';

        if (data.tests.length === 0) {
            tbody.innerHTML = '<tr><td colspan="6" style="text-align: center; padding: 40px; color: #b0b0b0;">테스트가 없습니다</td></tr>';
            return;
        }

        data.tests.forEach(test => {
            const row = document.createElement('tr');

            const statusBadge = getStatusBadge(test.status);
            const timeStr = new Date(test.start_time).toLocaleString('ko-KR');
            const shortUrl = test.url.length > 40 ? test.url.substring(0, 40) + '...' : test.url;

            row.innerHTML = `
                <td><code>${test.test_id}</code></td>
                <td title="${escapeHtml(test.url)}">${escapeHtml(shortUrl)}</td>
                <td>${test.test_depth || '-'}</td>
                <td>${statusBadge}</td>
                <td>${timeStr}</td>
                <td>
                    <div class="action-buttons">
                        <button class="btn btn-small" onclick="viewTestResult('${test.test_id}')">결과</button>
                        ${test.status === 'completed' ? `<button class="btn btn-small" onclick="downloadReport('${test.test_id}')">리포트</button>` : ''}
                        <button class="btn btn-small" onclick="deleteTest('${test.test_id}')">삭제</button>
                    </div>
                </td>
            `;

            tbody.appendChild(row);
        });

    } catch (error) {
        console.error('테스트 목록 로드 실패:', error);
        const tbody = document.getElementById('tests-tbody');
        tbody.innerHTML = '<tr><td colspan="6" style="text-align: center; padding: 40px; color: #f44336;">목록을 불러올 수 없습니다</td></tr>';
    }
}

// 상태 뱃지 생성
function getStatusBadge(status) {
    const badges = {
        'queued': '<span class="badge queued">⏳ 대기</span>',
        'running': '<span class="badge running">🔄 실행중</span>',
        'completed': '<span class="badge completed">✅ 완료</span>',
        'error': '<span class="badge error">❌ 에러</span>',
        'failed': '<span class="badge failed">❌ 실패</span>'
    };
    return badges[status] || `<span class="badge">${status}</span>`;
}

// 테스트 결과 보기
async function viewTestResult(testId) {
    try {
        const result = await api.getTestResult(testId);
        showTestResult(testId, result);
    } catch (error) {
        console.error('결과 조회 실패:', error);
        showNotification('결과를 불러올 수 없습니다.', 'error');
    }
}

// 테스트 결과 모달 표시
function showTestResult(testId, result = null) {
    const modal = document.getElementById('result-modal');
    const modalBody = document.getElementById('modal-body');

    if (result) {
        renderTestResult(modalBody, result);
    } else {
        // 비동기로 로드
        modalBody.innerHTML = '<p style="text-align: center; padding: 40px;">로딩 중...</p>';
        api.getTestResult(testId).then(data => {
            renderTestResult(modalBody, data);
        });
    }

    modal.style.display = 'flex';
}

// 결과 렌더링
async function renderTestResult(container, result) {
    const successCount = result.test_results ? result.test_results.filter(r => r.success).length : 0;
    const totalCount = result.test_results ? result.test_results.length : 0;

    // 리포트 텍스트 가져오기
    let reportText = '';
    if (result.report_path) {
        try {
            const reportData = await api.getReport(result.test_id);
            reportText = reportData.content || '';
        } catch (error) {
            console.error('리포트 로드 실패:', error);
        }
    }

    container.innerHTML = `
        <div class="info-grid">
            <div class="info-item">
                <div class="label">테스트 ID</div>
                <div class="value"><code>${result.test_id}</code></div>
            </div>
            <div class="info-item">
                <div class="label">상태</div>
                <div class="value">${getStatusBadge(result.status)}</div>
            </div>
            <div class="info-item">
                <div class="label">페이지 제목</div>
                <div class="value">${escapeHtml(result.page_info?.title || '-')}</div>
            </div>
            <div class="info-item">
                <div class="label">로드 시간</div>
                <div class="value">${result.page_info?.load_time ? result.page_info.load_time.toFixed(2) + 's' : '-'}</div>
            </div>
        </div>

        <h3 style="margin-top: 20px; margin-bottom: 10px;">📊 페이지 구조</h3>
        <div class="info-grid">
            <div class="info-item">
                <div class="label">버튼</div>
                <div class="value">${result.structure?.buttons || 0}개</div>
            </div>
            <div class="info-item">
                <div class="label">입력창</div>
                <div class="value">${result.structure?.inputs || 0}개</div>
            </div>
            <div class="info-item">
                <div class="label">링크</div>
                <div class="value">${result.structure?.links || 0}개</div>
            </div>
            <div class="info-item">
                <div class="label">폼</div>
                <div class="value">${result.structure?.forms || 0}개</div>
            </div>
        </div>

        ${result.test_results && result.test_results.length > 0 ? `
            <h3 style="margin-top: 20px; margin-bottom: 10px;">✅ 테스트 결과</h3>
            <div class="info-item">
                <div class="label">성공률</div>
                <div class="value" style="color: ${successCount === totalCount ? 'var(--success)' : 'var(--warning)'}">
                    ${successCount} / ${totalCount} (${((successCount / totalCount) * 100).toFixed(0)}%)
                </div>
            </div>
        ` : ''}

        ${reportText ? `
            <h3 style="margin-top: 20px; margin-bottom: 10px;">📄 테스트 리포트</h3>
            <div style="position: relative;">
                <button class="btn btn-small" onclick="copyReportToClipboard('${result.test_id}')" style="position: absolute; top: 0; right: 0;">
                    📋 복사
                </button>
                <pre id="report-text-${result.test_id}" style="background: var(--bg-tertiary); padding: 20px; border-radius: 6px; overflow-x: auto; white-space: pre-wrap; word-wrap: break-word; max-height: 600px; overflow-y: auto; font-size: 13px; line-height: 1.6; color: #e0e0e0;">${escapeHtml(reportText)}</pre>
            </div>
        ` : ''}

        ${result.screenshot_path ? `
            <h3 style="margin-top: 20px; margin-bottom: 10px;">📸 스크린샷</h3>
            <div class="info-item">
                <button class="btn btn-small" onclick="downloadScreenshot('${result.test_id}')">스크린샷 다운로드</button>
            </div>
        ` : ''}

        ${result.errors && result.errors.length > 0 ? `
            <h3 style="margin-top: 20px; margin-bottom: 10px; color: var(--error);">❌ 에러</h3>
            <div style="background: var(--bg-tertiary); padding: 15px; border-radius: 6px;">
                ${result.errors.map(err => `<p style="color: var(--error);">${escapeHtml(err)}</p>`).join('')}
            </div>
        ` : ''}
    `;
}

// 모달 닫기
function closeModal() {
    document.getElementById('result-modal').style.display = 'none';
}

// 리포트 다운로드
function downloadReport(testId) {
    window.open(`${API_BASE_URL}/test/report/${testId}?format=file`, '_blank');
}

// 리포트 클립보드 복사
async function copyReportToClipboard(testId) {
    const reportElement = document.getElementById(`report-text-${testId}`);
    if (!reportElement) {
        alert('리포트를 찾을 수 없습니다.');
        return;
    }

    const reportText = reportElement.textContent;

    try {
        await navigator.clipboard.writeText(reportText);
        showNotification('리포트가 클립보드에 복사되었습니다!', 'success');
    } catch (error) {
        // Fallback for older browsers
        const textarea = document.createElement('textarea');
        textarea.value = reportText;
        textarea.style.position = 'fixed';
        textarea.style.opacity = '0';
        document.body.appendChild(textarea);
        textarea.select();
        try {
            document.execCommand('copy');
            showNotification('리포트가 클립보드에 복사되었습니다!', 'success');
        } catch (err) {
            showNotification('복사에 실패했습니다.', 'error');
        }
        document.body.removeChild(textarea);
    }
}

// 스크린샷 다운로드
function downloadScreenshot(testId) {
    window.open(`${API_BASE_URL}/test/screenshot/${testId}`, '_blank');
}

// 테스트 삭제
async function deleteTest(testId) {
    if (!confirm('정말 이 테스트를 삭제하시겠습니까?')) {
        return;
    }

    try {
        await api.deleteTest(testId);
        showNotification('테스트가 삭제되었습니다.', 'success');
        loadTests();
    } catch (error) {
        console.error('삭제 실패:', error);
        showNotification('삭제에 실패했습니다.', 'error');
    }
}

// 목록 새로고침
function refreshTests() {
    loadTests();
    showNotification('목록을 새로고침했습니다.', 'success');
}

// 알림 표시
function showNotification(message, type = 'info') {
    console.log(`[${type.toUpperCase()}] ${message}`);
    // 간단한 알림 (추후 토스트로 개선 가능)
    if (type === 'error') {
        alert('오류: ' + message);
    }
}

// HTML 이스케이프
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text || '';
    return div.innerHTML;
}

// 모달 외부 클릭 시 닫기
window.onclick = function(event) {
    const modal = document.getElementById('result-modal');
    if (event.target === modal) {
        closeModal();
    }
}
