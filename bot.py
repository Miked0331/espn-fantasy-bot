import requests
import asyncio
from datetime import datetime
from espn_api.football import League

# ====== CONFIGURATION ======
WEBHOOK_URL = "https://discord.com/api/webhooks/1405617529904431276/IelImRhaW67c1kHbEqkLqXiAHghuWC-BgpvlSKfid45kO2w1uUEk3hCvBAh2K88gIjGa"
LEAGUE_ID = 904744294
YEAR = 2025
SWID = "{9F76E234-4FB7-4341-B3ED-80676A1FEC9B}"
ESPN_S2 = "AEB79aFdCMIvtxQjambr5%2BJOQPQBQQeXWaacJKLJSbFXVLnGKeuY1uhshy5p7ycW77dfcLQcCK%2Bu2uBAgzN9IMNYjGgr3JnZDZL%2FLQZpicw5EpNUKhMrymyR2oG%2Fqt71g%2Bpc4ydTl0SVqY11jQHfalQ67ApQ7ieeD7UbZvy%2Bfes4Wo%2FsR%2BUkuQOtO0%2F6aiIOqdqeUGiSMnBctSeXGTCZHPRsIjG2D%2F%2Bb3w9natVo7Fq6qZg2H%2F3RUKBuErYjuZPzF2y8pz%2FKzP2092QM89ULo939WM43d%2BgSsuIIKyB3oVTe%2Bw%3D%3D"
UPDATE_INTERVAL = 600  # 10 minutes
# ==========================

league = League(league_id=LEAGUE_ID, year=YEAR, swid=SWID, espn_s2=ESPN_S2)

last_scores = {}
last_week_previewed = None
final_scores_sent = set()

async def send_discord_message(content):
    requests.post(WEBHOOK_URL, json={"content": content})

async def send_weekly_preview(week):
    matchups = league.scoreboard(week=week)
    preview_msg = f"📅 **Week {week} Matchups Preview** 📅\n"
    for m in matchups:
        preview_msg += f"**{m.home_team.team_name}** vs **{m.away_team.team_name}**\n"
    await send_discord_message(preview_msg)

async def send_score_updates():
    for matchup in league.scoreboard():
        msg = f"🏈 **{matchup.home_team.team_name}** ({matchup.home_score}) vs **{matchup.away_team.team_name}** ({matchup.away_score})"
        key = f"{matchup.home_team.team_id}-{matchup.away_team.team_id}"
        if last_scores.get(key) != msg:
            await send_discord_message(msg)
            last_scores[key] = msg

async def send_final_scores(week):
    matchups = league.scoreboard(week=week)
    all_done = all(m.home_score != 0 or m.away_score != 0 for m in matchups)
    if all_done:
        for m in matchups:
            key = f"final-{week}-{m.home_team.team_id}-{m.away_team.team_id}"
            if key not in final_scores_sent:
                final_msg = (
                    f"✅ **Final Score - Week {week}**\n"
                    f"{m.home_team.team_name}: {m.home_score}\n"
                    f"{m.away_team.team_name}: {m.away_score}"
                )
                await send_discord_message(final_msg)
                final_scores_sent.add(key)

async def main_loop():
    global last_week_previewed
    while True:
        try:
            current_week = league.current_week

            # Send weekly preview if not already sent this week
            if last_week_previewed != current_week:
                await send_weekly_preview(current_week)
                last_week_previewed = current_week
                final_scores_sent.clear()

            # In-progress score updates
            await send_score_updates()

            # Final scores after games are done
            await send_final_scores(current_week)

        except Exception as e:
            print("Error fetching updates:", e)

        await asyncio.sleep(UPDATE_INTERVAL)

if __name__ == "__main__":
    asyncio.run(main_loop())
