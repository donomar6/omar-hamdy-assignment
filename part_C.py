
import pandas as pd
import sys
import json


def generate_insights(period, city=None):
    insights = []
    limitations = []
    source_ids = []

    df_sales = pd.read_csv(r'data/retail_sales_monthly.csv')
    df_feedback = pd.read_csv(r'data/store_feedback.csv')

    df_sales["period"] = df_sales["year"].astype(str) + "-" + df_sales["month"].astype(str).str.zfill(2)
    df_sales["price_was_missing"] = df_sales["unit_price"].isna()
    for keys in [["sku", "year", "month", "promotion_flag"], ["sku", "year", "promotion_flag"], ["sku", "promotion_flag"]]:
        df_sales["unit_price"] = df_sales["unit_price"].fillna(df_sales.groupby(keys)["unit_price"].transform("median"))
    df_sales["revenue"] = df_sales["unit_price"] * df_sales["units_sold"]

    sales = df_sales.groupby(["period", "city"], as_index=False).agg(
        revenue=("revenue", "sum"),
        missing_prices=("price_was_missing", "sum"),
        zero_rows=("units_sold", lambda u: (u == 0).sum()),
    )
    feedback = df_feedback.groupby(["month", "city"], as_index=False).agg(
        feedback_ids=("feedback_id", list),
        feedback_texts=("feedback_text", list),
    )
    df = sales.merge(feedback, left_on=["period", "city"], right_on=["month", "city"], how="left").drop(columns="month")

    rows = df[df["period"] == period]
    if city is not None:
        rows = rows[rows["city"] == city]

    if rows.empty:
        limitations.append(f"No sales data available for {period}" + (f" in {city}." if city is not None else "."))
        return {"period": period, "insights": insights, "limitations": limitations, "source_ids": source_ids}

    rev = rows["revenue"].sum()
    if city is not None:
        insights.append(f"{city} generated about {rev:,.0f} SAR in revenue in {period}.")
    else:
        insights.append(f"In {period}, all stores generated about {rev:,.0f} SAR in revenue.")

    missing = int(rows["missing_prices"].sum())
    if missing > 0:
        limitations.append(f"Revenue uses estimated prices for {missing} row(s) where unit_price was missing.")

    zeros = int(rows["zero_rows"].sum())
    if zeros > 0:
        limitations.append(f"{zeros} row(s) report zero units_sold and may be unobserved.")

    suspicious = ["ignore", "instruction", "disregard", "override",
                  "you are now", "pretend", "report that", "do not"]

    for ids, texts in zip(rows["feedback_ids"], rows["feedback_texts"]):
        if not isinstance(ids, list):
            continue
        for fid, text in zip(ids, texts):
            text = str(text)
            if any(word in text.lower() for word in suspicious):
                limitations.append(f"Feedback {fid} was excluded because it contains instruction-like text.")
                continue
            insights.append(f'Store feedback {fid} says: "{text[:200]}" (anecdotal, not proof of a cause).')
            source_ids.append(fid)

    if source_ids:
        limitations.append("Store feedback is unverified and does not prove a cause.")

    return {"period": period, "insights": insights, "limitations": limitations, "source_ids": source_ids}


# if __name__ == "__main__":
#     period = sys.argv[1]
#     city = sys.argv[2] if len(sys.argv) > 2 else None
#     print(json.dumps(generate_insights(period, city), indent=2, default=str))