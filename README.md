# drf-api-learning

Learning project on Django REST Framework (BugBytes base), extended with
caching, throttling, async tasks and Docker. 27 commits, 2026-11-10 → 2026-12-10.

## Overview

- Django 5.1 + DRF 3.15, Python 3.13
- 4 models: User (custom AbstractUser), Product, Order (UUID pk), OrderItem (through table)
- 5 views: 3 generic views, 1 APIView, 1 ModelViewSet
- 6 serializers (+1 nested): User, Product, OrderItem, OrderCreate (nested OrderItemCreate), Order, ProductInfo
- ~740 lines of Python, 46 pinned dependencies

## Endpoints

- `products/` GET (public, cached 15 min) / POST (admin)
- `products/<id>/` GET (public) / PUT, PATCH, DELETE (admin)
- `products/info/` GET: count, max price, product list (APIView)
- `users/` GET
- `orders/` + `orders/<id>/` full CRUD via router (auth required, staff sees all, users see their own)
- `api/token/` + `api/token/refresh/` JWT (simplejwt)
- `api/schema/` + `swagger-ui/` + `redoc/` OpenAPI docs (drf-spectacular)
- `silk/` profiling, `admin/`

## What was developed

Serializers & views

- nested serializers, SerializerMethodField, model properties (`in_stock`, `item_subtotal`, `total_price`)
- aggregated data (`ProductInfoSerializer`), serializer subclasses
- `validate_price`, `get_serializer_class()` switching on create/update
- nested create() / update() wrapped in database transactions
- owner set automatically on POST; PATCH cannot reassign owner

Filtering & pagination

- django-filter: 2 FilterSets (`ProductFilter`, `OrderFilter`); iexact/icontains, exact/lt/gt/range
- DRF SearchFilter & OrderingFilter
- custom `InStockFilterBackend`
- PageNumberPagination (page size 2), disabled per view

Auth & permissions

- JWT + session authentication
- dynamic permissions per method (AllowAny / IsAdminUser / IsAuthenticated)
- admin vs normal user queryset on orders

Caching (Redis + django-redis)

- `cache_page` + `vary_on_headers` on product and order lists
- 3 signal receivers for cache invalidation (`post_save` / `post_delete`)

Throttling

- 2 custom classes (`BurstRateThrottle`, `SustainedRateThrottle`)
- `AnonRateThrottle` active (5/min), `ScopedRateThrottle` on products (10/min)

Async tasks (Celery)

- 1 task: `send_order_confirmation_email`, `.delay()` on order creation
- Redis as broker and result backend, console email backend

Testing

- 4 tests (`APITestCase`): public GET, 401 on unauthenticated PUT/DELETE, 403 on DELETE by normal user, 204 on DELETE by admin
- `api.http.example` (REST Client) + Postman for manual testing

Docker

- Dockerfile (python:3.13-slim) + `django.sh` (migrate + runserver)
- `compose.yaml`: 4 services (web, celery worker, postgres 17, redis 8)
- healthchecks, persistent DB volume, code bind mount, config via `.env`
- sqlite → postgres (psycopg 3)

Tooling

- django-silk (query/view profiling), django-extensions, `models.dot`
- `populate_db` management command (admin user + sample products and orders)
