<div align="center">

# 🛍️ E-Commerce API

### *Complete Backend Solution for Modern E-commerce*

[![Django](https://img.shields.io/badge/Django-092E20?style=for-the-badge&logo=django&logoColor=white)](https://www.djangoproject.com/)
[![DRF](https://img.shields.io/badge/DRF-ff1709?style=for-the-badge&logo=django&logoColor=white)](https://www.django-rest-framework.org/)
[![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-316192?style=for-the-badge&logo=postgresql&logoColor=white)](https://www.postgresql.org/)
[![Redis](https://img.shields.io/badge/Redis-DC382D?style=for-the-badge&logo=redis&logoColor=white)](https://redis.io/)
[![Celery](https://img.shields.io/badge/Celery-37814A?style=for-the-badge&logo=celery&logoColor=white)](https://docs.celeryq.dev/)
[![JWT](https://img.shields.io/badge/JWT-000000?style=for-the-badge&logo=jsonwebtokens&logoColor=white)](https://jwt.io/)
[![Docker](https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker&logoColor=white)](https://www.docker.com/)
[![Git](https://img.shields.io/badge/Git-F05032?style=for-the-badge&logo=git&logoColor=white)](https://git-scm.com/)

</div>


---

## 📌 Project Overview

A **production-ready E-commerce Backend API** built with Django REST Framework, featuring complete shopping cart functionality, order management, user authentication with JWT, email verification, Celery for background tasks, Redis for caching, and PostgreSQL for database.

---

## 🛠️ Tech Stack

### Backend Core
| Technology | Icon | Purpose |
|------------|------|---------|
| **Django** | <img src="https://img.shields.io/badge/Django-092E20?style=flat&logo=django&logoColor=white" height="25"> | Web Framework |
| **Django REST** | <img src="https://img.shields.io/badge/DRF-ff1709?style=flat&logo=django&logoColor=white" height="25"> | API Development |
| **Python** | <img src="https://img.shields.io/badge/Python-3776AB?style=flat&logo=python&logoColor=white" height="25"> | Programming Language |

### Database & Cache
| Technology | Icon | Purpose |
|------------|------|---------|
| **PostgreSQL** | <img src="https://img.shields.io/badge/PostgreSQL-316192?style=flat&logo=postgresql&logoColor=white" height="25"> | Primary Database |
| **Redis** | <img src="https://img.shields.io/badge/Redis-DC382D?style=flat&logo=redis&logoColor=white" height="25"> | Cache & Message Broker |

### Task Queue
| Technology | Icon | Purpose |
|------------|------|---------|
| **Celery** | <img src="https://img.shields.io/badge/Celery-37814A?style=flat&logo=celery&logoColor=white" height="25"> | Background Tasks |
| **Redis** | <img src="https://img.shields.io/badge/Redis-DC382D?style=flat&logo=redis&logoColor=white" height="25"> | Message Broker |

### Authentication
| Technology | Icon | Purpose |
|------------|------|---------|
| **JWT** | <img src="https://img.shields.io/badge/JWT-000000?style=flat&logo=jsonwebtokens&logoColor=white" height="25"> | Token Authentication |

### DevOps & Tools
| Technology | Icon | Purpose |
|------------|------|---------|
| **Docker** | <img src="https://img.shields.io/badge/Docker-2496ED?style=flat&logo=docker&logoColor=white" height="25"> | Containerization |
| **Git** | <img src="https://img.shields.io/badge/Git-F05032?style=flat&logo=git&logoColor=white" height="25"> | Version Control |
| **Postman** | <img src="https://img.shields.io/badge/Postman-FF6C37?style=flat&logo=postman&logoColor=white" height="25"> | API Testing |

---


## 🎯 Features Overview

| Category | Features |
|----------|----------|
| **🔐 Authentication** | JWT Token Auth, User Registration, Email Verification, Password Reset |
| **📦 Product Management** | Products CRUD, Categories, Search, Filters, Pagination |
| **🛒 Shopping Cart** | Add/Remove Items, Update Quantity, Cart Summary, Price Calculation |
| **📋 Order Management** | Checkout, Order History, Order Status Tracking, Cancel Order |
| **⚡ Background Tasks** | Email Sending (Celery), Daily Reports, Cache Management |
| **🛡️ Security** | Rate Limiting, CORS, Secure Headers, Input Validation, SQL Injection Protection |
| **📧 Email System** | Welcome Email, Order Confirmation, Daily Reports (HTML) |
| **💾 Caching** | Product List Cache, Cart Cache, Session Cache (Redis) |

---

## 🚀 Quick Start

### Prerequisites

```bash
🐍 Python 3.10+
🐘 PostgreSQL 14+
📦 Redis 7.0+
🐙 Git


django_ecommerce_api/
├── 🐍 manage.py
├── 📦 requirements.txt
├── 🔐 .env
├── 📁 cl/                          # Project Config
│   ├── __init__.py
│   ├── celery.py
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── 📁 apps/
│   ├── 👤 accounts/                # User Authentication
│   │   ├── models.py
│   │   ├── serializers.py
│   │   ├── tasks.py
│   │   └── views.py
│   ├── 📦 products/                # Product Management
│   │   ├── models.py
│   │   ├── serializers.py
│   │   └── views.py
│   └── 🛒 orders/                  # Cart & Order
│       ├── models.py
│       ├── serializers.py
│       ├── tasks.py
│       └── views.py
├── 📁 core/                        # Core Utilities
├── 📁 templates/                   # Email Templates
├── 📁 static/
├── 📁 media/
└── 📁 logs/


📡 API Endpoints
Method	Endpoint	Description	Auth
POST	/api/auth/register/	User Registration	❌
POST	/api/auth/login/	User Login	❌
POST	/api/auth/verify-email/	Email Verification	❌
POST	/api/auth/logout/	Logout	✅
GET	/api/products/	List Products	❌
GET	/api/products/{slug}/	Product Details	❌
GET	/api/cart/	View Cart	✅
POST	/api/cart/add/	Add to Cart	✅
POST	/api/cart/remove/	Remove from Cart	✅
POST	/api/cart/checkout/	Checkout	✅
GET	/api/orders/	Order History	✅
POST	/api/orders/{id}/cancel/	Cancel Order	✅
GET	/api/docs/	Swagger Documentation	❌
