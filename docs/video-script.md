# Video script

Target: about 2 minutes 45 seconds. The limit is 3 minutes.
**Say** is what you speak. **Show** is what is on the screen.

## 1. The family (0:00 to 0:25)

**Show:** the top of the live page, on a phone or a narrow window.

**Say:** Imagine a family in Delhi, packed for Manali. It is the thirtieth of December. Papa wants to leave at
six, to beat the traffic. But for six, the forecast shows dense fog on the road out of Delhi. In 2025, fog and mist were
linked to over seventeen thousand road deaths in India, according to a news report on the road ministry's data.

## 2. The question (0:25 to 0:40)

**Show:** the form. Choose "A past day", Delhi to Manali, 30 December 2025, 2 days.

**Say:** A weather app can say it is foggy. It cannot say if the fog will still be there when you arrive. So we
built Sardi Safar. Let's replay that real day.

## 3. The answer (0:40 to 1:15)

**Show:** press the yellow button. Then the green sign, the grid, and the map.

**Say:** It checks the forecast every twenty kilometres, for the hour the family would reach each point. Six AM:
avoid. Eight AM: avoid. Ten AM: safe. Same road, same day, just four hours later. Here is the route, the
riskiest stretch, and a checklist. And for Papa, it speaks Hindi.

**Show:** press "Listen in Hindi". Let it play for 4 seconds.

## 4. A dangerous day (1:15 to 1:30)

**Show:** the result for Jammu to Srinagar, 23 January 2026, 1 day.

**Say:** Some days, no time is good. This is a snow day on the road to Srinagar. The sign turns red, and the app
says so honestly.

## 5. AWS at work (1:30 to 2:10)

**Show:** the Step Functions console. Open the newest run, then the graph. Click FetchForecasts. Then show the
DynamoDB tables for 3 seconds.

**Say:** The page calls Amazon API Gateway, and every trip becomes one AWS Step Functions run. Amazon Location gives the route. The weather is fetched in
parallel by Lambda, and stored in DynamoDB, because long forecasts can be too big to pass between steps. Plain
Python rules score every departure. Amazon Polly is the voice, and Amplify hosts the page. If a step fails, it
tries again. All of the backend is one AWS SAM file, so one command deploys it.

## 6. Does it work? (2:10 to 2:30)

**Show:** the "Tested on real past days" box. Open the list of sources.

**Say:** We tested it on forty real reports of dense fog or heavy snow. It gave a warning for thirty-eight. On nine
clearer days, it warned on two. It is a small test, and every source is on the page.

## 7. The close (2:30 to 2:45)

**Show:** back to the green sign.

**Say:** No AI decides your safety here. The code decides, the summary explains, and the person chooses. The
family leaves at ten. Sardi Safar, by Rajai Coders.

---

## Before you record

- Open the live page once and check that the map appears.
- Plan both trips once before recording. The weather is then saved, so the answers come faster.
- Open the Step Functions and DynamoDB pages in the Mumbai region, and wait until they have loaded.
- **Hide your AWS account number.** It is in the top right corner of the AWS console. Crop it or blur it.
- Close other tabs, and turn off notifications on the laptop and phone.

## While you record

- Record each part on its own and join them afterwards. A mistake then costs 20 seconds, not 3 minutes.
- Speak slowly. If you run long, cut part 4 first.
- Make sure the Hindi voice can be heard in the recording.

## Before you upload

- Check that the length is under 3 minutes.
- Add captions. YouTube can make them, but read through them and fix mistakes.
- Upload it to YouTube as Public or Unlisted, then open the link in a private window to test it.
