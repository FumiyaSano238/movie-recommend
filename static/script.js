// ページ読み込み時に実行
document.addEventListener('DOMContentLoaded', function() {
    loadMovies();
    
    // イベントリスナー設定
    document.getElementById('recommendBtn').addEventListener('click', getRecommendations);
    document.getElementById('backBtn').addEventListener('click', showSelectionSection);
});

// 映画リストを読み込んでドロップダウンに設定
async function loadMovies() {
    try {
        const response = await fetch('/movies');
        const movies = await response.json();
        
        // 各ドロップダウンに映画を追加
        const dropdowns = document.querySelectorAll('.movie-dropdown');
        dropdowns.forEach(dropdown => {
            movies.forEach(movie => {
                const option = document.createElement('option');
                option.value = movie.movie_title;
                option.textContent = movie.movie_title;
                dropdown.appendChild(option);
            });
        });
        
        console.log('映画リスト読み込み完了:', movies.length + '件');
    } catch (error) {
        console.error('映画リスト読み込みエラー:', error);
        alert('映画リストの読み込みに失敗しました。');
    }
}

// レコメンデーションを取得
async function getRecommendations() {
    // 選択された映画を取得
    const movie1 = document.getElementById('movie1').value;
    const movie2 = document.getElementById('movie2').value;
    const movie3 = document.getElementById('movie3').value;
    
    const selectedMovies = [movie1, movie2, movie3].filter(m => m !== '');
    
    console.log('選択された映画:', selectedMovies);
    
    // ローディング表示
    const btn = document.getElementById('recommendBtn');
    btn.textContent = '処理中...';
    btn.disabled = true;
    
    try {
        const response = await fetch('/recommend', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ movies: selectedMovies })
        });
        
        const data = await response.json();
        
        if (data.status === 'success') {
            displayRecommendations(data.recommendations, data.message);
        } else {
            alert('エラー: ' + data.message);
        }
    } catch (error) {
        console.error('レコメンデーション取得エラー:', error);
        alert('レコメンデーションの取得に失敗しました。');
    } finally {
        btn.textContent = 'オススメ映画を表示';
        btn.disabled = false;
    }
}

// レコメンデーション結果を表示
function displayRecommendations(recommendations, message) {
    // メッセージ表示
    document.getElementById('resultMessage').textContent = message;
    
    // レコメンデーションリストを生成
    const listContainer = document.getElementById('recommendationList');
    listContainer.innerHTML = '';
    
    recommendations.forEach((movie, index) => {
        const item = document.createElement('div');
        item.className = 'recommendation-item';
        
        // 評価数がある場合は表示
        let scoreText = `スコア: ${movie.score}`;
        if (movie.count) {
            scoreText += ` (評価数: ${movie.count}件)`;
        }
        
        item.innerHTML = `
            <h3>
                <span class="rank">第${index + 1}位</span>
                ${movie.movie_title}
            </h3>
            <p class="score">${scoreText}</p>
        `;
        listContainer.appendChild(item);
    });
    
    // 画面切り替え
    showResultSection();
}
// 結果画面を表示
function showResultSection() {
    document.getElementById('selectionSection').style.display = 'none';
    document.getElementById('resultSection').style.display = 'block';
}

// 選択画面を表示
function showSelectionSection() {
    document.getElementById('selectionSection').style.display = 'block';
    document.getElementById('resultSection').style.display = 'none';
}