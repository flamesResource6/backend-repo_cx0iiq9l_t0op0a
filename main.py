import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
from bson import ObjectId

from database import db, create_document, get_documents
from schemas import Product, Order, Subscription

app = FastAPI(title="iris & fantasia API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Utility
class ObjectIdStr(BaseModel):
    id: str


def oid(id_str: str) -> ObjectId:
    try:
        return ObjectId(id_str)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid id")


@app.get("/")
def root():
    return {"brand": "iris & fantasia", "status": "ok"}


@app.get("/test")
def test_database():
    response = {
        "backend": "✅ Running",
        "database": "❌ Not Available",
        "database_url": "✅ Set" if os.getenv("DATABASE_URL") else "❌ Not Set",
        "database_name": "✅ Set" if os.getenv("DATABASE_NAME") else "❌ Not Set",
        "connection_status": "Not Connected",
        "collections": []
    }
    try:
        if db is not None:
            response["database"] = "✅ Available"
            response["connection_status"] = "Connected"
            try:
                collections = db.list_collection_names()
                response["collections"] = collections[:10]
                response["database"] = "✅ Connected & Working"
            except Exception as e:
                response["database"] = f"⚠️  Connected but Error: {str(e)[:50]}"
        else:
            response["database"] = "⚠️  Available but not initialized"
    except Exception as e:
        response["database"] = f"❌ Error: {str(e)[:50]}"
    return response


# Catalog endpoints
@app.get("/api/products", response_model=List[Product])
def list_products(category: Optional[str] = None):
    q = {}
    if category:
        q["category"] = category
    docs = get_documents("product", q)
    # Convert ObjectId and ensure keys exist
    for d in docs:
        d["id"] = str(d.get("_id"))
        d.pop("_id", None)
    return docs


@app.get("/api/products/{slug}", response_model=Product)
def get_product_by_slug(slug: str):
    docs = get_documents("product", {"slug": slug})
    if not docs:
        raise HTTPException(status_code=404, detail="Product not found")
    d = docs[0]
    d["id"] = str(d.get("_id"))
    d.pop("_id", None)
    return d


# Cart/Checkout endpoints
@app.post("/api/orders")
def create_order(order: Order):
    order_id = create_document("order", order)
    # If items are unique, mark sold_out
    for item in order.items:
        try:
            db["product"].update_one({"_id": oid(item.product_id)}, {"$set": {"sold_out": True, "available": False}})
        except Exception:
            pass
    return {"order_id": order_id, "status": "received"}


# Newsletter
@app.post("/api/subscribe")
def subscribe(sub: Subscription):
    _id = create_document("subscription", sub)
    return {"id": _id, "message": "Subscribed"}


if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)
