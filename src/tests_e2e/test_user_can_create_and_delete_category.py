import pytest
from rest_framework import status
from rest_framework.test import APIClient


@pytest.mark.django_db
class TestCreateAndDeleteCategory:
    def test_user_can_create_and_delete_category(
        self, authenticated_api_client: APIClient
    ):
        api_client = authenticated_api_client

        # Verifica que lista esta vazia
        list_response = api_client.get("/api/categories/")
        assert list_response.data == {
            "data": [],
            "meta": {"current_page": 1, "per_page": 2, "total": 0},
        }

        # Criar uma categoria
        create_response = api_client.post(
            "/api/categories/",
            data={
                "name": "Movie",
                "description": "Movie description",
            },
        )
        assert create_response.status_code == status.HTTP_201_CREATED
        created_category_id = create_response.data["id"]

        # Verifica que categoria criada aparece na listagem
        list_response = api_client.get("/api/categories/")
        assert list_response.status_code == status.HTTP_200_OK
        assert list_response.data == {
            "data": [
                {
                    "id": created_category_id,
                    "name": "Movie",
                    "description": "Movie description",
                    "is_active": True,
                }
            ],
            "meta": {"current_page": 1, "per_page": 2, "total": 1},
        }

        # Deleta categoria
        delete_response = api_client.delete(f"/api/categories/{created_category_id}/")
        assert delete_response.status_code == status.HTTP_204_NO_CONTENT

        # Verifica que categoria deletada não esta na lista
        list_response = api_client.get("/api/categories/")
        assert list_response.data == {
            "data": [],
            "meta": {"current_page": 1, "per_page": 2, "total": 0},
        }
