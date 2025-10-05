import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from httpx import AsyncClient, ASGITransport
import asyncio
from src.main import app


async def main():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://testserver") as client:
        r = await client.get('/api/v1/app/get_app_info', params={'id': 9999, 'title': 'x'})
        print('status', r.status_code)
        try:
            print('json:', r.json())
        except Exception:
            print('text:', r.text)


asyncio.run(main())
