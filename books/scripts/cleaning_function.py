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

ar_months = {
    "يناير": 1,
    "فبراير": 2,
    "مارس": 3,
    "أبريل": 4,
    "ابريل": 4,
    "إبريل": 4,
    "مايو": 5,
    "يونيو": 6,
    "يوليو": 7,
    "أغسطس": 8,
    "اغسطس": 8,
    "سبتمبر": 9,
    "أكتوبر": 10,
    "اكتوبر": 10,
    "نوفمبر": 11,
    "ديسمبر": 12,
    "01 يناير": 1,
    "02 فبراير": 2,
    "03 مارس": 3,
    "04 أبريل": 4,
    "04 ابريل": 4,
    "04 إبريل": 4,
    "05 مايو": 5,
    "06 يونيو": 6,
    "07 يوليو": 7,
    "08 أغسطس": 8,
    "08 اغسطس": 8,
    "09 سبتمبر": 9,
    "10 أكتوبر": 10,
    "10 اكتوبر": 10,
    "11 نوفمبر": 11,
    "12 ديسمبر": 12,
}

def clean_dirty(
        dirty_df: pd.DataFrame,  # original, uncleaned DataFrame
        trade_type: str,  # type of trade (re_export, export, import)
        mappings: dict,  # the mapping to edit things
        year: int | None = None,  # year of the dataset
) -> pd.DataFrame:  # return panda dataframe
    cleaned_df = pd.DataFrame(
        index=dirty_df.index,
        columns=exported_df_cols
    )  # empty dataframe creation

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
    cleaned_df["month"] = dirty_df["الشهر"].str.strip().map(ar_months)
    # cleaned_df["month"].astype("Int64")

    print(
        dirty_df.loc[cleaned_df["month"].isna(), "الشهر"]
        .unique()
    )

    cleaned_df.trade_type = trade_type

    return cleaned_df

def map_commodity_name(df : pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    print("BEFORE:")
    print(f"Total NA commodity no.: {df.commodity_no.isna().sum()}")
    print(f"Total NA commodity name: {df.commodity_name.isna().sum()}")
    print(f"Total NA commodity ar name: {df.commodity_ar_name.isna().sum()}")
    print("")

    commodity_lookup_by_no = (
        df
        .dropna(subset=["commodity_name", "commodity_no"])
        .drop_duplicates(subset=["commodity_no"])
        .set_index("commodity_no")["commodity_name"]
        .to_dict()
    )

    df.commodity_name = (
        df.commodity_name
        .fillna(df.commodity_no.map(commodity_lookup_by_no))
    )

    print("AFTER ID LOOKUP:")
    print(f"Total NA commodity no.: {df.commodity_no.isna().sum()}")
    print(f"Total NA commodity name: {df.commodity_name.isna().sum()}")
    print(f"Total NA commodity ar name: {df.commodity_ar_name.isna().sum()}")
    print("")

    commodity_lookup_by_ar_name = (
        df
        .dropna(subset=["commodity_name", "commodity_ar_name"])
        .drop_duplicates(subset=["commodity_ar_name"])
        .set_index("commodity_ar_name")["commodity_name"]
        .to_dict()
    )

    df.commodity_name = (
        df.commodity_name
        .fillna(df.commodity_ar_name.map(commodity_lookup_by_ar_name))
    )

    print("AFTER AR NAME LOOKUP:")
    print(f"Total NA commodity no.: {df.commodity_no.isna().sum()}")
    print(f"Total NA commodity name: {df.commodity_name.isna().sum()}")
    print(f"Total NA commodity ar name: {df.commodity_ar_name.isna().sum()}")

    return df

def map_country_name(df : pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    print("BEFORE:")
    print(f"Total NA country code: {df.country_code.isna().sum()}")
    print(f"Total NA country name: {df.country_name.isna().sum()}")
    print(f"Total NA country ar name: {df.country_ar_name.isna().sum()}")
    print("")

    country_lookup_by_no = (
        df
        .dropna(subset=["country_name", "country_code"])
        .drop_duplicates(subset=["country_code"])
        .set_index("country_code")["country_name"]
        .to_dict()
    )

    df.country_name = (
        df.country_name
        .fillna(df.country_code.map(country_lookup_by_no))
    )

    print("AFTER ID LOOKUP:")
    print(f"Total NA country code: {df.country_code.isna().sum()}")
    print(f"Total NA country name: {df.country_name.isna().sum()}")
    print(f"Total NA country ar name: {df.country_ar_name.isna().sum()}")
    print("")

    country_lookup_by_ar_name = (
        df
        .dropna(subset=["country_name", "country_ar_name"])
        .drop_duplicates(subset=["country_ar_name"])
        .set_index("country_ar_name")["country_name"]
        .to_dict()
    )

    df.country_name = (
        df.country_name
        .fillna(df.country_ar_name.map(country_lookup_by_ar_name))
    )

    print("AFTER AR NAME LOOKUP:")
    print(f"Total NA country code: {df.country_code.isna().sum()}")
    print(f"Total NA country name: {df.country_name.isna().sum()}")
    print(f"Total NA country ar name: {df.country_ar_name.isna().sum()}")

    return df