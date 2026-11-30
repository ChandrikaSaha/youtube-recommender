import pandas as pd
import numpy as np
from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

root_dir = next(p for p in Path(__file__).resolve().parents if (p/"data").exists())
data_path= root_dir/ "data" / "IN_youtube_trending_data.csv"
df=pd.read_csv(data_path)
df=df.drop_duplicates(subset=['video_id']).reset_index(drop=True)
df=df.head(5000).fillna("")

df['soup']=(
    df['title']+" "
    +df['channelTitle']+" "
    +df['tags'].str.replace("|"," ",regex=False)
)

tfidf = TfidfVectorizer(stop_words='english',min_df=2,max_df=0.8)
tfidf_matrix=tfidf.fit_transform(df['soup'])
cosine_sim= cosine_similarity(tfidf_matrix,tfidf_matrix)

def get_recommendations(video_title:str,top_n:int=5)->list[dict]:
    matches= df[df['title'].str.contains(video_title,case=False,regex=False,na=False)]
    if matches.empty:
        return []
    idx=matches.index[0]
    sim_scores=list(enumerate(cosine_sim[idx]))
    sim_scores = sorted(sim_scores, key=lambda x: x[1], reverse=True)

    top_indices = [i[0] for i in sim_scores[1 : top_n + 1]]
    return df.iloc[top_indices][["video_id", "title", "channelTitle"]].to_dict(orient="records")

def get_personalized_feed(watched_video_ids:list[str],top_n:int=10)->list[dict]:
    if not watched_video_ids:
        return df.head(top_n)[["video_id", "title", "channelTitle"]].to_dict(orient="records")
    watched_indices= df[df["video_id"].isin(watched_video_ids)].index.tolist()
    if not watched_indices:
        return df.head(top_n)[["video_id", "title", "channelTitle"]].to_dict(orient="records")
    highest_sim_scores=np.max(cosine_sim[watched_indices], axis=0)
    sim_scores = sorted(list(enumerate(highest_sim_scores)), key=lambda x: x[1], reverse=True)
    watched_set = set(watched_indices)
    top_indices = [i for i, _ in sim_scores if i not in watched_set][:top_n]
    return df.iloc[top_indices][["video_id", "title", "channelTitle"]].to_dict(orient="records")

if __name__ == "__main__":
    # Test 1: Cold start (brand-new user with no history)
    print("--- 1. Cold Start Feed (Top 3 Trending) ---")
    for rec in get_personalized_feed([], top_n=3):
        print(f"- {rec['title']}")

    # Test 2: Personalized feed after watching the first video in df
    first_id = df["video_id"].iloc[0]
    print(f"\n--- 2. Personalized Feed after watching '{df['title'].iloc[0]}' ---")
    for rec in get_personalized_feed([first_id], top_n=5):
        print(f"- {rec['title']} ({rec['channelTitle']})")