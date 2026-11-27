import pandas as pd

from books.scripts.mappings import ar_months, country_name_mapping, commodity_name_mapping, country_code_mapping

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
    if year != None:
        cleaned_df.year = year

    # month
    cleaned_df["month"] = dirty_df["الشهر"].str.strip().map(ar_months)
    # cleaned_df["month"].astype("Int64")

    cleaned_df.trade_type = trade_type

    return cleaned_df


def map_missing_names(
    df: pd.DataFrame,
    id_col: str,
    name_col: str,
    ar_name_col: str,
    log: bool = False,
) -> pd.DataFrame:

    df = df.copy()

    cols = [id_col, name_col, ar_name_col]

    if log:
        print("BEFORE:")
        print(df[cols].isna().sum())
        print()

    # Lookup by ID, then by Arabic name
    for lookup_col in [id_col, ar_name_col]:

        lookup = (
            df
            .dropna(subset=[name_col, lookup_col])
            .drop_duplicates(subset=[lookup_col])
            .set_index(lookup_col)[name_col]
            .to_dict()
        )

        df[name_col] = df[name_col].fillna(
            df[lookup_col].map(lookup)
        )

        if log:
            print(f"AFTER {lookup_col.upper()} LOOKUP:")
            print(df[cols].isna().sum())
            print()

    return df

# assisted by chat gpt for mappings dicts



def map_missing_countries(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    df["country_name"] = df["country_name"].fillna(
        df["country_ar_name"].map(country_name_mapping)
    )

    df["country_code"] = df["country_code"].fillna(
        df["country_ar_name"].map(country_code_mapping)
    )

    return df

def map_missing_commodities(
    df: pd.DataFrame,
    log: bool = False
) -> pd.DataFrame:

    df = df.copy()

    if log:
        print(f"BEFORE: {df.commodity_name.isna().sum()}")

    df["commodity_name"] = df["commodity_name"].fillna(
        df["commodity_no"].map(commodity_name_mapping)
    )

    if log:
        print(f"AFTER: {df.commodity_name.isna().sum()}")

    return df