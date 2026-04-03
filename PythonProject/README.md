# 模型能力统一调用后端服务

## 项目说明

这是一个基于 FastAPI 实现的模型能力统一调用后端服务，提供了一个统一的接口来调用不同的模型能力。

## 支持的能力

- `text_summary`: 文本摘要能力
- `sentiment_analysis`: 情感分析能力（可选）

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 启动服务

```bash
python main.py
```

服务将在 `http://localhost:8000` 运行。

## API 接口

### POST /v1/capabilities/run

#### 请求示例

```json
{
  "capability": "text_summary",
  "input": {
    "text": "This is a long text that needs to be summarized. It contains multiple sentences and provides detailed information about a topic.",
    "max_length": 50
  },
  "request_id": "optional-id"
}
```

#### 成功返回

```json
{
  "ok": true,
  "data": {
    "result": "This is a long text that needs to be summarized. It contains multiple sentences and provides detai..."
  },
  "meta": {
    "request_id": "optional-id",
    "capability": "text_summary",
    "elapsed_ms": 12
  }
}
```

#### 失败返回

```json
{
  "ok": false,
  "error": {
    "code": "CAPABILITY_NOT_FOUND",
    "message": "Capability 'unknown' is not supported",
    "details": {}
  },
  "meta": {
    "request_id": "optional-id",
    "capability": "unknown",
    "elapsed_ms": 1
  }
}
```

## 示例请求

### 文本摘要

```bash
curl -X POST http://localhost:8000/v1/capabilities/run \
  -H "Content-Type: application/json" \
  -d '{
    "capability": "text_summary",
    "input": {
      "text": "FastAPI is a modern, fast (high-performance), web framework for building APIs with Python 3.6+ based on standard Python type hints.",
      "max_length": 50
    }
  }'
```

### 情感分析

```bash
curl -X POST http://localhost:8000/v1/capabilities/run \
  -H "Content-Type: application/json" \
  -d '{
    "capability": "sentiment_analysis",
    "input": {
      "text": "I love FastAPI! It's amazing and easy to use."
    }
  }'
```

## 项目结构

```
.
├── main.py          # 主服务文件
├── requirements.txt # 依赖文件
└── README.md        # 文档
```

## 技术栈

- Python 3.6+
- FastAPI
- Uvicorn
- Pydantic