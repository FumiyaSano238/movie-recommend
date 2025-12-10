from flask import Flask, request, jsonify, render_template
import pandas as pd
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity

app = Flask(__name__)

# --- CSV読み込みと事前計算 ---
print("データ読み込み中...")

# 映画データ読み込み（パイプ区切り）
movies = pd.read_csv('data/movies_100k.csv', sep='|', encoding='latin-1')
print(f"✓ 映画データ読み込み成功: {len(movies)}件")

# 評価データ読み込み（カンマ区切り）
ratings = pd.read_csv('data/ratings_100k.csv', sep=',', encoding='utf-8')
print(f"✓ 評価データ読み込み成功: {len(ratings)}件")

# 列名の確認と統一（ratings側の列名がキャメルケース）
ratings = ratings.rename(columns={
    'userId': 'user_id',
    'movieId': 'movie_id'
})

print(f"  movies列名: {movies.columns.tolist()[:5]}...")
print(f"  ratings列名: {ratings.columns.tolist()}")

# 各映画の平均評価と評価数を事前計算
movie_stats = ratings.groupby('movie_id').agg(
    mean_rating=('rating', 'mean'),
    count_rating=('rating', 'count')
).reset_index()

print(f"✓ 映画統計計算完了: {len(movie_stats)}件")

# ユーザー-映画の評価行列を作成
user_movie_matrix = ratings.pivot_table(index='user_id', columns='movie_id', values='rating')
print(f"✓ 評価マトリックス作成: {user_movie_matrix.shape} (ユーザー数 x 映画数)")

# アイテムベースの類似度行列を計算
print("類似度計算中（少し時間がかかります）...")
item_similarity = cosine_similarity(user_movie_matrix.fillna(0).T)
item_similarity_df = pd.DataFrame(item_similarity, 
                                  index=user_movie_matrix.columns, 
                                  columns=user_movie_matrix.columns)
print(f"✓ 類似度マトリックス作成完了")

print("\n" + "=" * 50)
print("🎬 データ読み込み完了！サーバーを起動します...")
print("=" * 50 + "\n")

# --- ルーティング ---
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/movies')
def get_movies():
    """映画タイトルのリストを返す"""
    movie_list = movies[['movie_id', 'movie_title']].to_dict('records')
    return jsonify(movie_list)

@app.route('/recommend', methods=['POST'])
def recommend():
    try:
        selected_titles = request.json.get('movies', [])
        
        # ケース1: 映画が未選択の場合
        if not selected_titles or len(selected_titles) == 0:
            print("未選択モード：総合ランキングを表示")
            
            # 評価数と平均評価を考慮したスコアリング
            # 評価数が多く、かつ平均評価が高い映画を優先
            top_movies = movie_stats.copy()
            
            # 最低評価数を5件以上に設定（あまり厳しくしない）
            top_movies = top_movies[top_movies['count_rating'] >= 5]
            
            # 加重スコア = 平均評価 * log(評価数 + 1) で計算
            # 評価数が多いほど信頼性が高いとみなす
            import math
            top_movies['weighted_score'] = top_movies.apply(
                lambda row: row['mean_rating'] * math.log(row['count_rating'] + 1), 
                axis=1
            )
            
            # 加重スコアでソートして上位5件
            top_movies = top_movies.nlargest(5, 'weighted_score')
            
            print(f"総合ランキング候補: {len(top_movies)}件")
            
            recommendations = []
            for _, row in top_movies.iterrows():
                movie_info = movies[movies['movie_id'] == row['movie_id']]
                if not movie_info.empty:
                    movie_info = movie_info.iloc[0]
                    recommendations.append({
                        'movie_id': int(row['movie_id']),
                        'movie_title': str(movie_info['movie_title']),
                        'score': round(float(row['mean_rating']), 2),
                        'count': int(row['count_rating'])  # 評価数も返す
                    })
            
            print(f"返却する映画数: {len(recommendations)}件")
            
            return jsonify({
                'status': 'success',
                'recommendations': recommendations,
                'message': '📊 総合ランキング：評価数・評価値が高い人気映画トップ5です！'
            })
        
        # ケース2: 好きな映画が選択された場合
        selected_movie_ids = []
        for title in selected_titles:
            movie = movies[movies['movie_title'] == title]
            if not movie.empty:
                selected_movie_ids.append(movie.iloc[0]['movie_id'])
        
        if not selected_movie_ids:
            return jsonify({'status': 'error', 'message': '選択された映画が見つかりません'})
        
        # 選択された映画に類似した映画を見つける
        similar_scores = pd.Series(dtype=float)
        
        for movie_id in selected_movie_ids:
            if movie_id in item_similarity_df.index:
                similar_scores = similar_scores.add(item_similarity_df[movie_id], fill_value=0)
        
        # 選択された映画自体を除外
        for movie_id in selected_movie_ids:
            if movie_id in similar_scores.index:
                similar_scores = similar_scores.drop(movie_id)
        
        # 類似度でソートして上位5件
        top_similar = similar_scores.nlargest(5)
        
        recommendations = []
        for movie_id, score in top_similar.items():
            movie_info = movies[movies['movie_id'] == movie_id]
            if not movie_info.empty:
                movie_info = movie_info.iloc[0]
                recommendations.append({
                    'movie_id': int(movie_id),
                    'movie_title': str(movie_info['movie_title']),
                    'score': round(float(score), 2)
                })
        
        return jsonify({
            'status': 'success',
            'recommendations': recommendations,
            'message': f'選択された{len(selected_titles)}本の映画に基づいたオススメです。'
        })
        
    except Exception as e:
        import traceback
        print(f"エラー発生: {e}")
        print(traceback.format_exc())
        return jsonify({'status': 'error', 'message': str(e)})

if __name__ == '__main__':
    app.run(debug=True, port=5000)