from collections import Counter
from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.orm import Session, joinedload

from backend.database import get_db
from backend.models.cart import CartItem
from backend.models.order import Order, OrderItem
from backend.models.product import Product
from backend.models.user import User
from backend.schemas.order import OrderCreate, OrderResponse
from backend.schemas.order_extended import OrderExtended
from backend.utils.dependencies import get_current_user

router = APIRouter(prefix="/orders", tags=["Orders"])


class PaymentRequest(BaseModel):
    payment_method: str


@router.post("/", response_model=OrderResponse, status_code=status.HTTP_201_CREATED)
def create_order(
    order_data: OrderCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Create an order. Prices always come from the database, never the
    client, so a tampered request cannot set its own total."""
    if not order_data.items:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Order harus memiliki minimal 1 item",
        )

    quantities = Counter()
    for item in order_data.items:
        if item.quantity <= 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Quantity harus lebih dari 0",
            )
        quantities[item.product_id] += item.quantity

    lines = []
    total_amount = 0.0
    for product_id, quantity in quantities.items():
        product = db.query(Product).filter(Product.id == product_id).first()
        if not product:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Produk ID {product_id} tidak ditemukan",
            )
        if product.stock < quantity:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Stok {product.name} tidak cukup. Tersedia: {product.stock}",
            )
        total_amount += product.price * quantity
        lines.append((product, quantity))

    new_order = Order(
        buyer_id=current_user.id,
        total_amount=total_amount,
        shipping_address=order_data.shipping_address,
        status="pending",
    )
    db.add(new_order)
    db.flush()

    for product, quantity in lines:
        db.add(
            OrderItem(
                order_id=new_order.id,
                product_id=product.id,
                quantity=quantity,
                price=product.price,
            )
        )
        product.stock -= quantity

    # Ordered items leave the cart.
    db.query(CartItem).filter(
        CartItem.user_id == current_user.id,
        CartItem.product_id.in_(list(quantities)),
    ).delete(synchronize_session=False)

    db.commit()
    db.refresh(new_order)
    return new_order


@router.get("/", response_model=List[OrderResponse])
def get_my_orders(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return (
        db.query(Order)
        .options(joinedload(Order.items))
        .filter(Order.buyer_id == current_user.id)
        .order_by(Order.created_at.desc())
        .all()
    )


@router.get("/extended/all", response_model=List[OrderExtended])
def get_orders_with_products(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return (
        db.query(Order)
        .filter(Order.buyer_id == current_user.id)
        .order_by(Order.created_at.desc())
        .all()
    )


@router.get("/{order_id}", response_model=OrderResponse)
def get_order_detail(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    order = (
        db.query(Order)
        .options(joinedload(Order.items))
        .filter(Order.id == order_id, Order.buyer_id == current_user.id)
        .first()
    )
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order tidak ditemukan",
        )
    return order


@router.post("/{order_id}/pay", status_code=status.HTTP_200_OK)
def pay_order(
    order_id: int,
    payment_data: PaymentRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Simulated payment: marks a pending order as paid. No real money moves."""
    order = (
        db.query(Order)
        .filter(Order.id == order_id, Order.buyer_id == current_user.id)
        .first()
    )
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order tidak ditemukan",
        )
    if order.status != "pending":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Order tidak bisa dibayar. Status saat ini: {order.status}",
        )
    order.status = "paid"
    db.commit()
    db.refresh(order)
    return {
        "message": "Pembayaran simulasi berhasil",
        "order_id": order_id,
        "status": order.status,
        "payment_method": payment_data.payment_method,
    }
