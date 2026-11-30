# Nomadic Tribe Ultimate - Website

Nomadic Tribe Ultimate の公式ウェブサイトです。ページごとの HTML に共通の CSS と JavaScript を読み込む静的サイトです。GitHub Pages の独自ドメインは `CNAME` で設定しています。

## プロジェクト構成

| パス | 役割 |
| --- | --- |
| `index.html` | トップページ。寄付案内、最新のお知らせ、試合情報、パートナーを掲載 |
| `news.html`、`news-detail.html`、`schedule.html` | お知らせ一覧・詳細と試合日程 |
| `club.html`、`team.html`、`player.html`、`youth.html` | クラブ概要、選手・スタッフ一覧、選手詳細、ユース |
| `partner.html`、`sponsorship.html`、`donation.html` | パートナー、スポンサー募集、寄付の案内 |
| `gallery.html`、`goods.html`、`wucc.html` | フォトギャラリー、グッズ、WUCC 特設ページ |
| `contact.html`、`thankyou.html`、`privacy.html`、`404.html` | お問い合わせ、送信完了、プライバシーポリシー、エラーページ |
| `css/variables.css`、`css/style.css`、`css/pages/` | デザイン変数、共通スタイル、ページ固有のスタイル |
| `js/common/`、`js/pages/`、`js/data/` | ヘッダーやフッターなどの共通処理、ページ固有の表示・操作、掲載データ |
| `images/` | トップページ、お知らせ、選手、グッズ、ギャラリーなどの画像 |
| `scripts/`、`.github/workflows/generate-gallery.yml` | ギャラリーデータの生成、画像の圧縮、GitHub Actions によるデータ更新 |

## ローカルで確認する

リポジトリのルートを静的 HTTP サーバーで配信します。Python 3 が入っている場合は、ルートで `python -m http.server 8000` を実行し、ブラウザーで `http://localhost:8000/` を開きます。サイトの表示にビルドは不要です。

## コンテンツを更新する

### お知らせ・グッズ

- お知らせを追加する場合は、既存ファイルを参考に `js/data/news/news-data-{ID}.js` を追加します。トップページとお知らせ一覧・詳細は `js/data/news/news-data.js` を通じてデータを読み込みます。
- グッズを追加する場合は、`js/data/goods/goods-data-{ID}.js` を追加します。グッズページは `js/data/goods-data.js` を通じてデータを読み込みます。
- どちらも追加ファイルを番号順に読み込み、最初に読み込めない番号で停止するため、連番を維持してください。

### 試合日程・選手情報

- 試合は `js/data/schedule/schedule-data-2026.js` などの該当年のファイルにある月別配列へ追加します。日付は `MM.DD` 形式で、会場は `venue`、スコアは `score` を使います。
- 選手・スタッフは `js/data/player/` の `players-handler.js`、`players-deep.js`、`players-staff.js` の該当ファイルを編集します。選手一覧と詳細ページは `js/data/player/player.js` で統合したデータを使います。

### フォトギャラリー

1. `js/data/gallery/gallery-config.json` に大会名と画像フォルダを登録します。
2. 写真を `images/gallery/{folder}/` に追加します。
3. ローカルでは Node.js で `node scripts/generate-gallery.js` を実行すると、`js/data/gallery/gallery-data.js` が生成されます。

画像や設定ファイルの変更をプッシュすると、GitHub Actions が生成を実行し、生成結果に差分があればコミットしてプッシュします。

### お問い合わせ・デザイン

- お問い合わせフォームは EmailJS を使用します。設定は `js/data/contact-config.js`、送信処理は `js/pages/contact.js` にあります。
- サイト共通の色やフォントは `css/variables.css`、共通のレイアウトは `css/style.css`、ページ固有の見た目は `css/pages/` を編集します。

## ライセンス

このプロジェクトは Nomadic Tribe Ultimate の所有物です。
