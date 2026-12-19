"""Regresiones locales del control real; solo se sustituye la frontera de I/O."""

import json
import unittest

from radar import fidelidad
from radar.modelo import SinModelo


class ClienteGuionado:
    disponible = True

    def __init__(self, respuestas):
        self.respuestas = iter(respuestas)
        self.llamadas = []

    def pedir_json(self, sistema, usuario, **opciones):
        self.llamadas.append((sistema, json.loads(usuario)))
        respuesta = next(self.respuestas)
        if isinstance(respuesta, Exception):
            raise respuesta
        return respuesta


class PruebasRevisionFinal(unittest.TestCase):
    def setUp(self):
        self.notas = [{
            "id": "h01", "titular": "Lab presenta un asistente",
            "resumen": "Asistente de texto.", "porque_importa": "", "angulo": "",
            "items": [{"fuente": "Feed Lab", "titulo": "Lab presenta un asistente",
                       "resumen": "El asistente procesa texto."}],
        }]
        self.piezas = {"post": {"nota": "h01", "titulo": "Asistente",
                                 "texto": "El asistente opera sin conexión."}}
        self.inicial = {"alertas": [{"donde": "pieza:post",
                         "frase": "El asistente opera sin conexión.",
                         "problema": "El feed no indica funcionamiento sin conexión."}]}

    def correccion(self, texto):
        return {"notas": {}, "piezas": {"post": {**self.piezas["post"], "texto": texto}},
                "nota_dia": None}

    def test_parafrasis_incorrecta_sigue_pendiente(self):
        frase = "No necesita internet para funcionar."
        cliente = ClienteGuionado([
            self.inicial, self.correccion(frase),
            {"alertas": [{"donde": "pieza:post", "frase": frase,
                          "problema": "El feed no sostiene esta afirmación."}]},
        ])
        piezas, _, informe = fidelidad.controlar(self.notas, self.piezas, None, cliente)
        self.assertEqual(informe["corregidas"], 0)
        self.assertEqual(len(informe["pendientes"]), 1)
        self.assertIn(frase, informe["pendientes"][0]["detalle"])
        self.assertEqual(piezas["post"]["texto"], frase)
        self.assertEqual(len(cliente.llamadas), 3)
        self.assertEqual(cliente.llamadas[-1][0], fidelidad.SISTEMA_REVISAR)
        self.assertEqual(cliente.llamadas[-1][1]["piezas"]["post"]["texto"], frase)

    def test_revision_final_sin_modelo_conserva_alertas_anteriores(self):
        cliente = ClienteGuionado([
            self.inicial, self.correccion("El asistente no requiere conectividad."),
            SinModelo("Revisión final no disponible"),
        ])
        _, _, informe = fidelidad.controlar(self.notas, self.piezas, None, cliente)
        self.assertEqual(informe["corregidas"], 0)
        self.assertEqual(len(informe["pendientes"]), 1)
        self.assertIn("El asistente opera sin conexión.", informe["pendientes"][0]["detalle"])
        self.assertTrue(informe["revision_modelo"])

    def test_revision_final_none_no_equivale_a_sin_alertas(self):
        cliente = ClienteGuionado([
            self.inicial, self.correccion("El asistente no requiere conectividad."), None,
        ])
        _, _, informe = fidelidad.controlar(self.notas, self.piezas, None, cliente)
        self.assertEqual(informe["corregidas"], 0)
        self.assertEqual(len(informe["pendientes"]), 1)

    def test_informe_distingue_revision_inicial_de_final_fallida(self):
        cliente = ClienteGuionado([
            self.inicial, self.correccion("El asistente procesa texto."),
            SinModelo("No se pudo revisar"),
        ])
        _, _, informe = fidelidad.controlar(self.notas, self.piezas, None, cliente)
        self.assertTrue(informe["revision_modelo"])
        self.assertIs(informe.get("revision_modelo_final"), False)

    def test_correccion_valida_confirmada_pasa(self):
        cliente = ClienteGuionado([
            self.inicial, self.correccion("El asistente procesa texto."), {"alertas": []},
        ])
        piezas, _, informe = fidelidad.controlar(self.notas, self.piezas, None, cliente)
        self.assertEqual(piezas["post"]["texto"], "El asistente procesa texto.")
        self.assertEqual(informe["detectadas"], 1)
        self.assertEqual(informe["corregidas"], 1)
        self.assertEqual(informe["pendientes"], [])
        self.assertTrue(informe["revision_modelo"])
        self.assertTrue(informe["revision_modelo_final"])
        self.assertEqual(len(cliente.llamadas), 3)

    def test_revision_final_invalida_conserva_alertas(self):
        cliente = ClienteGuionado([
            self.inicial, self.correccion("El asistente no requiere conectividad."),
            {"resultado": "sin errores"},
        ])
        _, _, informe = fidelidad.controlar(self.notas, self.piezas, None, cliente)
        self.assertEqual(informe["corregidas"], 0)
        self.assertEqual(len(informe["pendientes"]), 1)
        self.assertIn("El asistente opera sin conexión.", informe["pendientes"][0]["detalle"])
        self.assertFalse(informe["revision_modelo_final"])

    def test_sin_alertas_no_corrige_ni_revisa_otra_vez(self):
        self.piezas["post"]["texto"] = "El asistente procesa texto."
        cliente = ClienteGuionado([{"alertas": []}])
        _, _, informe = fidelidad.controlar(self.notas, self.piezas, None, cliente)
        self.assertEqual(informe["detectadas"], 0)
        self.assertEqual(informe["corregidas"], 0)
        self.assertEqual(informe["pendientes"], [])
        self.assertTrue(informe["revision_modelo"])
        self.assertFalse(informe["revision_modelo_final"])
        self.assertEqual(len(cliente.llamadas), 1)

    def test_revision_final_detecta_error_semantico_tras_alerta_mecanica(self):
        self.piezas["post"]["texto"] = "Una revolución en asistentes."
        frase = "El asistente opera sin conexión."
        cliente = ClienteGuionado([
            {"alertas": []}, self.correccion(frase), self.inicial,
        ])
        _, _, informe = fidelidad.controlar(self.notas, self.piezas, None, cliente)
        self.assertEqual(informe["corregidas"], 0)
        self.assertEqual(len(informe["pendientes"]), 1)
        self.assertEqual(informe["pendientes"][0]["tipo"], "afirmacion")
        self.assertTrue(informe["revision_modelo_final"])


if __name__ == "__main__":
    unittest.main()
