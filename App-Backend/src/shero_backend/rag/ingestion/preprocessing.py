def preprocess_faq(df):
    df = df.dropna(subset=["question", "answer"]).copy()

    df["question"] = df["question"].astype(str).str.strip()
    df["answer"] = df["answer"].astype(str).str.strip()

    df = df[(df["question"] != "") & (df["answer"] != "")]
    df = df.drop_duplicates(subset=["question"])

    return df.reset_index(drop=True)
