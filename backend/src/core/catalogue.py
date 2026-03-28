"""Product catalogue and stock management."""

from dataclasses import dataclass
from difflib import SequenceMatcher
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.models import Product


@dataclass
class StockResult:
    product: Product
    new_stock: float
    is_low_stock: bool


def _normalize_product_name(name: str) -> str:
    return name.lower().strip()


async def add_product(
    business_id: UUID,
    name: str,
    selling_price_rupees: float,
    unit: str = "piece",
    current_stock: float = 0,
    purchase_price_rupees: float | None = None,
    low_stock_threshold: float | None = None,
    gst_rate: float = 0,
    db: AsyncSession = None,
) -> Product:
    """Add a new product."""
    product = Product(
        business_id=business_id,
        name=name,
        name_normalized=_normalize_product_name(name),
        selling_price=int(selling_price_rupees * 100),
        purchase_price=int(purchase_price_rupees * 100) if purchase_price_rupees else None,
        unit=unit,
        current_stock=current_stock,
        low_stock_threshold=low_stock_threshold,
        gst_rate=gst_rate,
    )
    db.add(product)
    await db.flush()
    return product


async def find_product(
    business_id: UUID, product_name: str, db: AsyncSession
) -> Product | list[Product] | None:
    """Fuzzy match product name."""
    normalized = _normalize_product_name(product_name)

    result = await db.execute(
        select(Product).where(
            Product.business_id == business_id, Product.is_active == True  # noqa: E712
        )
    )
    products = list(result.scalars().all())

    if not products:
        return None

    # Exact match
    for p in products:
        if p.name_normalized == normalized:
            return p

    # Contains match
    contains = [p for p in products if normalized in p.name_normalized or p.name_normalized in normalized]
    if len(contains) == 1:
        return contains[0]

    # Fuzzy match
    scored = []
    for p in products:
        ratio = SequenceMatcher(None, normalized, p.name_normalized).ratio()
        if ratio > 0.7:
            scored.append((p, ratio))

    scored.sort(key=lambda x: x[1], reverse=True)
    if len(scored) == 1:
        return scored[0][0]
    if len(scored) > 1:
        if scored[0][1] - scored[1][1] > 0.15:
            return scored[0][0]
        return [s[0] for s in scored[:5]]

    if len(contains) > 1:
        return contains[:5]

    return None


async def update_stock(
    business_id: UUID, product_name: str, quantity_change: float, db: AsyncSession
) -> StockResult | None:
    """Update stock. Positive = add, negative = deduct."""
    product = await find_product(business_id, product_name, db)
    if not product or isinstance(product, list):
        return None

    product.current_stock += quantity_change
    if product.current_stock < 0:
        product.current_stock = 0
    await db.flush()

    is_low = (
        product.low_stock_threshold is not None
        and product.current_stock <= product.low_stock_threshold
    )
    return StockResult(product=product, new_stock=product.current_stock, is_low_stock=is_low)


async def get_low_stock_products(business_id: UUID, db: AsyncSession) -> list[Product]:
    """All products where current_stock <= threshold."""
    result = await db.execute(
        select(Product).where(
            Product.business_id == business_id,
            Product.is_active == True,  # noqa: E712
            Product.low_stock_threshold.isnot(None),
            Product.current_stock <= Product.low_stock_threshold,
        )
    )
    return list(result.scalars().all())


async def get_price_list(business_id: UUID, db: AsyncSession) -> list[Product]:
    """All active products sorted by name."""
    result = await db.execute(
        select(Product)
        .where(Product.business_id == business_id, Product.is_active == True)  # noqa: E712
        .order_by(Product.name)
    )
    return list(result.scalars().all())


async def learn_product_from_transaction(
    business_id: UUID, product_name: str, unit_price_rupees: float, unit: str, db: AsyncSession
):
    """Auto-learn a product from a transaction if it doesn't exist."""
    existing = await find_product(business_id, product_name, db)
    if existing is None:
        await add_product(
            business_id, product_name, unit_price_rupees, unit=unit, db=db
        )
