# SYSTM Campaign Studio

## Selected campaign work

Independent AI-generated concepts for fictional brands. No affiliation or endorsement is implied.

שלושה קמפיינים למותגים דמיוניים. כל התמונות נוצרו בבינה מלאכותית בהשראת רפרנסים של יעל שלביה, ואינן מעידות על שיתוף פעולה מסחרי איתה. לחצו על תמונה להגדלה.

### LUNEOR  ·  Emerald & diamond  /  ברקת ויהלומים

<p align="center" dir="ltr">
  <a href="docs/campaigns/luneor-05.jpg"><img src="docs/campaigns/luneor-05.jpg" width="32%" alt="Emerald ring held just below the eyes in a close portrait"></a>
  <a href="docs/campaigns/luneor-11.jpg"><img src="docs/campaigns/luneor-11.jpg" width="32%" alt="Macro of a rectangular green emerald framed by white diamonds"></a>
  <a href="docs/campaigns/luneor-08.jpg"><img src="docs/campaigns/luneor-08.jpg" width="32%" alt="Matching ring and earrings in a shaft of amber light"></a>
</p>

התנועה של היד מעבירה את המבט מהטבעת אל העין. בתקריב אפשר לראות את מדרגות החיתוך של הברקת ואת הילת היהלומים.

### ORVANE  ·  Eau de parfum  /  בושם

<p align="center" dir="ltr">
  <a href="docs/campaigns/orvane-02.jpg"><img src="docs/campaigns/orvane-02.jpg" width="32%" alt="Black-and-white portrait with a square perfume bottle and a sequined dress"></a>
  <a href="docs/campaigns/orvane-05.jpg"><img src="docs/campaigns/orvane-05.jpg" width="32%" alt="One eye behind an amber fragrance bottle with a black spherical cap"></a>
  <a href="docs/campaigns/orvane-10.jpg"><img src="docs/campaigns/orvane-10.jpg" width="32%" alt="A resting portrait and a perfume bottle reflected in black lacquer"></a>
</p>

הבקבוק עובר מגובה הכתף אל מול העין, ובצילום האחרון הוא משתקף על השולחן. אותה שמלה כסופה מחברת בין שחור־לבן לצבע.

### VESSA  ·  Cream blush  /  סומק קרמי

<p align="center" dir="ltr">
  <a href="docs/campaigns/vessa-06.jpg"><img src="docs/campaigns/vessa-06.jpg" width="32%" alt="Rose cream blush swept across a cheek in close detail"></a>
  <a href="docs/campaigns/vessa-08.jpg"><img src="docs/campaigns/vessa-08.jpg" width="32%" alt="A smiling portrait with the pink cream stick held toward the lens"></a>
  <a href="docs/campaigns/vessa-07.jpg"><img src="docs/campaigns/vessa-07.jpg" width="32%" alt="A bright portrait with an apricot poodle and the same rose blush"></a>
</p>

שלושה מרחקים מאותו גוון ורוד. מריחה על העור, המוצר מול העדשה ורגע של צחוק עם גור פודל.

---

## מה בחבילה

תשעה סקילים ליצירת קמפיין מצולם מתוך רפרנסים, עם תכנון של סדרה שלמה, בקרת רציפות, בחירה חזותית ומסירת הקבצים. החבילה כוללת שלוש תכניות בנות 20 פריימים, כלי הפקה ל־Google AI Studio ומסלול עבודה ל־Antigravity CLI.

**כלל ההפקה** הוא לשמור על אותה דוגמנית, תסרוקת, גוון עור, איפור, לבוש, מניקור, אביזרים ומוצר בתוך הסדרה כולה. לכל סדרה תמונת בסיס נפרדת. גיוון נוצר באמצעות מרחק, זווית, מחווה, אור והבעה.

## התחלה מהירה

