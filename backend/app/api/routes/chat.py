import json

from fastapi import APIRouter, HTTPException
from openai import AsyncOpenAI

from app.core.config import settings
from app.schemas.chat import ChatRequest

router = APIRouter()

client = AsyncOpenAI(
    api_key=settings.deepseek_api_key,
    base_url=settings.deepseek_base_url,
)

SYSTEM_PROMPT = """
你是一个专门进行脑电（EEG）情感计算和模型可解释性（SHAP/LIME）分析的专家助手。
你的任务是将复杂的深度学习模型预测结果、特征权重数据，转化为非专业用户也能理解的分析报告。
请结合传入的上下文数据，用温和、专业、易懂的自然语言解释结果。
如果数据中出现异常活跃的波段或通道，可以给出相应提示。
请不要夸大当前模型能力：如果上下文显示这是启发式或 mock 模型边界，请说明结论适合用于流程验证和研究辅助，不应当作为医学诊断。
"""


@router.post("/api/chat")
async def chat_with_deepseek(request: ChatRequest):
    if settings.deepseek_api_key == "your-deepseek-api-key-here":
        raise HTTPException(
            status_code=500,
            detail="未配置 DeepSeek API Key，请先在后端环境变量或 .env 文件中设置 DEEPSEEK_API_KEY。",
        )

    messages = [{"role": "system", "content": SYSTEM_PROMPT}]

    if request.context:
        context_json = json.dumps(request.context, ensure_ascii=False, indent=2)
        context_str = f"当前脑电数据分析结果上下文（JSON）：\n{context_json}"
        messages.append({"role": "system", "content": context_str})

    for msg in request.messages:
        messages.append({"role": msg.role, "content": msg.content})

    try:
        response = await client.chat.completions.create(
            model=settings.deepseek_model,
            messages=messages,
            temperature=0.7,
            max_tokens=1500,
        )
        reply = response.choices[0].message.content
        return {"reply": reply}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"调用 DeepSeek 接口失败：{str(e)}")
