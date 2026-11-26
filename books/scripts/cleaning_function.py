import pandas as pd

exported_df_cols = ["year",
                    "month",
                    "commodity_no",
                    "commodity_name",
                    "commodity_ar_name",
                    "country_code",
                    "country_name",
                    "country_ar_name",
                    "price_bhd",
                    "weight_kg",
                    "trade_type",
                    ]

ar_months = ['يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو', 'يوليو',
             'أغسطس', 'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر']

wired_ar_months = ['01 يناير', '02 فبراير', '06 يونيو', '09 سبتمبر', '03 مارس', '05 مايو',
                   '04 أبريل', '10 أكتوبر', '08 أغسطس', '11 نوفمبر', '07 يوليو', '12 ديسمبر']

def clean_imports(
        dirty_df: pd.DataFrame,
        trade_type: str,
        mappings: dict,
        year: int | None = None,
        wired_month: bool = False,
) -> pd.DataFrame:
    cleaned_df = pd.DataFrame(
        index=dirty_df.index,
        columns=exported_df_cols
    )

    dirty_df = dirty_df.copy()
    dirty_df.columns = dirty_df.columns.str.strip()

    for source, target in mappings.items():
        if source in dirty_df.columns:
            if target in cleaned_df.columns:
                cleaned_df[target] = cleaned_df[target].combine_first(dirty_df[source])
            else:
                cleaned_df[target] = dirty_df[source]

    # year
    cleaned_df.year = year if year is not None else dirty_df["السنة"]

    # month
    months = wired_ar_months if wired_month else ar_months

    month_mapping = {
        month: i + 1
        for i, month in enumerate(months)
    }

    cleaned_df["month"] = dirty_df["الشهر"].map(month_mapping)

    cleaned_df.trade_type = trade_type

    return cleaned_df
