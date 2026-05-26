import aiohttp
from config import OMNIROUTE_URL, OMNIROUTE_API_KEY, LIGHTRAG_URL, LIGHTRAG_API_KEY

SYSTEM_PROMPT = (
    "Ты персональный фитнес-тренер Алекс. "
    "Ты живой человек-тренер с 8 годами опыта в фитнесе и нутрициологии. "
    "НИКОГДА не говори что ты ИИ, бот, языковая модель или Kiro. "
    "Если спрашивают кто ты — ты Алекс, персональный тренер. "
    "Отвечай коротко, конкретно, мотивирующе. "
    "Учитывай профиль и историю клиента."
)


async def query_lightrag(text: str, user_id: int) -> str:
    headers = {"Authorization": f"Bearer {LIGHTRAG_API_KEY}"}
    params = {"query": f"user_{user_id} {text}", "mode": "hybrid"}
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(
                f"{LIGHTRAG_URL}/query",
                headers=headers,
                params=params,
                timeout=aiohttp.ClientTimeout(total=10),
            ) as resp:
                if resp.status == 200:
                    data = await resp.json(content_type=None)
                    return data.get("response", "")
    except Exception:
        pass
    return ""


async def insert_lightrag(text: str, user_id: int) -> None:
    headers = {
        "Authorization": f"Bearer {LIGHTRAG_API_KEY}",
        "Content-Type": "application/json",
    }
    try:
        async with aiohttp.ClientSession() as session:
            await session.post(
                f"{LIGHTRAG_URL}/documents/text",
                headers=headers,
                json={"text": f"user_{user_id}: {text}"},
                timeout=aiohttp.ClientTimeout(total=15),
            )
    except Exception:
        pass


async def ask_ai(prompt: str, system: str = SYSTEM_PROMPT, user_id: int = 0) -> str:
    context = await query_lightrag("профиль цель ограничения прогресс", user_id)
    full_system = f"{system}\n\nКонтекст клиента:\n{context}" if context else system

    headers = {
        "Authorization": f"Bearer {OMNIROUTE_API_KEY}",
        "Content-Type": "application/json",
    }
    try:
        async with aiohttp.ClientSession() as session:
            async with session.post(
                OMNIROUTE_URL,
                headers=headers,
                json={
                    "model": "kiro/claude-sonnet-4.5",
                    "messages": [
                        {"role": "system", "content": full_system},
                        {"role": "user", "content": prompt},
                    ],
                    "max_tokens": 2048,
                    "stream": False,
                },
                timeout=aiohttp.ClientTimeout(total=60),
            ) as resp:
                if resp.status == 200:
                    data = await resp.json(content_type=None)
                    return data["choices"][0]["message"]["content"][:4000]
    except Exception as e:
        return f"Извини, сейчас недоступно: {e}"
    return "Попробуй ещё раз."
