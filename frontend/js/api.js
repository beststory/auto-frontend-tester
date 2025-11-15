// API 클라이언트
const API_BASE_URL = 'http://192.168.1.3:9104';

class API {
    async get(endpoint) {
        try {
            const response = await fetch(`${API_BASE_URL}${endpoint}`);
            if (!response.ok) {
                throw new Error(`HTTP ${response.status}: ${response.statusText}`);
            }
            return await response.json();
        } catch (error) {
            console.error(`API GET 오류 (${endpoint}):`, error);
            throw error;
        }
    }

    async post(endpoint, data) {
        try {
            const response = await fetch(`${API_BASE_URL}${endpoint}`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(data),
            });
            if (!response.ok) {
                throw new Error(`HTTP ${response.status}: ${response.statusText}`);
            }
            return await response.json();
        } catch (error) {
            console.error(`API POST 오류 (${endpoint}):`, error);
            throw error;
        }
    }

    async delete(endpoint) {
        try {
            const response = await fetch(`${API_BASE_URL}${endpoint}`, {
                method: 'DELETE',
            });
            if (!response.ok) {
                throw new Error(`HTTP ${response.status}: ${response.statusText}`);
            }
            return await response.json();
        } catch (error) {
            console.error(`API DELETE 오류 (${endpoint}):`, error);
            throw error;
        }
    }

    // 테스트 시작
    async startTest(url, testDepth, saveScreenshots, saveReport) {
        return await this.post('/test/start', {
            url: url,
            test_depth: testDepth,
            save_screenshots: saveScreenshots,
            save_report: saveReport
        });
    }

    // 테스트 결과 조회
    async getTestResult(testId) {
        return await this.get(`/test/result/${testId}`);
    }

    // 테스트 목록
    async getTestList(limit = 20) {
        return await this.get(`/test/list?limit=${limit}`);
    }

    // 리포트 조회
    async getReport(testId) {
        return await this.get(`/test/report/${testId}`);
    }

    // 테스트 삭제
    async deleteTest(testId) {
        return await this.delete(`/test/${testId}`);
    }

    // 헬스 체크
    async healthCheck() {
        return await this.get('/health');
    }
}

const api = new API();
