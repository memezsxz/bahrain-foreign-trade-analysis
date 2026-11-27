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

country_name_mapping = {
    "ناميبيا": "NAMIBIA",
    "جزر ماريانا الشمالية": "NORTHERN MARIANA ISLANDS",
    "سوازيلاند": "ESWATINI",
    "أفغانستان": "AFGHANISTAN",
    "انتيغوا وبربودا": "ANTIGUA AND BARBUDA",
    "جزر مارشال": "MARSHALL ISLANDS",
    "سيراليون": "SIERRA LEONE",
    "فانواتو": "VANUATU",
    "جمهورية أفريقيا الوسطى": "CENTRAL AFRICAN REPUBLIC",
    "زيمبابوي": "ZIMBABWE",
    "جامايكا": "JAMAICA",
    "بنين": "BENIN",
    "جزر البهاما": "BAHAMAS",
    "غوام": "GUAM",
    "صربيا والجبل الاسود": "SERBIA AND MONTENEGRO",
    "زامبيا": "ZAMBIA",
    "سانت فنسنت وغرينادين": "SAINT VINCENT AND THE GRENADINES",
    "توفالو": "TUVALU",
    "بوليفيا": "BOLIVIA",
    "برمودا": "BERMUDA",
    "جزر كايمان": "CAYMAN ISLANDS",
    "سان مارينو": "SAN MARINO",
    "جزيرة مايوت": "MAYOTTE",

    "باراغواي": "PARAGUAY",
    "موزامبيق": "MOZAMBIQUE",
    "غامبيا": "GAMBIA",
    "غينيا": "GUINEA",
    "مالاوي": "MALAWI",
    "مالي": "MALI",
    "ترينيداد وتوباجو": "TRINIDAD AND TOBAGO",
    "هايتي": "HAITI",
    "كوبا": "CUBA",
    "السلفادور": "EL SALVADOR",
    "سانت لوسيا": "SAINT LUCIA",
    "ايسلندا": "ICELAND",
    "توغو": "TOGO",
    "أنغيلا": "ANGUILLA",
    "جزر العذراء البريطانية": "BRITISH VIRGIN ISLANDS",
    "جنوب السودان": "SOUTH SUDAN",
    "غويانا": "GUYANA",
    "غرينلاند": "GREENLAND",
    "عذراء جزيرة الامريكية": "UNITED STATES VIRGIN ISLANDS",

    # eng
    "VANUATU": "VANUATU",
    "TUVALU": "TUVALU",
    "MARSHALL ISLANDS": "MARSHALL ISLANDS",
}

country_code_mapping = {
    "ناميبيا": "NA",
    "جزر ماريانا الشمالية": "MP",
    "سوازيلاند": "SZ",
    "أفغانستان": "AF",
    "انتيغوا وبربودا": "AG",
    "جزر مارشال": "MH",
    "سيراليون": "SL",
    "فانواتو": "VU",
    "جمهورية أفريقيا الوسطى": "CF",
    "زيمبابوي": "ZW",
    "جامايكا": "JM",
    "بنين": "BJ",
    "جزر البهاما": "BS",
    "غوام": "GU",
    "صربيا والجبل الاسود": "CS",
    "زامبيا": "ZM",
    "سانت فنسنت وغرينادين": "VC",
    "توفالو": "TV",
    "بوليفيا": "BO",
    "برمودا": "BM",
    "جزر كايمان": "KY",
    "سان مارينو": "SM",
    "جزيرة مايوت": "YT",

    "باراغواي": "PY",
    "موزامبيق": "MZ",
    "غامبيا": "GM",
    "غينيا": "GN",
    "مالاوي": "MW",
    "مالي": "ML",
    "ترينيداد وتوباجو": "TT",
    "هايتي": "HT",
    "كوبا": "CU",
    "السلفادور": "SV",
    "سانت لوسيا": "LC",
    "ايسلندا": "IS",
    "توغو": "TG",
    "أنغيلا": "AI",
    "جزر العذراء البريطانية": "VG",
    "جنوب السودان": "SS",
    "غويانا": "GY",
    "غرينلاند": "GL",
    "عذراء جزيرة الامريكية": "VI",

    # eng
    "VANUATU": "VU",
    "TUVALU": "TV",
    "MARSHALL ISLANDS": "MH",
}


def map_missing_countries(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    df["country_name"] = df["country_name"].fillna(
        df["country_ar_name"].map(country_name_mapping)
    )

    df["country_code"] = df["country_code"].fillna(
        df["country_ar_name"].map(country_code_mapping)
    )

    return df
