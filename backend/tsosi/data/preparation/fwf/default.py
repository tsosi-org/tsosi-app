from datetime import date
from pathlib import Path

from tsosi.data.preparation import raw_data_config as rdc


def get_config(
    file_path: str, sheet_name: str, date_data: date
) -> rdc.RawDataConfigFromFile:
    source = rdc.DataLoadSource(
        data_source_id="fwf",
        entity_id="013tf3c58",
        full_data=True,
        data_load_name=Path(file_path).name,
        date_data_obtained=date_data,
    )
    return rdc.RawDataConfigFromFile(
        "fwf",
        ".xlsx",
        source,
        input_file_name=file_path,
        input_sheet_name=sheet_name,
        fields=[
            rdc.FieldEmitterName(constant="FWF Austrian Science Fund"),
            rdc.FieldEmitterRorId(constant="013tf3c58"),
            rdc.FieldRecipientName(field="recipient/name"),
            rdc.FieldRecipientRorId(field="recipient/ror_id"),
            rdc.FieldRecipientWikidataId(field="recipient/wikidata_id"),
            rdc.FieldRecipientCustomId(field="recipient/custom_id"),
            # Costs incl. tax where applicable
            rdc.FieldAmount(field="amount", comma_decimal=False),
            rdc.FieldCurrency(field="currency"),
            rdc.FieldHideAmount(constant=False),
            # FWF publishes its costs per year
            rdc.FieldDatePaymentEmitter(field="year"),
            # Only from `overrides.csv`, to match the beneficiary's data
            rdc.FieldDatePaymentRecipient(field="date_payment_recipient"),
            rdc.FieldDateStart(field="date_start"),
            rdc.FieldDateEnd(field="date_end"),
        ],
    )
