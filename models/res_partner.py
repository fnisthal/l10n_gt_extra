# -*- encoding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import UserError, ValidationError
import logging
import re

# Municipios por departamento (01 Guatemala ... 22 Jutiapa), en el orden de los códigos del DPI.
MUNICIPIOS_POR_DEPARTAMENTO = [17, 8, 16, 16, 14, 14, 19, 8, 24, 21, 9, 30, 33, 21, 8, 17, 14, 5, 11, 11, 7, 17]

class ResPartner(models.Model):
    _inherit = "res.partner"

    cui = fields.Char(string="CUI")
    pequenio_contribuyente = fields.Boolean(string="Pequeño Contribuyente")

    @api.model
    def es_cui(self, numero):
        """True si `numero` es un DPI (CUI) válido.

        Estructura: 8 dígitos + 1 verificador + 2 de departamento + 2 de municipio.
        Verificador: suma de cada uno de los primeros 8 dígitos por su posición + 1
        (x2 ... x9), módulo 11. Departamento 01-22 y municipio dentro de los del
        departamento (RENAP). Acepta espacios y guiones.
        """
        cui = re.sub(r'[\s\-]', '', numero or '')
        if not re.fullmatch(r'\d{13}', cui):
            return False
        verificador = int(cui[8])
        departamento = int(cui[9:11])
        municipio = int(cui[11:13])
        if not 1 <= departamento <= len(MUNICIPIOS_POR_DEPARTAMENTO):
            return False
        if not 1 <= municipio <= MUNICIPIOS_POR_DEPARTAMENTO[departamento - 1]:
            return False
        total = sum(int(digito) * (posicion + 2) for posicion, digito in enumerate(cui[:8]))
        return total % 11 == verificador

    def check_vat_gt(self, vat):
        if vat == 'CF' or vat == 'C/F' or not vat:
            return True

        # Si es un CUI no validarlo
        if len(vat) > 9:
            return True

        nit = vat.replace('-','')
        verificador = nit[-1]
        if verificador == 'K':
            verificador = '10'
        secuencia = nit[:-1]

        total = 0
        i = 2
        for c in secuencia[::-1]:
            total += int(c) * i
            i += 1

        resultante = ( 11 - ( total % 11 ) ) % 11

        if str(resultante) != verificador:
            return False
            
        return True
