"""Pre-written English and Hindi summaries, used when the AI is not available.

The "facts" used here are made by the ScoreTrip Lambda:
{"trip": {...}, "best": {...} or None, "worst": [...], "checklist": [...]}
"""

from datetime import date, datetime

from core.planner import format_hours

HINDI_CITIES = {
    "Delhi": "दिल्ली", "Chandigarh": "चंडीगढ़", "Ambala": "अंबाला", "Ludhiana": "लुधियाना",
    "Jalandhar": "जालंधर", "Amritsar": "अमृतसर", "Jammu": "जम्मू", "Lucknow": "लखनऊ",
    "Agra": "आगरा", "Jaipur": "जयपुर", "Dehradun": "देहरादून", "Haridwar": "हरिद्वार",
    "Mussoorie": "मसूरी", "Nainital": "नैनीताल", "Shimla": "शिमला", "Kufri": "कुफरी",
    "Manali": "मनाली", "Solang Valley": "सोलंग घाटी", "Dharamshala": "धर्मशाला",
    "Srinagar": "श्रीनगर", "Gulmarg": "गुलमर्ग",
    "Patiala": "पटियाला", "Bathinda": "बठिंडा", "Pathankot": "पठानकोट", "Hisar": "हिसार",
    "Rohtak": "रोहतक", "Meerut": "मेरठ", "Moradabad": "मुरादाबाद", "Bareilly": "बरेली",
    "Kanpur": "कानपुर", "Prayagraj": "प्रयागराज", "Varanasi": "वाराणसी", "Gorakhpur": "गोरखपुर",
    "Patna": "पटना", "Rishikesh": "ऋषिकेश", "Haldwani": "हल्द्वानी", "Almora": "अल्मोड़ा",
    "Joshimath": "जोशीमठ", "Auli": "औली", "Kasauli": "कसौली", "Narkanda": "नारकंडा",
    "Kasol": "कसोल", "Dalhousie": "डलहौज़ी", "Katra": "कटरा", "Pahalgam": "पहलगाम",
    # Places along the road, not only the cities in the form.
    "New Delhi": "नई दिल्ली", "Ghaziabad": "ग़ाज़ियाबाद", "Sonipat": "सोनीपत", "Karnal": "करनाल",
    "Mohali": "मोहाली", "Mandi": "मंडी", "Kullu": "कुल्लू",
    "Panchkula": "पंचकूला", "Panipat": "पानीपत", "Kurukshetra": "कुरुक्षेत्र", "Yamunanagar": "यमुनानगर",
    "Gurugram": "गुरुग्राम", "Faridabad": "फ़रीदाबाद", "Jhajjar": "झज्जर", "Jind": "जींद",
    "Kaithal": "कैथल", "Rewari": "रेवाड़ी", "Palwal": "पलवल", "Rupnagar": "रूपनगर",
    "Fatehgarh Sahib": "फ़तेहगढ़ साहिब", "Sangrur": "संगरूर", "Moga": "मोगा", "Kapurthala": "कपूरथला",
    "Hoshiarpur": "होशियारपुर", "Gurdaspur": "गुरदासपुर", "Tarn Taran": "तरनतारन", "Solan": "सोलन",
    "Bilaspur": "बिलासपुर", "Una": "ऊना", "Hamirpur": "हमीरपुर", "Kangra": "कांगड़ा",
    "Chamba": "चंबा", "Samba": "सांबा", "Kathua": "कठुआ", "Udhampur": "उधमपुर",
    "Reasi": "रियासी", "Ramban": "रामबन", "Kulgam": "कुलगाम", "Anantnag": "अनंतनाग",
    "Pulwama": "पुलवामा", "Budgam": "बडगाम", "Baramulla": "बारामूला", "Shamli": "शामली",
    "Baghpat": "बागपत", "Muzaffarnagar": "मुज़फ़्फ़रनगर", "Saharanpur": "सहारनपुर", "Bijnor": "बिजनौर",
    "Hapur": "हापुड़", "Amroha": "अमरोहा", "Rampur": "रामपुर", "Bulandshahr": "बुलंदशहर",
    "Aligarh": "अलीगढ़", "Mathura": "मथुरा", "Firozabad": "फ़िरोज़ाबाद", "Etawah": "इटावा",
    "Kannauj": "कन्नौज", "Unnao": "उन्नाव", "Sitapur": "सीतापुर", "Shahjahanpur": "शाहजहाँपुर",
    "Hardoi": "हरदोई", "Barabanki": "बाराबंकी", "Ayodhya": "अयोध्या", "Basti": "बस्ती",
    "Sultanpur": "सुल्तानपुर", "Jaunpur": "जौनपुर", "Fatehpur": "फ़तेहपुर", "Ghazipur": "ग़ाज़ीपुर",
    "Rudraprayag": "रुद्रप्रयाग", "Chamoli": "चमोली", "Pauri Garhwal": "पौड़ी गढ़वाल", "Tehri Garhwal": "टिहरी गढ़वाल",
    "Udham Singh Nagar": "ऊधम सिंह नगर", "Alwar": "अलवर",
}
HINDI_DAYS = ["सोमवार", "मंगलवार", "बुधवार", "गुरुवार", "शुक्रवार", "शनिवार", "रविवार"]
HINDI_MONTHS = ["जनवरी", "फ़रवरी", "मार्च", "अप्रैल", "मई", "जून", "जुलाई",
                "अगस्त", "सितंबर", "अक्टूबर", "नवंबर", "दिसंबर"]

