"""Tests for REST API endpoints."""

import pytest
from httpx import AsyncClient

from src.models import AdminUser, Business, Contact


class TestAuth:
    @pytest.mark.asyncio
    async def test_admin_login_success(self, client: AsyncClient, admin_user: AdminUser):
        resp = await client.post("/api/v1/auth/admin/login", json={
            "username": "testadmin",
            "password": "testpass",
        })
        assert resp.status_code == 200
        data = resp.json()
        assert "access_token" in data
        assert "refresh_token" in data
        assert data["user"]["username"] == "testadmin"

    @pytest.mark.asyncio
    async def test_admin_login_wrong_password(self, client: AsyncClient, admin_user: AdminUser):
        resp = await client.post("/api/v1/auth/admin/login", json={
            "username": "testadmin",
            "password": "wrongpass",
        })
        assert resp.status_code == 401

    @pytest.mark.asyncio
    async def test_admin_unauthorized_without_token(self, client: AsyncClient):
        resp = await client.get("/api/v1/admin/dashboard/stats")
        assert resp.status_code == 403  # No auth header


class TestAdminEndpoints:
    @pytest.mark.asyncio
    async def test_dashboard_stats(self, client: AsyncClient, admin_token: str):
        resp = await client.get(
            "/api/v1/admin/dashboard/stats",
            headers={"Authorization": f"Bearer {admin_token}"},
        )
        assert resp.status_code == 200
        data = resp.json()
        assert "total_businesses" in data
        assert "charts" in data

    @pytest.mark.asyncio
    async def test_businesses_list(self, client: AsyncClient, admin_token: str, sample_business: Business):
        resp = await client.get(
            "/api/v1/admin/businesses",
            headers={"Authorization": f"Bearer {admin_token}"},
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["total"] >= 1
        assert len(data["items"]) >= 1

    @pytest.mark.asyncio
    async def test_system_health(self, client: AsyncClient, admin_token: str):
        resp = await client.get(
            "/api/v1/admin/system/health",
            headers={"Authorization": f"Bearer {admin_token}"},
        )
        assert resp.status_code == 200
        data = resp.json()
        assert "database" in data
        assert "redis" in data


class TestOwnerEndpoints:
    @pytest.mark.asyncio
    async def test_owner_dashboard(self, client: AsyncClient, owner_token: str):
        resp = await client.get(
            "/api/v1/owner/dashboard",
            headers={"Authorization": f"Bearer {owner_token}"},
        )
        assert resp.status_code == 200
        data = resp.json()
        assert "business_name" in data
        assert "today" in data

    @pytest.mark.asyncio
    async def test_owner_transactions_list(self, client: AsyncClient, owner_token: str):
        resp = await client.get(
            "/api/v1/owner/transactions",
            headers={"Authorization": f"Bearer {owner_token}"},
        )
        assert resp.status_code == 200
        data = resp.json()
        assert "items" in data
        assert "total" in data

    @pytest.mark.asyncio
    async def test_owner_contacts_list(self, client: AsyncClient, owner_token: str):
        resp = await client.get(
            "/api/v1/owner/contacts",
            headers={"Authorization": f"Bearer {owner_token}"},
        )
        assert resp.status_code == 200

    @pytest.mark.asyncio
    async def test_owner_products_list(self, client: AsyncClient, owner_token: str):
        resp = await client.get(
            "/api/v1/owner/products",
            headers={"Authorization": f"Bearer {owner_token}"},
        )
        assert resp.status_code == 200

    @pytest.mark.asyncio
    async def test_owner_settings(self, client: AsyncClient, owner_token: str):
        resp = await client.get(
            "/api/v1/owner/settings",
            headers={"Authorization": f"Bearer {owner_token}"},
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["business_name"] == "Test Store"

    @pytest.mark.asyncio
    async def test_owner_settings_update(self, client: AsyncClient, owner_token: str):
        resp = await client.put(
            "/api/v1/owner/settings",
            headers={"Authorization": f"Bearer {owner_token}"},
            json={"business_name": "Updated Store"},
        )
        assert resp.status_code == 200
        assert resp.json()["business_name"] == "Updated Store"

    @pytest.mark.asyncio
    async def test_owner_credit_report(self, client: AsyncClient, owner_token: str, sample_contact: Contact):
        resp = await client.get(
            "/api/v1/owner/reports/credit",
            headers={"Authorization": f"Bearer {owner_token}"},
        )
        assert resp.status_code == 200
        data = resp.json()
        assert "customers_who_owe" in data
        assert "total_receivable" in data

    @pytest.mark.asyncio
    async def test_owner_create_contact(self, client: AsyncClient, owner_token: str):
        resp = await client.post(
            "/api/v1/owner/contacts",
            headers={"Authorization": f"Bearer {owner_token}"},
            json={"name": "New Customer", "contact_type": "customer"},
        )
        assert resp.status_code == 200
        assert resp.json()["name"] == "New Customer"

    @pytest.mark.asyncio
    async def test_owner_create_product(self, client: AsyncClient, owner_token: str):
        resp = await client.post(
            "/api/v1/owner/products",
            headers={"Authorization": f"Bearer {owner_token}"},
            json={"name": "Test Product", "selling_price": 50000, "unit": "piece"},
        )
        assert resp.status_code == 200
        assert resp.json()["name"] == "Test Product"
