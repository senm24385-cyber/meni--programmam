import sqlite3

DB = "psychology_rag_base.db"

TIPS = [
    ("stres", "stres,gaharly,tolgunýaryn,tolgunma,agyr,ýadadym,ýadaw",
     "Stres wagtynda 4-7-8 dem alyş usulyny synap görüň: 4 sekunt dem alyň, 7 sekunt saklaň, 8 sekunt çykaryň. 5 gezek gaýtalaň. Soň aladaňyzy kagyza ýazyň we 'nämäni üýtgedip bilerin?' diýip bahalandyryň."),
    ("alada", "alada,aladalanýaryn,gorkýaryn,gorky,howsala,tukat",
     "Alada gelende 5-4-3-2-1 usulyny ulanyň: 5 zady görüň, 4 zada degiň, 3 sesi diňläň, 2 ysy duýuň, 1 tagamy duýuň. Bu sizi 'häzirki pursada' gaýtarýar."),
    ("uky", "uky,ukym,ukusyz,uklamok,uklap,bezgek",
     "Ukyňyzy gowulandyrmak üçin: her gün şol bir wagtda ýatyň, ýatmazdan 1 sagat öň telefony goýuň, agşam kofe içmäň, otagy salkyn we garaňky saklaň."),
    ("motiwasiýa", "motiwasiýa,islegim ýok,erindim,ýalta,başlap bilemok,başlamak",
     "Uly işi 5 minutlyk kiçi ädime bölüň. 'Diňe 5 minut edýärin' diýip başlaň. Başlamak iň kyn bölegi, soňra adatça dowam edýär."),
    ("ýalňyzlyk", "ýalňyz,ýalňyzlyk,hiç kim,dostum ýok,tanyşym ýok",
     "Ýalňyzlyk duýgusy kän adamda bolýar. Bu gün bir adama gysga habar ýazyň ýa-da çykyp gysga ýöräň. Kiçi sosial gatnaşyk hem duýgyňyzy gowulandyrýar."),
    ("gaharlanmak", "gahar,gaharym,gaharlandym,gaharlanýaryn,ýaman gören",
     "Gaharlananyňyzda jogap bermezden öň 10-a çenli sanaň ýa-da ýerinden turup ýöräň. Gahar geçenden soň oňa sebäp bolan zady sakgyn aýdyp bilersiňiz."),
    ("özüňe ynam", "ynam,ynamym,özüme ynanamok,ýeterlik däl,ýaramaz,gowy däl",
     "Her agşam şu gün eden 3 sany gowy işiňizi ýazyň, hatda kiçi bolsa-da. Özüňizi başgalar bilen deňeşdirmän, öňki özüňiz bilen deňeşdiriň."),
    ("hyjuw", "hyjuw,hyjuwym,gyssagly,wagtym ýok,işim köp",
     "Işleriňizi 'möhüm' we 'gyssagly' diýip iki topara bölüň. Gün üçin iň köp 3 esasy iş saýlaň. Galanlaryny soňa goýmak ýa-da başgalara bermek bolar."),
    ("gynanç", "gynanç,gynandym,aglaýaryn,aglamak,gussa,gamgyn,keýpsiz",
     "Gynanç duýgusy adaty zat, ony basyp goýmaň. Duýgyňyzy ýakyn adama aýdyň ýa-da gündelik ýazyň. Eger 2 hepdeden gowrak dowam etse, hünärmene ýüz tutuň."),
    ("ýitirmek", "ýitirdim,ýogaldy,aradan çykdy,wepat,aýryldyk",
     "Ýitgi bilen ýüzbe-ýüz bolanyňyzda wagt gerek. Özüňizi 'güýçli bolmaga' mejbur etmäň. Ýakyn adamyňyz bilen gürleşiň we özüňize ideg ediň: iýmit, uky, arkaýynlyk."),
    ("gatnaşyk", "gatnaşyk,söýgi,aýal,ärim,gyzym,oglum,dawa,jenjel",
     "Jedelde 'sen hemişe...' ýerine 'men özümi ... duýýaryn' diýip başlaň. Garşydaşyňyzy diňläp, aýdylanlary gaýtalap, düşünendigiňizi görkeziň."),
    ("okuw", "okuw,synag,dersim,okaýan,ýatdan,ýadymda",
     "Ders öwrenmek üçin Pomodoro usulyny ulanyň: 25 minut işläň, 5 minut dynç alyň. Okanyňyzy öz sözleriňiz bilen gaýtalap aýtmak ýat saklamagy gowulandyrýar."),
    ("iş", "iş,işim,başlyk,kärdeşim,işden,karýera",
     "Iş stresi üçin gün içinde gysga arakesmeler giriziň we iş wagtyny şahsy wagtdan aýyryň. Kyn ýagdaýda aýdyň, anyk meseläni we çözgüt teklibini taýýarlap gürleşiň."),
    ("ýadawlyk", "ýadawlyk,güýjüm ýok,halys,tükendim,energiýa",
     "Ýadawlykda ilki ukyňyza, suwa we iýmite üns beriň. Günde 15-20 minut daşarda ýöremek energiýany artdyrýar. Eger ýadawlyk uzak dowam etse, lukmana görkeziň."),
    ("adat", "adat,adatym,taşlamak,başlamak isleýärin,yzygiderli",
     "Täze adaty kiçiden başlaň, meselem günde 2 minut. Ony eýýäm bar bolan adat bilen baglaň: 'çaý içenimden soň 2 minut kitap okaýaryn'."),
]


def init_db():
    con = sqlite3.connect(DB)
    con.execute(
        "CREATE TABLE IF NOT EXISTS tips ("
        "id INTEGER PRIMARY KEY AUTOINCREMENT,"
        "topic TEXT, keywords TEXT, advice TEXT)"
    )
    if con.execute("SELECT COUNT(*) FROM tips").fetchone()[0] == 0:
        con.executemany(
            "INSERT INTO tips (topic, keywords, advice) VALUES (?,?,?)", TIPS
        )
    con.commit()
    con.close()


def search(text):
    """Ulanyjynyň tekstine iň laýyk maslahaty tapýar."""
    text = text.lower()
    con = sqlite3.connect(DB)
    rows = con.execute("SELECT topic, keywords, advice FROM tips").fetchall()
    con.close()

    best, best_score = None, 0
    for topic, keywords, advice in rows:
        score = sum(1 for k in keywords.split(",") if k and k in text)
        if score > best_score:
            best, best_score = (topic, advice), score
    return best
