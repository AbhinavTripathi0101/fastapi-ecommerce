from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func
from app import models, schemas
from datetime import datetime
from fastapi import HTTPException, status  
from decimal import Decimal


# USER 

def create_user(db: Session, user: schemas.UserCreate):
    db_user = models.User(**user.model_dump())
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


def get_users(db: Session,skip: int = 0, limit: int = 100):
    return (db.query(models.User).offset(skip).limit(limit).all())


def get_user(db: Session, user_id: int):
    return db.query(models.User).filter(models.User.user_id == user_id).first()


def delete_user(db: Session, user_id: int):
    db_user = get_user(db, user_id)
    if db_user:
        db.delete(db_user)
        db.commit()
        return True
    return False


#  CATEGORY 

def create_category(db: Session, category: schemas.CategoryCreate):
    # Use model_dump() for compatibility with Pydantic v2
    db_cat = models.Category(**category.model_dump(exclude_none=True))
    db.add(db_cat)
    db.commit()
    db.refresh(db_cat)
    return db_cat


def get_categories(db: Session):
    return db.query(models.Category).all()

def delete_category(db: Session, category_id: int):
    """
    Deletes a category by ID if it exists.
    Returns the deleted category object or None if not found.
    """
    # Use .first() to get the object to delete
    db_category = db.query(models.Category).filter(models.Category.category_id == category_id).first()
    
    if db_category:
        db.delete(db_category)
        db.commit()
        # Return the object before it was deleted
        return db_category 
    return None


#  PRODUCT 

def create_product(db: Session, product: schemas.ProductCreate):

    if product.category_id is not None:
        category = db.query(models.Category).filter(
            models.Category.category_id == product.category_id
        ).first()

        if not category:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Category with ID {product.category_id} not found. Product cannot be created."
            )
        
    db_prod = models.Product(**product.model_dump())
    db.add(db_prod)
    db.commit()
    db.refresh(db_prod)
    return db_prod


def get_products(db: Session,skip: int = 0, limit: int = 100):
    return (db.query(models.Product).offset(skip).limit(limit).all())#implemented limit and skip

def delete_product(db: Session, product_id: int):
    """
    Deletes a product by ID if it exists.
    Returns the deleted product object or None if not found.
    """
    db_product = db.query(models.Product).filter(models.Product.product_id == product_id).first()
    
    if db_product:
        db.delete(db_product)
        db.commit()
        # Return the object before it was deleted for the API response
        return db_product 
    return None

# CART 


def get_carts_by_user_id(db: Session, user_id: int):
    #Fetch all carts (active/processed) for a specific user.
    return db.query(models.Cart).filter(models.Cart.user_id == user_id).all()

#kept it just 
def get_cart_by_user_id(db: Session, user_id: int):
   
    return (
        db.query(models.Cart)
        .options(joinedload(models.Cart.items).joinedload(models.CartItem.product))
        .filter(models.Cart.user_id == user_id, models.Cart.status == "active")
        .first()
    )

def create_cart(db: Session, cart: schemas.CartCreate):
    db_cart = models.Cart(**cart.model_dump(),status="active")
    db.add(db_cart)
    db.commit()
    db.refresh(db_cart)
    return db_cart

def get_cart(db: Session, cart_id: int):
    #Fetch a single cart by its ID 
    return db.query(models.Cart).filter(models.Cart.cart_id == cart_id).first()
'''
def get_carts(db: Session):
    return db.query(models.Cart).all()
'''

def delete_cart_by_user(db: Session, user_id: int):
    """
    Deletes the active cart associated with a user, along with all its items.
    Returns the deleted cart object (or None).
    """
    # Find the active cart for the user
    db_cart = db.query(models.Cart).filter(
        models.Cart.user_id == user_id,
        models.Cart.status == "active"
    ).first()
    
    if db_cart:
        db.delete(db_cart)
        db.commit()
        return db_cart
    return None


#  CART ITEM 

def create_cart_item(db: Session, item: schemas.CartItemCreate):
    db_item = models.CartItem(**item.model_dump())
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    return db_item


def get_cart_items_by_cart(db: Session, cart_id: int):
    return db.query(models.CartItem).filter(models.CartItem.cart_id == cart_id).all()

