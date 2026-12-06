"""Demo content. Everything here can be edited later from the admin panel."""
INC = "Stay as per itinerary (tents, homestay or hotel)\nMeals mentioned in the itinerary\nExperienced trek leader and local guides\nForest permits and entry fees\nFirst-aid kit and safety equipment\nTransport where mentioned"
EXC = "Travel to the starting point\nPersonal expenses, tips and insurance\nPorter or offloading charges\nAnything not listed under inclusions\nCosts caused by weather, landslides or emergencies"
CARRY = "Backpack (40-50 L) with rain cover\nTrekking shoes with good grip\nWater bottle (2 L)\nWarm layers, rain jacket and cap\nHeadlamp or torch with spare batteries\nPersonal medicines, sunscreen and sunglasses\nValid government photo ID"
INFO = "Fitness: you should be able to walk 5 km in under 45 minutes.\nCarry your ID. It is needed for permits.\nItinerary may change because of weather or safety.\nAlcohol, smoking and littering are not allowed on the trail."
CANCEL = "30 days or more before departure: 90% refund\n15 to 29 days before departure: 50% refund\nLess than 15 days before departure: no refund\nIf we cancel because of weather or safety, you get a full refund or can move to another date."
FAQS = "Is this suitable for beginners?|Yes, if you are in reasonable health. Check the difficulty level on this page and ask us if you are unsure.\nHow do I pay?|After you book, our team contacts you with the payment link and options. A seat is confirmed once payment is received.\nWhat if it rains?|Our leaders decide on safety first. If an activity is cancelled for weather, you get a refund or a new date.\nCan I join solo?|Yes. Most of our groups are a mix of solo travellers, friends and families."

COMMONS = "https://commons.wikimedia.org/wiki/Special:FilePath/"
IMAGES = {  # slug -> cover photo (Wikimedia Commons, free licence). Missing slugs get photos from scripts/fetch_images.py
    "kalsubai-sunrise-weekend": COMMONS + "Peak_of_Kalsubai_in_late_evening.jpg?width=1200",
    "goa-beach-group-tour": COMMONS + "Anjuna_Beach,_Goa,_India,_Legendary_Curlies_beach_shack.jpg?width=1200",
    "kerala-backwaters-group-tour": COMMONS + "Houseboat_Thevally_Bridge_Ashtamudi_Kollam_Mar22_R16_05860.jpg?width=1200",
}

def P(slug, name, dest, cat, kind, price, disc, days, diff, alt, best, summary, hl, itin, feat=0):
    return dict(slug=slug, name=name, destination=dest, category=cat, kind=kind, price=price, discount=disc,
        days=days, difficulty=diff, altitude=alt, best_time=best, summary=summary, highlights="\n".join(hl),
        itinerary="\n".join(itin), inclusions=INC, exclusions=EXC, carry=CARRY, info=INFO, cancellation=CANCEL,
        faqs=FAQS, image=IMAGES.get(slug, ""), images="", featured=feat)