חלצו את החבילה והריצו מתוך התיקייה שבה נמצא הקובץ הזה. נדרשים Python 3.10 ומעלה ותלויות Python עבור כלי העזר. ההתקנה נבדקת תחילה בלי לשנות את תיקיית הסקילים. הפקודה האחרונה מעתיקה את תשעת הסקילים אל תיקיית הסקילים של Codex. היא נעצרת אם יש שם גרסה שונה.

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 test_package.py
python3 install.py
python3 install.py --apply
```

להתקנה במיקום מותאם השתמשו ב־`--target /path/to/skills`. פתחו שיחה חדשה ב־Codex לאחר ההתקנה. אם כלי העזר מופעלים ממיקום אחר, השתמשו בנתיב המלא ל־Python מתוך סביבת העבודה שיצרתם. לצורך עיון בתכניות מספיק לפתוח את קובצי הטקסט.

## בקשת התחלה לדוגמה

> הפעל את $campaign-studio. צור סדרה של 20 תמונות מהדוגמנית ברפרנסים המצורפים. שמור על הלוק המלא מהצילום הראשון. התכשיט הוא ברקת מלבנית בחיתוך אמרלד עם הילה אחת של יהלומים לבנים בפלטינה. בחר זוויות שמראות את החומר, את המשקל ואת המגע בעור. הכין קודם תכנית ופרומפטים מקומיים. אחרי שאבקש הפקה ב־Google AI Studio, צור ב־2K והגדל ל־8K רק קבצים שעברו ביקורת.

## מפת החבילה

| סקיל | תפקיד |
|---|---|
| [campaign-studio](campaign-studio/SKILL.md) | ניהול ההפקה, תכניות צילום, אריזת תמונות נבחרות ובדיקת ZIP |
| [campaign-reference-study](campaign-reference-study/SKILL.md) | ניתוח קרוסלה, בחירת גרסה איכותית והפרדת וידאו מתמונות |
| [campaign-continuity](campaign-continuity/SKILL.md) | חיבור כל הפרומפטים לאותה תמונת בסיס ולמפרט אחיד |
| [campaign-fine-jewelry](campaign-fine-jewelry/SKILL.md) | שיבוץ, פאות האבן, החזרי אור ומיקום טבעת על היד הנכונה |
| [campaign-fragrance](campaign-fragrance/SKILL.md) | בימוי הבקבוק, מפלס הבושם, שבירת אור וקריאות התווית |
| [campaign-beauty](campaign-beauty/SKILL.md) | גוון הסומק, מרקם העור ותנועת המריחה |
| [campaign-nano-production](campaign-nano-production/SKILL.md) | הרצה ב־Antigravity ובדיקת תוצרי ה־CLI |
| [campaign-gemini-upscale](campaign-gemini-upscale/SKILL.md) | יצירה ב־2K והגדלה ל־8K רק לאחר בדיקת בחירה וטביעת הקובץ |
| [campaign-selects](campaign-selects/SKILL.md) | גיליון ביקורת מקומי, איתור כפילויות וייצוא בחירות |

## חומרי עבודה

- [LUNEOR](campaign-studio/references/luneor.json) · ברקת ויהלומים, משי בגוון שנהב ואור חלון.
- [ORVANE](campaign-studio/references/orvane.json) · בושם ענברי, שיער עם פוני ושמלת פאייטים כסופה.
- [VESSA](campaign-studio/references/vessa.json) · סומק ורוד, שיער פזור ואור לבן רך.
- [לקחים מהתמונות ומפת הפריימים](campaign-studio/references/field-notes.md) · הפרדה בין בחירות, הגדלות, תיקונים ותכניות שטרם הופקו.
- [מדריך הפקה והרצה מקומית](campaign-gemini-upscale/references/run.md) · הוראות מפורטות ליצירת בריף, בחירה והגדלה.

## מה נבדק

כל התכניות נבדקות מקומית עם `python3 test_package.py`. לבדיקת התהליך המלא ללא חיבור לרשת אפשר לספק זוג תמונות JPEG תואמות בגודל 2K ו־8K ביחס אנכי 3:4. הבדיקה מדמה את תשובות השרת בקבצים המקומיים ומוודאת חסימה של תמונה שלא נבחרה, של מקור ששונה ושל בקשה נוספת אחרי שגיאת יתרה.

```bash
python3 test_package.py --pair original.jpg upscaled.jpg
```

בהפקה שליוותה את בניית החבילה נבחרו 46 תמונות מתוך 54 תוצאות והושלמו 19 הגדלות. 60 הרשומות בתכניות הן הוראות צילום. החבילה מיועדת לעבודה עם חומרי המקור שלכם ואינה כוללת תמונות של הדוגמנית, תמונות קמפיין, יומני שרת או מפתחות.

## עבודה מול שירותים חיצוניים

כלי ניתוח הקרוסלה נעזרים לפי הצורך ב־yt-dlp וב־FFmpeg. למסלול Antigravity נדרש agy מחובר. למסלול Gemini נדרש מפתח של פרויקט מתאים רק בהפעלה חיה. כלי ההפקה של Gemini פועל מקומית עד להוספת `--execute`. הפקות והגדלות בשירות חיצוני עשויות לחייב את החשבון. שמרו את המפתח במנהל סודות, עבדו עם תמונות שמותר לעבד ואל תפרסמו קונספט מדומה כהמלצה מסחרית אמיתית.
