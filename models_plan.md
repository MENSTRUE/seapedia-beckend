# SEAPEDIA - Django Models Plan

## Core Models

### User & Roles (Level 1)
- User (extend AbstractUser)
  - username, email, password (hashed)
- Role: ADMIN, SELLER, BUYER, DRIVER
- UserRole (M2M user <-> role)
- UserSession (active_role per session)

### Store (Level 2)
- Store
  - seller (FK User)
  - name (unique)
  - description
  - created_at

### Product (Level 2)
- Product
  - store (FK Store)
  - name, description
  - price (Decimal)
  - stock (Integer)
  - created_at, updated_at

### Review (Level 1)
- AppReview
  - reviewer_name
  - rating (1-5)
  - comment
  - user (FK User, nullable)
  - created_at

### Wallet (Level 3)
- Wallet
  - buyer (FK User, unique)
  - balance (Decimal)
- WalletTransaction
  - wallet (FK)
  - amount, type (TOPUP/DEBIT/REFUND)
  - description
  - created_at

### Address (Level 3)
- DeliveryAddress
  - buyer (FK User)
  - label, street, city, province
  - is_default

### Cart (Level 3)
- Cart
  - buyer (FK User, unique)
  - store (FK Store, nullable) -- single store rule
- CartItem
  - cart (FK)
  - product (FK)
  - quantity

### Order (Level 3+)
- Order
  - buyer (FK User)
  - store (FK Store)
  - address (FK DeliveryAddress)
  - delivery_method: INSTANT/NEXT_DAY/REGULAR
  - subtotal, discount_amount, delivery_fee, tax, total
  - voucher (FK, nullable)
  - promo (FK, nullable)
  - current_status
  - created_at
- OrderItem
  - order (FK)
  - product (FK)
  - product_name (snapshot)
  - price (snapshot)
  - quantity
- OrderStatusHistory
  - order (FK)
  - status: SEDANG_DIKEMAS/MENUNGGU_PENGIRIM/SEDANG_DIKIRIM/PESANAN_SELESAI/DIKEMBALIKAN
  - timestamp
  - note

### Discount (Level 4)
- Voucher
  - code (unique)
  - discount_type: PERCENT/FIXED
  - discount_value
  - expiry_date
  - max_usage, used_count
  - created_by (FK User Admin)
- Promo
  - code (unique)
  - discount_type: PERCENT/FIXED
  - discount_value
  - expiry_date
  - created_by (FK User Admin)

### Delivery Job (Level 5)
- DeliveryJob
  - order (FK, unique)
  - driver (FK User, nullable)
  - status: AVAILABLE/TAKEN/COMPLETED
  - taken_at, completed_at
  - earning (Decimal)

### SellerIncome (Level 4)
- SellerIncome
  - seller (FK User)
  - order (FK)
  - amount
  - reversed (Boolean)
  - created_at
