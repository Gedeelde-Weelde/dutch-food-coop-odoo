import logging

# ruff: noqa
_logger = logging.getLogger(__name__)


def migrate(cr, version):
    # res.partner.cc_number changed from Char to Integer. Convert the column
    # in place before the ORM syncs the schema, so the existing values are
    # kept (Odoo would otherwise drop/recreate or fail on the type change).
    cr.execute(
        "SELECT data_type FROM information_schema.columns "
        "WHERE table_name = 'res_partner' AND column_name = 'cc_number'"
    )
    row = cr.fetchone()
    if not row:
        _logger.info("res_partner.cc_number does not exist yet, nothing to migrate.")
        return
    if row[0] == "integer":
        _logger.info("res_partner.cc_number is already an integer, skipping.")
        return

    _logger.info("Converting res_partner.cc_number from %s to integer", row[0])
    cr.execute(
        """
        ALTER TABLE res_partner
        ALTER COLUMN cc_number TYPE integer
        USING NULLIF(btrim(cc_number), '')::integer
        """
    )
