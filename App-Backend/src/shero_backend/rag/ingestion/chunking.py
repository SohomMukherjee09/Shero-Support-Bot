from langchain_text_splitters import RecursiveCharacterTextSplitter


def chunk_faq(df):
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50
    )

    chunks = []

    for _, row in df.iterrows():
        text = row["question"] + "\n" + row["answer"]

        for chunk in splitter.split_text(text):
            chunks.append({
                "text": chunk,
                "question": row["question"],
                "answer": row["answer"]
            })

    return chunks
