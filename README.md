# SEAPEDIA Backend API

E-commerce marketplace dengan 4 role: Admin, Seller, Buyer, Driver.

## Setup & Menjalankan Project

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Jalankan migrasi database
python manage.py migrate

# 3. Isi demo data (wajib dijalankan manual)
python manage.py seed

# 4. Jalankan server
python manage.py runserver
```

> **Catatan:** Seed data TIDAK otomatis terbuat saat migrate.
> Wajib jalankan `python manage.py seed` secara terpisah setelah migrate.

---

## Demo Accounts (setelah menjalankan seed)

| Role   | Username | Password     | Keterangan             |
|--------|----------|--------------|------------------------|
| Admin  | admin    | admin123456  | Akses penuh            |
| Seller | seller1  | seller123456 | Punya toko demo        |
| Buyer  | buyer1   | buyer123456  | Wallet Rp500.000       |
| Driver | driver1  | driver123456 | Siap ambil job         |

Demo voucher: `DISKON10` (diskon 10%)
Demo promo: `PROMO50K` (diskon Rp50.000)

---

## Role System

Setiap request ke protected endpoint harus menyertakan 2 header:

```
Authorization: Bearer <access_token>
X-Active-Role: SELLER | BUYER | DRIVER | ADMIN
```

---

## Single Store Checkout

Cart hanya bisa berisi produk dari 1 toko. Jika menambah produk dari toko lain,
sistem menolak dan meminta cart dikosongkan dulu.

---

## Checkout Calculation

```
subtotal       = sum(price * qty)
discount       = dari voucher + promo (bisa kombinasi)
after_discount = subtotal - discount
tax            = after_discount * 12%   ← PPN 12%
total          = after_discount + tax + delivery_fee
```

---

## Delivery Methods & Fees

| Method   | Fee       | SLA    |
|----------|-----------|--------|
| INSTANT  | Rp25.000  | 1 hari |
| NEXT_DAY | Rp15.000  | 2 hari |
| REGULAR  | Rp9.000   | 5 hari |

---

## Driver Earning

Driver mendapat 70% dari delivery fee order yang diambil.

---

## Overdue Handling

Admin trigger simulate day via:
```
POST /api/auth/admin/simulate-day/
Body: { "days": 1 }
Header: X-Active-Role: ADMIN
```
Sistem otomatis refund buyer, reverse seller income, restore stock untuk order overdue.

---

## Security

- Password hashed dengan Django PBKDF2
- JWT dengan blacklist saat logout
- Role-based access via `X-Active-Role` header, diverifikasi server-side
- XSS prevention via `html.escape()` di review comments
- SQL Injection aman via Django ORM (parameterized queries)

---

## API Endpoints

| Method    | Endpoint                                  | Role    | Keterangan              |
|-----------|-------------------------------------------|---------|-------------------------|
| POST      | /api/auth/register/                       | Public  | Register                |
| POST      | /api/auth/login/                          | Public  | Login                   |
| POST      | /api/auth/logout/                         | Auth    | Logout                  |
| GET       | /api/auth/profile/                        | Auth    | Profile                 |
| POST      | /api/auth/add-role/                       | Auth    | Tambah role ke akun     |
| POST      | /api/auth/token/refresh/                  | Auth    | Refresh token           |
| GET       | /api/products/                            | Public  | List produk             |
| GET       | /api/products/<id>/                       | Public  | Detail produk           |
| GET       | /api/products/stores/<id>/                | Public  | Detail toko             |
| GET/POST  | /api/products/seller/store/               | Seller  | Manage toko             |
| GET/POST  | /api/products/seller/products/            | Seller  | List & buat produk      |
| GET/PUT/DELETE | /api/products/seller/products/<id>/  | Seller  | Edit & hapus produk     |
| GET/POST  | /api/reviews/                             | Public  | App reviews             |
| GET       | /api/wallet/                              | Buyer   | Info wallet             |
| POST      | /api/wallet/topup/                        | Buyer   | Top up wallet           |
| GET/DELETE| /api/orders/cart/                         | Buyer   | Lihat & clear cart      |
| POST      | /api/orders/cart/items/                   | Buyer   | Tambah item ke cart     |
| PUT/DELETE| /api/orders/cart/items/<id>/              | Buyer   | Update/hapus item cart  |
| POST      | /api/orders/checkout/preview/             | Buyer   | Preview total checkout  |
| POST      | /api/orders/checkout/                     | Buyer   | Checkout                |
| GET       | /api/orders/buyer/orders/                 | Buyer   | Riwayat order           |
| GET       | /api/orders/buyer/orders/<id>/            | Buyer   | Detail order            |
| GET/POST  | /api/orders/addresses/                    | Buyer   | Manage alamat           |
| GET       | /api/orders/seller/orders/                | Seller  | Incoming orders         |
| POST      | /api/orders/seller/orders/<id>/process/   | Seller  | Proses order            |
| GET       | /api/orders/seller/income/                | Seller  | Laporan income          |
| GET/POST  | /api/orders/admin/vouchers/               | Admin   | Manage voucher          |
| GET/POST  | /api/orders/admin/promos/                 | Admin   | Manage promo            |
| GET       | /api/delivery/jobs/                       | Driver  | Job tersedia            |
| POST      | /api/delivery/jobs/<id>/take/             | Driver  | Ambil job               |
| POST      | /api/delivery/jobs/<id>/complete/         | Driver  | Selesaikan job          |
| GET       | /api/delivery/history/                    | Driver  | Riwayat job             |
| GET       | /api/delivery/earnings/                   | Driver  | Total earnings          |
| GET       | /api/auth/admin/dashboard/                | Admin   | Dashboard monitoring    |
| POST      | /api/auth/admin/simulate-day/             | Admin   | Simulasi hari overdue   |
