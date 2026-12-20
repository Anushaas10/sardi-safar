# Video script

Length: 2 minutes 54 seconds. The limit is 3 minutes.
**Say** is what the voice speaks. **Show** is what is on the screen.

The voice is made with Amazon Polly, so it is listed as an AI tool in the README and must be listed in the writeup.
The AWS console part uses pictures of the real console pages, with the account number covered.

## 1. The family

**Show:** a car drives from Delhi towards Manali. Fog closes in. Then the number of deaths, with its source.

**Say:** Picture this. A family in Delhi. The car's packed for Manali, and Papa wants to leave at six, to beat the traffic.

**Say:** But at six, the forecast for the road out of Delhi is dense fog.

**Say:** And fog kills. In 2025, fog and mist were linked to more than seventeen thousand road deaths in India. That's from a news report on the road ministry's data.

## 2. The app

**Show:** the live page. Replay Delhi to Manali on 30 December 2025, then the times, the map, the riskiest stretch and the Hindi voice.

**Say:** Now, a weather app can tell you it's foggy in Delhi. But will it still be foggy when you're two hours up the road? It can't tell you that.

**Say:** So we built Sardi Safar. Let's replay that exact day.

**Say:** It checks the weather every twenty kilometres, for the hour the family would actually get there.

**Say:** Six AM? Avoid. Eight? Still avoid. But ten AM, safe. Same road, same day. They just leave four hours later.

**Say:** You also get the route on a map, the riskiest stretch, and a checklist before you leave.

**Say:** And for Papa? It talks. In Hindi.

## 3. A coming trip, and the page in Hindi

**Show:** the list of places, Delhi to Shimla on the live forecast, then the whole page in Hindi.

**Say:** Planning your next trip? Pick from forty-eight places. Here's Delhi to Shimla, on the live forecast.

**Say:** Monday at eight looks safe. But the next two mornings turn red.

**Say:** And it's not just the voice. One tap, and the whole page is in Hindi.

## 4. A dangerous day

**Show:** Jammu to Srinagar on 23 January 2026. The sign is red.

**Say:** Some days, there's just no good time to go. This was a snow day on the road to Srinagar. The sign turns red, and it tells you straight.

## 5. AWS: the start of a trip

**Show:** the AWS services light up one by one.

**Say:** So what's running underneath? The page sits on AWS Amplify. It calls API Gateway, and that starts a Step Functions run. One run for every trip.

## 6. AWS: a real run

**Show:** the Step Functions run in the AWS console, then the DynamoDB tables.

**Say:** Here's a real one. A long trip, done in about eight seconds. Amazon Location finds the route. Then Lambda functions fetch the weather, up to five at a time.

**Say:** And if a fetch fails, it tries again.

**Say:** Every forecast is stored in DynamoDB, because on a long route, that's too much data to pass from step to step.

**Say:** The scoring is plain Python. Amazon Polly is the Hindi voice. And the whole backend is one AWS SAM file, so one command deploys it.

## 7. Does it work?

**Show:** the "Tested on real past days" box and its list of sources.

**Say:** But does it actually work? We tested it on forty real reports of dense fog or heavy snow. It gave a warning for thirty-eight.

**Say:** Then we tried nine clearer days, and it warned on two. It's a small test, so we put every source on the page.

## 8. The close

**Show:** the three lines, the team name and the link.

**Say:** There's no AI guessing here. The code decides. The summary explains. And the person chooses.

**Say:** So, the family leaves at ten. Sardi Safar, by Rajai Coders. Drive safe.

---

## Before you upload

- Watch the whole video once with sound. Listen for wrong words, and check that the background sound is quiet.
- Check that the length is under 3 minutes and that the AWS account number is never visible.
- Upload it to YouTube as Public or Unlisted. Add the `.srt` file under Subtitles.
- Open the link in a private window to test it, then put it in the submission.
