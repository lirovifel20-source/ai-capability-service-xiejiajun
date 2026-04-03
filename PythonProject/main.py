from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import time
import uuid
import logging

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# 初始化 FastAPI 应用
app = FastAPI()

# 数据模型
class CapabilityRequest(BaseModel):
    capability: str
    input: dict
    request_id: str = None

class ErrorResponse(BaseModel):
    code: str
    message: str
    details: dict

class MetaResponse(BaseModel):
    request_id: str
    capability: str
    elapsed_ms: int

class SuccessResponse(BaseModel):
    ok: bool
    data: dict
    meta: MetaResponse

class FailureResponse(BaseModel):
    ok: bool
    error: ErrorResponse
    meta: MetaResponse

# 能力实现
def text_summary(input_data):
    """模拟文本摘要能力"""
    text = input_data.get('text', '')
    max_length = input_data.get('max_length', 100)
    
    # 简单模拟摘要逻辑
    if not text:
        return "No text provided"
    
    # 截取前 max_length 个字符作为摘要
    summary = text[:max_length]
    if len(text) > max_length:
        summary += "..."
    
    return summary

def sentiment_analysis(input_data):
    """模拟情感分析能力"""
    text = input_data.get('text', '')
    
    if not text:
        return {"sentiment": "neutral", "score": 0.0}
    
    # 简单模拟情感分析逻辑
    positive_words = ["good", "great", "excellent", "awesome", "amazing", "happy", "positive"]
    negative_words = ["bad", "terrible", "awful", "horrible", "sad", "negative"]
    
    positive_count = sum(1 for word in positive_words if word in text.lower())
    negative_count = sum(1 for word in negative_words if word in text.lower())
    
    if positive_count > negative_count:
        sentiment = "positive"
        score = min(1.0, positive_count / (positive_count + negative_count))
    elif negative_count > positive_count:
        sentiment = "negative"
        score = -min(1.0, negative_count / (positive_count + negative_count))
    else:
        sentiment = "neutral"
        score = 0.0
    
    return {"sentiment": sentiment, "score": score}

# 能力映射
CAPABILITIES = {
    "text_summary": text_summary,
    "sentiment_analysis": sentiment_analysis
}

@app.post("/v1/capabilities/run")
async def run_capability(request: CapabilityRequest):
    start_time = time.time()
    
    # 生成 request_id（如果未提供）
    request_id = request.request_id or str(uuid.uuid4())
    capability = request.capability
    
    # 验证能力是否支持
    if capability not in CAPABILITIES:
        elapsed_ms = int((time.time() - start_time) * 1000)
        meta = MetaResponse(
            request_id=request_id,
            capability=capability,
            elapsed_ms=elapsed_ms
        )
        error = ErrorResponse(
            code="CAPABILITY_NOT_FOUND",
            message=f"Capability '{capability}' is not supported",
            details={}
        )
        return FailureResponse(ok=False, error=error, meta=meta)
    
    try:
        # 执行能力
        logger.info(f"Executing capability: {capability} with request_id: {request_id}")
        result = CAPABILITIES[capability](request.input)
        
        # 计算耗时
        elapsed_ms = int((time.time() - start_time) * 1000)
        logger.info(f"Capability {capability} completed in {elapsed_ms}ms")
        
        # 构建成功响应
        meta = MetaResponse(
            request_id=request_id,
            capability=capability,
            elapsed_ms=elapsed_ms
        )
        return SuccessResponse(
            ok=True,
            data={"result": result},
            meta=meta
        )
    except Exception as e:
        # 计算耗时
        elapsed_ms = int((time.time() - start_time) * 1000)
        logger.error(f"Error executing capability {capability}: {str(e)}")
        
        # 构建失败响应
        meta = MetaResponse(
            request_id=request_id,
            capability=capability,
            elapsed_ms=elapsed_ms
        )
        error = ErrorResponse(
            code="INTERNAL_ERROR",
            message=f"An error occurred while executing the capability: {str(e)}",
            details={}
        )
        return FailureResponse(ok=False, error=error, meta=meta)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)