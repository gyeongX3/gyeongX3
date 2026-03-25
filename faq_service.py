import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

def load_data(file_path):
    df = pd.read_csv(file_path, encoding='utf-8-sig', skiprows=1)
    df.columns = ['번호', 'c1', 'c2', '전화번호', 'c3', '문의자유형', '문의유형', '문의내용', '문의처리', 'c4', 'c5', 'c6', 'c7']
    df = df[['번호', '문의자유형', '문의유형', '문의내용', '문의처리']]

    df = df.dropna().reset_index(drop=True).drop_duplicates(subset='문의내용')
    return df

def get_most_fnq_type(df, top_n=3):
    return df['문의유형'].value_counts().head(top_n)

def get_similar_fnq(df):
    tfidf = TfidfVectorizer()
    tfidf_matrix = tfidf.fit_transform(df['문의내용'])
    cosine_sim = cosine_similarity(tfidf_matrix, tfidf_matrix)
    cosine_sim = pd.DataFrame(cosine_sim, index=df['문의내용'], columns=df['문의내용'])
    result = {}

    for fnq in cosine_sim:
        similar  = cosine_sim[fnq].sort_values(ascending=False)
        result[fnq] = similar.iloc[1:4]
    return result