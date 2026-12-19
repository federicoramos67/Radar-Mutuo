"""Reglas de evidencia: dominios distintos no prueban independencia editorial."""
import unittest

from radar.verificacion import verificar, reclasificar


def grupo(*tipos):
    items = [
        {
            "tipo": tipo,
            "fuente": f"Fuente {numero}",
            "link": f"https://fuente-{numero}.test/nota",
            "titulo": "Un anuncio corporativo",
        }
        for numero, tipo in enumerate(tipos)
    ]
    return {"items": items, "principal": items[0]}


class PruebasAlcanceDeLaEvidencia(unittest.TestCase):
    def test_dominios_distintos_no_demuestran_independencia(self):
        resultado = verificar(grupo("medio", "medio"))
        self.assertEqual(resultado["estado"], "verificada")
        self.assertEqual(
            resultado["motivo"],
            "Cobertura de 2 medios en dominios distintos; independencia editorial no comprobada.",
        )

    def test_primaria_con_cobertura_no_prueba_independencia(self):
        resultado = verificar(grupo("oficial", "medio"))
        self.assertEqual(resultado["estado"], "verificada")
        self.assertEqual(
            resultado["motivo"],
            "Fuente primaria (Fuente 0) con cobertura de medios; independencia editorial no comprobada.",
        )

    def test_sin_cobertura_limita_ausencia_a_fuentes_consultadas(self):
        caso = grupo("oficial")
        caso["verificacion"] = verificar(caso)
        resultado = reclasificar(caso)
        self.assertEqual(resultado["estado"], "comunicado")
        self.assertIn(
            "No se detectó cobertura de medios en las fuentes consultadas.",
            resultado["motivo"],
        )