# (danger, level) -> words
ENGLISH_DANGER = {("fog", 3): "dense fog", ("fog", 2): "moderate fog",
                  ("snow", 3): "heavy snow", ("snow", 2): "light snow or ice"}
HINDI_DANGER = {("fog", 3): "घना कोहरा", ("fog", 2): "मध्यम कोहरा",
                ("snow", 3): "भारी बर्फ़", ("snow", 2): "हल्की बर्फ़ या पाला"}


def english_day(day):
    """Write a date as "Tue 30 Dec"."""
    return f"{day:%a} {day.day} {day:%b}"


def hindi_day(day):
    """Write a date as "मंगलवार 30 दिसंबर"."""
    return f"{HINDI_DAYS[day.weekday()]} {day.day} {HINDI_MONTHS[day.month - 1]}"


def hindi_hour(hour):
    """Write an hour as "सुबह 10 बजे", with the right word for the time of day."""
    if 4 <= hour < 12:
        part = "सुबह"
    elif 12 <= hour < 16:
        part = "दोपहर"
    elif 16 <= hour < 20:
        part = "शाम"
    else:
        part = "रात"
    return f"{part} {hour % 12 or 12} बजे"


def english_summary(facts):
    """Write the English summary from the computed facts.

    In: the facts. Out: a few short sentences.
    Why: the traveller always gets a clear answer, even without the AI.
    """
    best, trip = facts["best"], facts["trip"]
    if best is None:
        return ("No departure time fits these choices. "
                "Try other dates, or allow night driving for a long trip.")

    leave = datetime.fromisoformat(best["depart"])
    # When every choice is risky, "best time" would sound like a recommendation.
    opening = "Least risky time" if best["label"] == "Avoid" else "Best time"
    lines = [f"{opening} to leave {trip['origin']} for {trip['destination']}: "
             f"{english_day(leave)}, {format_hours(leave.hour, leave.hour)}."]
    if best["label"] == "Safe":
        lines.append("The forecast shows no major fog or snow risk on the road for this time.")
    elif best["label"] == "Careful":
        lines.append(f"Be careful: about {best['medium_km']} km may have moderate fog, light snow or ice.")
    else:
        lines.append(f"The risk is still high: about {best['high_km']} km may have dense fog or heavy snow. "
                     "Choose another day if you can.")

    if facts["worst"]:
        worst = facts["worst"][0]
        near = f" near {worst['place']}" if worst["place"] else ""
        lines.append(f"Riskiest stretch we found: {ENGLISH_DANGER[worst['kind'], worst['level']]}{near}, "
                     f"{english_day(date.fromisoformat(worst['date']))}, {worst['hours']}.")
    lines.append("This is an estimate from weather forecasts, not live road status.")
    return " ".join(lines)


def hindi_summary(facts):
    """Write the same summary in Hindi.

    In: the facts. Out: a few short sentences in Hindi.
    Why: many drivers in north India are more comfortable in Hindi.
    """
    best, trip = facts["best"], facts["trip"]
    if best is None:
        return ("इन विकल्पों में निकलने का कोई समय नहीं मिला। "
                "दूसरी तारीख चुनें, या लंबी यात्रा के लिए रात में गाड़ी चलाने की अनुमति दें।")

    leave = datetime.fromisoformat(best["depart"])
    origin = HINDI_CITIES.get(trip["origin"], trip["origin"])
    destination = HINDI_CITIES.get(trip["destination"], trip["destination"])
    opening = "सबसे कम जोखिम वाला" if best["label"] == "Avoid" else "सबसे अच्छा"
    lines = [f"{origin} से {destination} के लिए निकलने का {opening} समय: "
             f"{hindi_day(leave)}, {hindi_hour(leave.hour)}।"]
    if best["label"] == "Safe":
        lines.append("पूर्वानुमान के अनुसार इस समय रास्ते पर कोहरे या बर्फ़ का कोई बड़ा जोखिम नहीं है।")
    elif best["label"] == "Careful":
        lines.append(f"सावधान रहें: लगभग {best['medium_km']} किमी रास्ते पर मध्यम कोहरा, हल्की बर्फ़ या पाला हो सकता है।")
    else:
        lines.append(f"जोखिम अब भी ज़्यादा है: लगभग {best['high_km']} किमी रास्ते पर घना कोहरा या भारी बर्फ़ हो सकती है। "
                     "हो सके तो दूसरा दिन चुनें।")

    if facts["worst"]:
        worst = facts["worst"][0]
        near = f"{HINDI_CITIES.get(worst['place'], worst['place'])} के पास " if worst["place"] else ""
        hours = hindi_hour(worst["hour_from"])
        if worst["hour_to"] != worst["hour_from"]:
            hours += f" से {hindi_hour(worst['hour_to'])} तक"
        lines.append(f"सबसे जोखिम भरा हिस्सा: {near}{HINDI_DANGER[worst['kind'], worst['level']]}, "
                     f"{hindi_day(date.fromisoformat(worst['date']))}, {hours}।")
    lines.append("यह मौसम के पूर्वानुमान पर आधारित अनुमान है, सड़क की ताज़ा स्थिति नहीं।")
    return " ".join(lines)


def fallback_summary(facts):
    """Build both summaries.

    In: the facts. Out: {"en", "hi", "source": "fallback"}.
    Why: "source" lets the page say honestly that no AI wrote this text.
    """
    return {"en": english_summary(facts), "hi": hindi_summary(facts), "source": "fallback"}
