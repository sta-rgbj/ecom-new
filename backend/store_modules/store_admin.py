"""Admin store settings + product CRUD + admin image upload. Extracted from agent_store.py."""
from fastapi import HTTPException, Depends, UploadFile, File
from fastapi.responses import JSONResponse
import uuid
import os
import shutil


UPLOAD_DIR = "/app/backend/uploads/store"
os.makedirs(UPLOAD_DIR, exist_ok=True)


def register(router, db, get_current_user, helpers):
    now = helpers["now"]
    strip_mongo = helpers["strip_mongo"]
    ensure_admin = helpers["ensure_admin"]
    validate_carousel_images = helpers["validate_carousel_images"]
    validate_faqs = helpers["validate_faqs"]
    DEFAULT_STORE_SETTINGS = helpers["DEFAULT_STORE_SETTINGS"]

    # ----------------------------------------------------------- STORE SETTINGS
    @router.get("/admin/store/settings")
    async def admin_get_store_settings(current_user: dict = Depends(get_current_user)):
        ensure_admin(current_user)
        doc = await db.store_settings.find_one({"_id": "store_settings"}) or {}
        merged = {**DEFAULT_STORE_SETTINGS, **{k: v for k, v in doc.items() if k != "_id"}}
        return {"settings": merged}

    @router.put("/admin/store/settings")
    async def admin_update_store_settings(data: dict, current_user: dict = Depends(get_current_user)):
        ensure_admin(current_user)
        allowed = {"razorpay_key_id", "razorpay_key_secret", "razorpay_enabled", "cod_enabled",
                   "hero_title", "hero_subtitle", "hero_cta", "hero_image",
                   "announcement_bar", "trust_badges", "offer_banner", "founder_note", "testimonials",
                   "home_carousel_images", "home_faqs", "product_faqs", "public_base_url"}
        updates = {k: v for k, v in (data or {}).items() if k in allowed}
        if "razorpay_key_secret" in updates and not updates["razorpay_key_secret"]:
            updates.pop("razorpay_key_secret")
        if "home_carousel_images" in updates:
            updates["home_carousel_images"] = validate_carousel_images(updates["home_carousel_images"])
        if "home_faqs" in updates:
            updates["home_faqs"] = validate_faqs(updates["home_faqs"], "home_faqs")
        if "product_faqs" in updates:
            updates["product_faqs"] = validate_faqs(updates["product_faqs"], "product_faqs")
        if "public_base_url" in updates:
            url = (updates["public_base_url"] or "").strip().rstrip("/")
            if url and not (url.startswith("http://") or url.startswith("https://")):
                raise HTTPException(400, "public_base_url must start with http:// or https://")
            updates["public_base_url"] = url
        if updates:
            await db.store_settings.update_one(
                {"_id": "store_settings"},
                {"$set": {**updates, "updated_at": now()}},
                upsert=True,
            )
        return {"ok": True}

    # ----------------------------------------------------------- PRODUCT CRUD
    @router.get("/admin/store/products")
    async def admin_list_products(current_user: dict = Depends(get_current_user)):
        ensure_admin(current_user)
        out = []
        async for p in db.store_products.find().sort("created_at", -1):
            out.append(strip_mongo(p))
        return {"products": out}

    @router.post("/admin/store/products")
    async def admin_create_product(data: dict, current_user: dict = Depends(get_current_user)):
        ensure_admin(current_user)
        if not data.get("name"):
            raise HTTPException(400, "Product name is required")
        doc = {
            "id": "prod-" + uuid.uuid4().hex[:8],
            "name": data["name"].strip(),
            "tagline": data.get("tagline", ""),
            "short_desc": data.get("short_desc", ""),
            "long_desc": data.get("long_desc", ""),
            "ingredients": data.get("ingredients", ""),
            "how_to_use": data.get("how_to_use", ""),
            "benefits": data.get("benefits") or [],
            "price": int(data.get("price", 0) or 0),
            "mrp": int(data.get("mrp", 0) or 0),
            "image": data.get("image", ""),
            "gallery": data.get("gallery") or [],
            "badges": data.get("badges") or [],
            "size": data.get("size", ""),
            "faqs": data.get("faqs") or [],
            "is_combo": bool(data.get("is_combo")),
            "combo_items": data.get("combo_items") or [],
            "stock": int(data.get("stock", 100) or 100),
            "active": bool(data.get("active", True)),
            "rating": float(data.get("rating", 4.8) or 4.8),
            "review_count": int(data.get("review_count", 0) or 0),
            "created_at": now(),
            "updated_at": now(),
        }
        await db.store_products.insert_one(doc)
        return {"product": strip_mongo(doc)}

    @router.put("/admin/store/products/{pid}")
    async def admin_update_product(pid: str, data: dict, current_user: dict = Depends(get_current_user)):
        ensure_admin(current_user)
        allowed = {"name", "tagline", "short_desc", "long_desc", "ingredients", "how_to_use", "benefits",
                   "price", "mrp", "image", "gallery", "badges", "size", "faqs", "is_combo", "combo_items",
                   "stock", "active", "rating", "review_count"}
        updates = {k: v for k, v in (data or {}).items() if k in allowed}
        if updates:
            updates["updated_at"] = now()
            await db.store_products.update_one({"id": pid}, {"$set": updates})
        return {"ok": True}

    @router.delete("/admin/store/products/{pid}")
    async def admin_delete_product(pid: str, current_user: dict = Depends(get_current_user)):
        ensure_admin(current_user)
        await db.store_products.delete_one({"id": pid})
        return {"ok": True}

    # ----------------------------------------------------------- IMAGE UPLOAD
    @router.post("/admin/store/upload-image")
    async def admin_upload_image(file: UploadFile = File(...), current_user: dict = Depends(get_current_user)):
        ensure_admin(current_user)
        if not file.content_type or not file.content_type.startswith("image/"):
            raise HTTPException(400, "Only image files are allowed")
        ext = (file.filename or "img").split(".")[-1][:6].lower() or "png"
        name = f"{uuid.uuid4().hex[:12]}.{ext}"
        dest = os.path.join(UPLOAD_DIR, name)
        with open(dest, "wb") as f:
            shutil.copyfileobj(file.file, f)
        return JSONResponse({"url": f"/api/store-assets/{name}", "filename": name})
