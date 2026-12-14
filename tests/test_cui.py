from odoo.tests import TransactionCase, tagged


@tagged('post_install', '-at_install')
class TestCui(TransactionCase):

    def test_es_cui(self):
        Partner = self.env['res.partner']
        # 1234 5678 9 01 01: (1*2+2*3+...+8*9) = 240, 240 % 11 = 9.
        self.assertTrue(Partner.es_cui('1234567890101'))
        self.assertTrue(Partner.es_cui('1234 56789 0101'))
        self.assertTrue(Partner.es_cui('1234-56789-0101'))
        self.assertFalse(Partner.es_cui('1234567880101'), 'Verificador incorrecto')
        self.assertFalse(Partner.es_cui('1234567892301'), 'Departamento 23 no existe')
        self.assertFalse(Partner.es_cui('1234567890118'), 'Guatemala tiene 17 municipios')
        self.assertFalse(Partner.es_cui('1234567890100'), 'Municipio 00')
        for nit in ('CF', '', None, '12345678', '1234567K', '123456789012'):
            self.assertFalse(Partner.es_cui(nit))
