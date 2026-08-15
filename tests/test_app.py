def test_index_returns_200(client):
    response = client.get("/")
    assert response.status_code == 200


def test_unknown_route_returns_404(client):
    response = client.get("/pagina-inexistente")
    assert response.status_code == 404
