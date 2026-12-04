from fastapi import HTTPException
from sqlalchemy import select
from app.config.products import DEDUCTIBLE, DAYS
from app.models.product import InsuranceProduct, Product
from app.models.user import CartItem, User
from app.utils.helpers import money

def offer(db, product_id):
    product = db.get(Product, product_id)
    if product is None:
        raise HTTPException(404, "Товар не найден.")
    plan = db.get(InsuranceProduct, product.insurance_id)
    limit = min(product.price, plan.limit)
    return dict(id=product.id, name=product.name, price=product.price, category=product.category,
                premium=plan.premium, limit=limit, terms=plan.terms, explanation=[
                    f"За {money(plan.premium)} получаете защиту на {DAYS} дней от случайного падения и пролива жидкости.",
                    f"Мы учитываем подтверждённый ущерб в пределах {money(limit)} и вычитаем {money(DEDUCTIBLE)}.",
                    "Кража, потеря, износ и заводской дефект исключены.",
                ])

def catalog(db):
    return [offer(db, sku) for sku in db.scalars(select(Product.id).order_by(Product.id))]

def ensure_user(db, user_id):
    if db.get(User, user_id) is None:
        db.add(User(id=user_id))
        db.flush()

def cart(db, user_id):
    ids = db.scalars(select(CartItem.product_id).where(CartItem.user_id == user_id)
                     .order_by(CartItem.product_id))
    return [offer(db, sku) for sku in ids]

def change_cart(db, user_id, sku, add):
    db.connection().exec_driver_sql("BEGIN IMMEDIATE")
    item = db.get(CartItem, (user_id, sku))
    if add and item is None:
        offer(db, sku)
        ensure_user(db, user_id)
        db.add(CartItem(user_id=user_id, product_id=sku))
    if not add and item is not None:
        db.delete(item)
    db.commit()
    return cart(db, user_id)
