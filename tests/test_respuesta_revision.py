"""El JSON de una revisión debe respetar su contrato antes de aprobarse."""
import unittest

from radar import fidelidad


class ClienteRespuesta:
    disponible = True

    def __init__(self, respuesta):
        self.respuesta = respuesta

    def pedir_json(self, *args, **kwargs):
        return self.respuesta


class PruebasContratoRevision(unittest.TestCase):
    def test_respuesta_sin_contrato_no_es_revision_aprobada(self):
        for respuesta in (None, [], {}, {"alertas": None}, {"alertas": "sin problemas"}):
            with self.subTest(respuesta=respuesta):
                self.assertIsNone(fidelidad.revisar_modelo([], {}, None, ClienteRespuesta(respuesta)))

    def test_alerta_incompleta_no_aprueba_revision(self):
        for alerta in (
            None, {},
            {"frase": "Una afirmación", "problema": "Sin respaldo"},
            {"donde": "pieza:post"},
            {"donde": "pieza:post", "frase": 42, "problema": "Sin respaldo"},
            {"donde": "pieza:post", "frase": " ", "problema": "Sin respaldo"},
        ):
            with self.subTest(alerta=alerta):
                self.assertIsNone(fidelidad.revisar_modelo([], {}, None, ClienteRespuesta({"alertas": [alerta]})))

    def test_lista_vacia_explicita_es_revision_valida(self):
        self.assertEqual(fidelidad.revisar_modelo([], {}, None, ClienteRespuesta({"alertas": []})), [])