def delete_cart_item(db: Session, cart_item_id: int):   #cart_item deletion
    """Deletes a specific CartItem by its ID."""
    db_item = db.query(models.CartItem).filter(models.CartItem.cart_item_id == cart_item_id).first()
    if db_item:
        db.delete(db_item)
        db.commit()
        return db_item
    return None    


#  ORDER 

def create_order_from_cart(db: Session, user_id: int):
    # 1. Get the cart
    cart = get_cart_by_user_id(db, user_id)

    if not cart:
        # Returns None if cart does not exist or is inactive
        return None 

    #  Explicitly get cart items
    cart_items = get_cart_items_by_cart(db, cart.cart_id) 

    if not cart_items:
        # Returns None if cart exists but is empty
        return None 

    total_amount = Decimal('0.00') 

    # Calculate Total 
    for item in cart_items:
        # Convert unit_price (which comes from Numeric in DB) to Decimal for math
        # Ensures correct calculation regardless of float/string representations
        unit_price_decimal = Decimal(str(item.unit_price))
        item_total = unit_price_decimal * Decimal(item.quantity)
        total_amount += item_total

    db_order = models.Order(
        user_id=user_id,
        total_amount=total_amount, # Stored as Decimal
        status="pending",
        order_date=datetime.now(),
    )
    db.add(db_order)
    db.flush() 

    #  Create Order Items from Cart Items 
    order_items_list = []
    for cart_item in cart_items:
        unit_price_decimal = Decimal(str(cart_item.unit_price))
        item_total = unit_price_decimal * Decimal(cart_item.quantity)
        
        order_item = models.OrderItem(
            order_id=db_order.order_id,
            product_id=cart_item.product_id,
            quantity=cart_item.quantity,
            total_amount=item_total, # Stored as Decimal
        )
        order_items_list.append(order_item)

    db.add_all(order_items_list)

    #   Deactivate the Cart 
    cart.status = "processed"
    db.add(cart)

    #  Commit the Transaction 
    db.commit()
    db.refresh(db_order)
    return db_order


def get_orders(db: Session, user_id: int):
    
    #Retrieve all orders for a specific user.
    return db.query(models.Order).filter(models.Order.user_id == user_id).all()

def get_order_items_by_order(db: Session, order_id: int):
    #Retrieve all order items for a specific order.
    return db.query(models.OrderItem).filter(models.OrderItem.order_id == order_id).all()

def create_direct_order(db: Session, user_id: int, order_data: schemas.DirectOrderCreate):
   
    total_amount = Decimal('0.00')
    order_items_list = []

    # List to store product objects that need updating
    products_to_update = []

    #  Calculate Total and Prepare Order Items 
    for item_data in order_data.items:
        # Fetch the product to ensure it exists and get its price (optional, but good practice)
        product = db.query(models.Product).filter(models.Product.product_id == item_data.product_id).first()
        
        if not product:
             raise HTTPException(status_code=404, detail=f"Product with ID {item_data.product_id} not found.")

        if product.stock < item_data.quantity:
            raise HTTPException(
                status_code=400, 
                detail=f"Insufficient stock for product '{product.name}'. Available: {product.stock}"
            )
        
        unit_price_decimal = Decimal(str(item_data.unit_price))
        item_total = unit_price_decimal * Decimal(item_data.quantity)
        total_amount += item_total

        #  Prepare product for stock update AND prepare order item
        product.stock -= item_data.quantity  # REDUCE STOCK HERE
        products_to_update.append(product) # Add the modified product to the update list
        
        order_item = models.OrderItem(
            # order_id is set later after db.flush()
            product_id=item_data.product_id,
            quantity=item_data.quantity,
            total_amount=item_total,
        )
        order_items_list.append(order_item)

    if not order_items_list:
        return None # Return None if no items were provided

    #  Create the Order 
    db_order = models.Order(
        user_id=user_id,
        total_amount=total_amount,
        #status=order_data.status,
        status="pending",
        order_date=datetime.now(),
    )
    db.add(db_order)
    db.flush() # Flush to get db_order.order_id

    # Assign order_id and Add Order Items 
    for order_item in order_items_list:
        order_item.order_id = db_order.order_id

    db.add_all(order_items_list)
    db.commit()
    db.refresh(db_order)
    return db_order