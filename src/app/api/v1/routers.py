from fastapi import APIRouter, Depends
from fastapi import BackgroundTasks, HTTPException
from src.app.schemas.user import UserCreate
from src.app.services.app_service import AppService
from src.app.schemas.app import AppIdentificators, AppAll
from src.app.schemas.category import Category
from src.app.db.crud import get_category_by_ru_name
from typing import List, Optional
from src.app.schemas.app import GetAppsByCategory
from src.app.schemas.app import AppAll as AppAllSchema, AppAllName
from src.app.db.models import AppBase
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse, StreamingResponse
import aiofiles
import os
import tempfile
import zipfile
from starlette.concurrency import run_in_threadpool

router = APIRouter()
app_service = AppService()

@router.post("/user/create", response_model=UserCreate)
async def user_create(user_data: UserCreate):
    # call sync service in threadpool
    return await run_in_threadpool(app_service.user_create, user_data)

@router.get("/test")
async def test():
    try:
        return {"ok": True}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/app/get_by_params", response_model=AppAllName)
async def get_app_info_by_id(app_id: int | None = None, title: str | None = None):
    app_obj = None
    if app_id != None:
        app_obj = await run_in_threadpool(app_service.get_app_info, AppIdentificators(title = "", id = app_id))
    elif title != None:
        app_obj = await run_in_threadpool(app_service.get_app_by_title, AppBase(title = title))

    if app_obj is None:
        raise HTTPException(status_code=404, detail="App not found")
    return app_obj

@router.get("/app/get_app_apk_stream")
async def get_app_apk_stream(app_id: int | None = None, app_title: str | None = None):
    apk_path = await run_in_threadpool(app_service.get_apk_path, AppIdentificators(title = app_title, id = app_id))
    if not apk_path or not os.path.exists(apk_path):
        raise HTTPException(status_code=404, detail="APK not found")

    file_size = os.path.getsize(apk_path)
    filename = os.path.basename(apk_path)
    CHUNK_SIZE = 64 * 1024  # 64KB

    async def file_iter(path):
        async with aiofiles.open(path, "rb") as f:
            chunk = await f.read(CHUNK_SIZE)
            while chunk:
                yield chunk
                chunk = await f.read(CHUNK_SIZE)

    headers = {
        "Content-Length": str(file_size),
        "Accept-Ranges": "bytes",
        "Content-Disposition": f'attachment; filename="{filename}"'
    }
    return StreamingResponse(file_iter(apk_path),
                             media_type="application/vnd.android.package-archive",
                             headers=headers)


@router.get("/app/get_all_category_apps/{category_id}/{category_quantity}", response_model=List[AppAllSchema])
async def get_all_category_apps(category_id: int, category_quantity: int) -> List[AppAllSchema]:
    apps = await run_in_threadpool(app_service.get_apps_by_category, GetAppsByCategory(category_id=category_id, category_quantity=category_quantity))
    return apps or []

@router.get("/app/get_top_category_apps/{category_id}", response_model=List[AppAllSchema])
async def get_top_category_apps(category_id: int | None, quantity: int | None) -> List[AppAllSchema]:
    """Вернуть топ приложений. Если передана категория (id или slug), вернуть топ в категории."""
    if category_id == -1:
        category = None
    else:
        category = Category(id=category_id, ru_name="", slug="")

    apps = await run_in_threadpool(app_service.get_top_apps, quantity, category)
    return apps or []

@router.get("/app/get_top_category_apps_by_name/{category_name}", response_model=List[AppAllSchema])
async def get_top_category_apps(category_name: str | None, quantity: int | None) -> List[AppAllSchema]:
    """Вернуть топ приложений. Если передана категория (id или slug), вернуть топ в категории."""

    category_db = get_category_by_ru_name(category_name)
    category_struct = Category(id=category_db.id, ru_name="", slug="")

    apps = await run_in_threadpool(app_service.get_top_apps, quantity, category_struct)
    return apps or []

@router.get("/app/get_all_categories", response_model=List[Category])
async def get_all_categories() -> List[Category]:
    categories = await run_in_threadpool(app_service.get_all_categories)
    return categories or []


@router.post("/app/download_files")
async def download_multiple_apks(app_ids: List[int], background_tasks: BackgroundTasks):
    """Собрать несколько APK-файлов по списку id приложений в ZIP и вернуть его клиенту.

    Тело запроса: JSON массива id приложений, например: [1, 2, 5]
    Ответ: ZIP-файл, содержащий найденные APK. Если для какого-то id файл не найден, он будет пропущен.
    """
    if not app_ids:
        raise HTTPException(status_code=400, detail="No app ids provided")

    # Resolve apk paths in threadpool (sync service)
    apk_paths = []
    for aid in app_ids:
        try:
            path = await run_in_threadpool(app_service.get_apk_path, __import__('types').SimpleNamespace(id=aid))
        except Exception:
            path = None
        if path and os.path.exists(path):
            apk_paths.append(path)

    if not apk_paths:
        raise HTTPException(status_code=404, detail="No APK files found for provided ids")

    # Create temporary ZIP file
    tmp_dir = tempfile.gettempdir()
    tmp_zip = tempfile.NamedTemporaryFile(delete=False, suffix='.zip', dir=tmp_dir)
    tmp_zip.close()

    try:
        with zipfile.ZipFile(tmp_zip.name, 'w', compression=zipfile.ZIP_DEFLATED) as zf:
            for p in apk_paths:
                arcname = os.path.basename(p)
                zf.write(p, arcname=arcname)

        # Ensure file is readable by FileResponse, and schedule deletion
        background_tasks.add_task(os.remove, tmp_zip.name)
        return FileResponse(path=tmp_zip.name, filename='apks_bundle.zip', media_type='application/zip')
    except Exception as e:
        # cleanup on error
        try:
            os.remove(tmp_zip.name)
        except Exception:
            pass
        raise HTTPException(status_code=500, detail=str(e))
    

@router.get("/app/get_app_images_src_lists/{app_id}")
async def get_app_images_src_lists(app_id: int):
    image_paths = await run_in_threadpool(app_service.get_app_images_paths, AppIdentificators(title="", id=app_id))

    if not image_paths:
        raise HTTPException(status_code=404, detail="Images not found")

    # Возвращаем JSON со ссылками
    image_urls = [f"/app/get_image/screenshot/{app_id}/{os.path.basename(p)}" for p in image_paths]
    return {"images": image_urls}


@router.get("/app/get_image/screenshot/{app_id}/{filename}")
async def get_image(app_id: int, filename: str):
    image_paths = await run_in_threadpool(app_service.get_app_images_paths, AppIdentificators(title="", id=app_id))
    target_path = next((p for p in image_paths if os.path.basename(p) == filename), None)

    if not target_path or not os.path.exists(target_path):
        raise HTTPException(status_code=404, detail="Image not found")

    return FileResponse(target_path, media_type="image/jpeg")


@router.get("/app/get_image/icon/{app_id}")
async def get_icon(app_id: int):
    icon_path = await run_in_threadpool(app_service.get_app_icon_path, AppIdentificators(title="", id=app_id))
    if icon_path == None:
        raise HTTPException(status_code=404, detail="Icon not found")
    return FileResponse(icon_path, media_type="image/jpeg")

