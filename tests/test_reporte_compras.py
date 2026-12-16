from odoo.tests import tagged

from odoo.addons.account.tests.common import AccountTestInvoicingCommon


@tagged('post_install', '-at_install')
class TestReporteCompras(AccountTestInvoicingCommon):

    def _libro(self):
        datos = {
            'diarios_id': self.company_data['default_journal_purchase'].ids,
            'impuestos_id': self.tax_purchase_a.ids,
            'fecha_desde': '2026-01-01', 'fecha_hasta': '2026-01-31',
        }
        return self.env['report.l10n_gt_extra.reporte_compras'].lineas(datos)

    def test_nota_credito_pequenio_contribuyente_resta(self):
        self.partner_a.pequenio_contribuyente = True
        factura = self.init_invoice('in_invoice', partner=self.partner_a, invoice_date='2026-01-10',
                                    amounts=[100.0], taxes=self.tax_purchase_a, post=True)
        nota = self.init_invoice('in_refund', partner=self.partner_a, invoice_date='2026-01-15',
                                 amounts=[40.0], taxes=self.tax_purchase_a, post=True)
        lineas = {linea['tipo']: linea for linea in self._libro()['lineas']}
        self.assertEqual(set(lineas), {'FACT PEQ', 'NC PEQ'})
        self.assertGreater(lineas['FACT PEQ']['total'], 0)
        self.assertLess(lineas['NC PEQ']['total'], 0)
        self.assertTrue(factura and nota)

    def test_numero_con_serie_y_numero_fel(self):
        factura = self.init_invoice('in_invoice', partner=self.partner_a, invoice_date='2026-01-10',
                                    amounts=[100.0], taxes=self.tax_purchase_a, post=False)
        factura.ref = 'REF-1'
        valores = {}
        if 'serie_fel' in factura._fields:
            valores['serie_fel'] = 'ABC123'
        if 'numero_fel' in factura._fields:
            valores['numero_fel'] = '987654'
        factura.write(valores)
        factura.action_post()
        numero = self._libro()['lineas'][0]['numero']
        self.assertEqual(numero, 'ABC123-987654' if valores else 'REF-1')
