import asyncio
import unittest
from types import SimpleNamespace
from unittest.mock import patch
from uuid import uuid4

from fastapi.testclient import TestClient

from app.main import app
from app.modules.chat.router import get_chat_service
from app.modules.chat_thread.exceptions import ChatThreadNotFoundError
from app.modules.product.models import Product
from app.modules.product.router import get_product_service
from scripts import ingest_rag


class ProductServiceStub:
    async def list_products(self, category=None):
        return [
            Product(
                id=1,
                name="Product",
                clause_name="terms.pdf",
                category="medical",
                insurer="Insurer",
                image_url=None,
                description=None,
                min_premium=None,
                max_premium=None,
                target_group=None,
                highlights=None,
                status="active",
            )
        ]

    async def list_candidates(self, **kwargs):
        return []


class ChatServiceStub:
    async def ensure_thread_owned(self, user_id, thread_id):
        raise ChatThreadNotFoundError

    async def chat_stream(self, request):
        raise AssertionError("stream must not start for an unowned thread")
        yield


class ApiTests(unittest.TestCase):
    def setUp(self):
        app.dependency_overrides[get_product_service] = lambda: ProductServiceStub()
        app.dependency_overrides[get_chat_service] = lambda: ChatServiceStub()
        self.client = TestClient(app)

    def tearDown(self):
        app.dependency_overrides.clear()

    def test_product_response_supports_nullable_database_fields(self):
        response = self.client.get("/api/v1/products")

        self.assertEqual(response.status_code, 200)
        product = response.json()[0]
        self.assertIsNone(product["image_url"])
        self.assertIsNone(product["description"])
        self.assertIsNone(product["highlights"])

    def test_candidate_limit_is_validated_before_query(self):
        response = self.client.get(
            "/api/v1/products/candidates",
            params={"categories": "medical", "limit_per_category": -1},
        )

        self.assertEqual(response.status_code, 422)

    def test_chat_ownership_error_is_returned_before_sse_starts(self):
        response = self.client.post(
            "/api/v1/chat",
            headers={"x-user-id": "1"},
            json={"thread_id": str(uuid4()), "message": "hello"},
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json()["code"], "CHAT_THREAD_NOT_FOUND")


class RagIngestionTests(unittest.TestCase):
    def test_product_lookup_uses_repository_method(self):
        expected = [SimpleNamespace(id=1)]

        class SessionContext:
            async def __aenter__(self):
                return object()

            async def __aexit__(self, *_):
                return None

        class RepositoryStub:
            def __init__(self, session):
                self.session = session

            async def find_by_category(self):
                return expected

        with (
            patch.object(ingest_rag, "AsyncSessionFactory", SessionContext),
            patch.object(ingest_rag, "ProductRepository", RepositoryStub),
        ):
            products = asyncio.run(ingest_rag.find_all_products())

        self.assertEqual(products, expected)


if __name__ == "__main__":
    unittest.main()