PACKAGES = [
P("kedarkantha-winter-trek","Kedarkantha Winter Trek","Uttarakhand","Winter Treks","trek",9500,7999,6,"Easy","3,800 m","Dec to Apr",
 "A snow trek with pine forests, frozen lakes and a sunrise summit. The best first Himalayan trek.",
 ["Snow-covered campsites","Summit sunrise at 3,800 m","Small groups of 12 to 16","Beginner friendly"],
 ["Drive Dehradun to Sankri|Scenic drive along the Yamuna and Tons valleys. Check in and briefing.","Sankri to Juda Ka Talab|4 km climb through pine and oak forest to a frozen lake campsite.","Juda Ka Talab to Kedarkantha Base|Short walk across open meadows with wide mountain views.","Summit day|Early start to reach the 3,800 m peak for sunrise, then return to base.","Base to Sankri|6 km descent through snow and forest.","Drive Sankri to Dehradun|Reach by evening. Trek ends."],1),
P("kashmir-great-lakes-trek","Kashmir Great Lakes Trek","Jammu and Kashmir","Himalayan Treks","trek",21000,18500,8,"Difficult","4,100 m","Jul to Sep",
 "Seven alpine lakes, huge meadows and high passes on one of India's most scenic treks.",
 ["Seven alpine lakes","Three high passes","Experienced leaders and medical support"],
 ["Srinagar to Sonamarg|Drive and acclimatise.","Sonamarg to Nichnai|Climb to 3,505 m.","Nichnai to Vishnusar|Cross Nichnai Pass and see Vishansar and Kishansar lakes.","Vishnusar to Gadsar|Cross Zaj Pass at 4,100 m.","Gadsar to Satsar|Walk through flower meadows to the Satsar lakes.","Satsar to Gangabal|Climb along the ridge to Gangabal and Nundkol lakes.","Gangabal to Naranag|Long descent to the Naranag valley.","Return to Srinagar|Drive back. Trek ends."]),
P("kalsubai-sunrise-weekend","Kalsubai Sunrise Weekend Trek","Igatpuri, Maharashtra","Weekend Treks","trek",1299,999,2,"Moderate","1,646 m","Oct to Mar",
 "Climb the highest peak in Maharashtra overnight and watch the sunrise from the top.",
 ["Highest peak in Maharashtra","Iron ladders and rock patches","Weekend batches from Mumbai and Pune"],
 ["Travel to Bari village and night climb|Meet at the base, start the climb around midnight.","Sunrise at the summit|Summit by dawn, breakfast and descent. Reach the city by afternoon."]),
P("pavna-lake-camping","Pavna Lake Camping","Lonavala, Maharashtra","Camping","tour",1799,1499,2,"Easy","-","Oct to Mar",
 "Lakeside tents, bonfire, music and a barbecue dinner near Lonavala.",
 ["Lakeside tents","Bonfire and barbecue","Board games and stargazing"],
 ["Check-in and evening activities|Arrive by 3 pm, tent allotment, snacks, bonfire and dinner.","Morning at the lake|Breakfast, kayaking option and check-out by 11 am."]),
P("goa-beach-group-tour","Goa Beach Group Tour","Goa","Group Tours","tour",8500,7499,4,"Easy","-","Nov to Feb",
 "Beaches, forts, cafes and water sports with a friendly group and a local host.",
 ["Hotel stay near the beach","North and South Goa sightseeing","Group dinner and sunset cruise"],
 ["Arrive in Goa|Pick-up, hotel check-in and an evening at the beach.","North Goa|Fort Aguada, Baga and Anjuna, with water sports.","South Goa|Churches, Palolem beach and the sunset cruise.","Departure|Breakfast, check-out and drop to the station or airport."],1),
P("kerala-backwaters-group-tour","Kerala Backwaters Group Tour","Kerala","Group Tours","tour",14500,12999,5,"Easy","-","Sep to Mar",
 "Houseboat stay on the Alleppey backwaters, tea hills of Munnar and a calm Kochi heritage walk with a friendly group.",
 ["Overnight houseboat in Alleppey","Munnar tea gardens and viewpoints","Kochi Fort and Kathakali evening","Small group with a local host"],
 ["Arrive in Kochi|Pick-up, hotel check-in and a sunset walk at Fort Kochi with the Chinese fishing nets.","Kochi to Munnar|Drive through spice and rubber country to Munnar. Waterfall stops on the way.","Munnar sightseeing|Tea gardens, Eravikulam viewpoints and a tea factory visit.","Munnar to Alleppey houseboat|Drive to Alleppey and board your houseboat for lunch, cruise, dinner and a night on the water.","Alleppey to Kochi and departure|Breakfast on board, check-out and drop to the airport or station."],1),
]

TESTIMONIALS = [
("Ananya Kulkarni","The Kedarkantha batch was well organised. The leaders were calm and the food was great.",5),
("Rohan Deshmukh","Booked a weekend trek in two minutes and got a clear confirmation. Will join again.",5),
("Sneha Patil","Felt safe as a solo traveller. The group was friendly and the itinerary matched exactly.",5),
("Vikram Shah","Our Goa group tour was relaxed and well planned. Good value for the money.",4),
]

STATE_TAGLINES = {
    "Maharashtra": "Sahyadri forts, monsoon waterfalls and weekend treks",
    "Uttarakhand": "Snow summits, pine forests and frozen lakes",
    "Himachal Pradesh": "High passes, deodar valleys and Dhauladhar views",
    "Jammu and Kashmir": "Alpine lakes, meadows and the great Himalayan passes",
    "Goa": "Beaches, forts and relaxed group holidays",
    "Kerala": "Backwaters, tea hills and slow group holidays",
}
