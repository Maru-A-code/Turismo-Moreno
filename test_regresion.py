def test_pagina_principal_existe():
    import os
    assert os.path.exists("index.html")

def test_titulo_turismo_moreno():
    with open("index.html", "r", encoding="utf-8") as f:
        texto = f.read()
        assert "Turismo Moreno" in texto
