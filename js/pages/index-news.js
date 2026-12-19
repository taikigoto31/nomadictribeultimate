// ============================================
// トップページのお知らせ表示
// ============================================

document.addEventListener("DOMContentLoaded", function() {
    // データが存在するか確認
    if (!isDataAvailable('newsData')) {
        console.error("お知らせデータが見つかりません");
        return;
    }

    // 直近3件のお知らせを表示
    displayRecentNews();

    /**
     * 直近3件のお知らせを表示
     */
    function displayRecentNews() {
        const newsList = document.getElementById('recent-news-list');
        if (!newsList) {
            return;
        }

        // 直近3件を取得
        const recentNews = newsData.slice(0, 3);

        // お知らせがない場合
        if (recentNews.length === 0) {
            displayEmptyMessage('お知らせはありません', newsList);
            return;
        }

        // お知らせリストを表示
        newsList.innerHTML = '';
        recentNews.forEach(news => {
            const newsItem = createNewsItemElement(news, {
                baseUrl: 'news-detail.html'
            });
            newsList.appendChild(newsItem);
        });
    }
});

