// URL指定 → 日本時間の今年（作成中を含む） → 公開済みの最新年度の順で表示
const currentSeason = new Intl.DateTimeFormat("en-US", {
    year: "numeric",
    timeZone: "Asia/Tokyo"
}).format(new Date());
const rosterParams = new URLSearchParams(window.location.search);
const requestedSeason = rosterParams.get("season");
const profileId = rosterParams.get("id");
function matchesProfile(player) {
    return player.id === profileId || (player.legacyId && player.legacyId === profileId);
}

const seasonYears = Object.keys(rosterSeasons);
let rosterYear = [requestedSeason, currentSeason].find(year => seasonYears.includes(year))
    ?? seasonYears.slice().reverse().find(year => rosterSeasons[year] !== null)
    ?? seasonYears[0];
// 年度のない旧リンクでも、在籍していた最新の公開年度を開く。
if (!requestedSeason && profileId && !rosterSeasons[rosterYear]?.some(matchesProfile)) {
    rosterYear = seasonYears.slice().reverse().find(year => rosterSeasons[year]?.some(matchesProfile)) ?? rosterYear;
}
const playersData = rosterSeasons[rosterYear] ?? [];

window.playersData = playersData;

function escapeRosterText(value) {
    return String(value).replaceAll("&", "&amp;").replaceAll("<", "&lt;")
        .replaceAll(">", "&gt;").replaceAll('"', "&quot;");
}
