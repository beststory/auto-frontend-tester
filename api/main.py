"""FastAPI 백엔드 서버"""

import asyncio
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Literal, Optional

from fastapi import BackgroundTasks, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel, HttpUrl

from config.settings import settings
from runner.test_engine import TestEngine

# FastAPI 앱 생성
app = FastAPI(title="Auto Frontend Tester API", description="AI 기반 자동 프론트엔드 테스트 시스템", version="1.0.0", docs_url="/docs", redoc_url="/redoc")

# CORS 설정
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 테스트 결과 저장소 (인메모리)
test_results_store: Dict[str, Dict[str, Any]] = {}


# 요청 모델
class TestRequest(BaseModel):
    """테스트 요청 모델"""

    url: HttpUrl
    test_depth: Literal["quick", "medium", "deep"] = "medium"
    save_screenshots: bool = True
    save_report: bool = True


class BatchTestRequest(BaseModel):
    """배치 테스트 요청 모델"""

    urls: List[HttpUrl]
    test_depth: Literal["quick", "medium", "deep"] = "medium"


# 응답 모델
class TestResponse(BaseModel):
    """테스트 응답 모델"""

    test_id: str
    status: Literal["queued", "running", "completed", "error", "failed"]
    message: str


# 백그라운드 테스트 실행
async def run_background_test(test_id: str, url: str, test_depth: str, save_screenshots: bool, save_report: bool):
    """백그라운드 테스트 실행"""
    try:
        test_results_store[test_id]["status"] = "running"

        engine = TestEngine(test_depth=test_depth)
        result = await engine.run_test(url=url, save_screenshots=save_screenshots, save_report=save_report)

        test_results_store[test_id] = result

    except Exception as e:
        test_results_store[test_id]["status"] = "error"
        test_results_store[test_id]["errors"] = [str(e)]


# API 엔드포인트
@app.get("/")
async def root():
    """API 루트"""
    return {"name": "Auto Frontend Tester API", "version": "1.0.0", "status": "running", "endpoints": {"docs": "/docs", "start_test": "POST /test/start", "get_result": "GET /test/result/{test_id}", "list_tests": "GET /test/list", "get_report": "GET /test/report/{test_id}", "health": "GET /health"}}


@app.get("/health")
async def health_check():
    """헬스 체크"""
    return {"status": "healthy", "timestamp": datetime.now().isoformat(), "settings": {"ai_provider": settings.ai_provider, "test_depth": settings.default_test_depth, "headless": settings.headless}}


@app.post("/test/start", response_model=TestResponse)
async def start_test(request: TestRequest, background_tasks: BackgroundTasks):
    """테스트 시작"""

    # 테스트 ID 생성
    test_id = f"test_{datetime.now().strftime('%Y%m%d_%H%M%S')}"

    # 초기 상태 저장
    test_results_store[test_id] = {"test_id": test_id, "url": str(request.url), "status": "queued", "start_time": datetime.now().isoformat(), "test_depth": request.test_depth}

    # 백그라운드 작업 추가
    background_tasks.add_task(run_background_test, test_id, str(request.url), request.test_depth, request.save_screenshots, request.save_report)

    return TestResponse(test_id=test_id, status="queued", message=f"테스트가 큐에 추가되었습니다. ID: {test_id}")


@app.get("/test/result/{test_id}")
async def get_test_result(test_id: str):
    """테스트 결과 조회"""

    if test_id not in test_results_store:
        raise HTTPException(status_code=404, detail="테스트를 찾을 수 없습니다")

    return test_results_store[test_id]


@app.get("/test/list")
async def list_tests(limit: int = 50, status: Optional[str] = None):
    """테스트 목록 조회"""

    results = list(test_results_store.values())

    # 상태 필터
    if status:
        results = [r for r in results if r.get("status") == status]

    # 최신순 정렬
    results.sort(key=lambda x: x.get("start_time", ""), reverse=True)

    return {"total": len(results), "tests": results[:limit]}


@app.get("/test/report/{test_id}")
async def get_test_report(test_id: str, format: Literal["markdown", "file"] = "markdown"):
    """테스트 리포트 조회"""

    if test_id not in test_results_store:
        raise HTTPException(status_code=404, detail="테스트를 찾을 수 없습니다")

    result = test_results_store[test_id]
    report_path = result.get("report_path")

    if not report_path:
        raise HTTPException(status_code=404, detail="리포트가 생성되지 않았습니다")

    report_file = Path(report_path)

    if not report_file.exists():
        raise HTTPException(status_code=404, detail="리포트 파일을 찾을 수 없습니다")

    if format == "file":
        return FileResponse(path=report_file, media_type="text/markdown", filename=f"{test_id}.md")
    else:
        content = report_file.read_text(encoding="utf-8")
        return {"test_id": test_id, "content": content, "created_at": result.get("end_time")}


@app.get("/test/screenshot/{test_id}")
async def get_screenshot(test_id: str):
    """스크린샷 조회"""

    if test_id not in test_results_store:
        raise HTTPException(status_code=404, detail="테스트를 찾을 수 없습니다")

    result = test_results_store[test_id]
    screenshot_path = result.get("screenshot_path")

    if not screenshot_path:
        raise HTTPException(status_code=404, detail="스크린샷이 생성되지 않았습니다")

    screenshot_file = Path(screenshot_path)

    if not screenshot_file.exists():
        raise HTTPException(status_code=404, detail="스크린샷 파일을 찾을 수 없습니다")

    return FileResponse(path=screenshot_file, media_type="image/png")


@app.delete("/test/{test_id}")
async def delete_test(test_id: str):
    """테스트 삭제"""

    if test_id not in test_results_store:
        raise HTTPException(status_code=404, detail="테스트를 찾을 수 없습니다")

    result = test_results_store[test_id]

    # 파일 삭제
    if result.get("screenshot_path"):
        Path(result["screenshot_path"]).unlink(missing_ok=True)

    if result.get("report_path"):
        Path(result["report_path"]).unlink(missing_ok=True)

    # 메모리에서 삭제
    del test_results_store[test_id]

    return {"message": "테스트가 삭제되었습니다", "test_id": test_id}


@app.post("/test/batch")
async def batch_test(request: BatchTestRequest, background_tasks: BackgroundTasks):
    """배치 테스트"""

    batch_id = f"batch_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    test_ids = []

    for idx, url in enumerate(request.urls):
        test_id = f"{batch_id}_{idx+1}"

        test_results_store[test_id] = {"test_id": test_id, "url": str(url), "status": "queued", "start_time": datetime.now().isoformat(), "test_depth": request.test_depth, "batch_id": batch_id}

        background_tasks.add_task(run_background_test, test_id, str(url), request.test_depth, True, True)

        test_ids.append(test_id)

    return {"batch_id": batch_id, "test_ids": test_ids, "total": len(test_ids), "message": f"{len(test_ids)}개의 테스트가 큐에 추가되었습니다"}


# 서버 실행
if __name__ == "__main__":
    import uvicorn

    uvicorn.run("api.main:app", host=settings.server_host, port=settings.server_port, reload=settings.debug)
