"""CV interview question bank (Hebrew). 80 curated questions.

Each question: prompt (Hebrew), 4 options (Hebrew, English terms kept),
correct index, deep answer with gotchas/follow-ups/code reference to the
user's own projects where relevant.

Projects referenced:
- Turkey Business (YOLOv8 crowd detection on HLS street cameras, Firestore)
- RoadGuard (YOLOv8n RDD2022 road damage + agent layer)
- YOLO26 Object Tracking (YOLO26-X OpenVINO, 10 live analysis layers)
- Beirut Street View (Mapillary, CLIP + SegFormer + 5-fold GroupKFold)
"""
from __future__ import annotations
from dataclasses import dataclass, field


@dataclass
class Q:
    qid: str
    chapter: str
    title: str
    difficulty: str         # "בסיסי" / "בינוני" / "מתקדם"
    prompt: str
    options: list[str]
    correct: int
    answer: str             # deep Hebrew explanation
    code: str = ""          # optional code snippet
    gotchas: str = ""
    followups: str = ""
    project: str = ""       # which project this relates to


CHAPTERS = [
    "YOLO — ארכיטקטורה והתפתחות",
    "מדדי Detection",
    "אימון, Finetuning ואוגמנטציה",
    "Real-time inference ואופטימיזציה",
    "Tracking ו-Re-ID",
    "מצלמות רחוב והזרמה חיה",
    "Segmentation, Pose, LPR ו-CLIP",
    "System Design ו-Production",
]

BANK: list[Q] = []


# ==========================================================================
# Chapter 1: YOLO — Architecture & Evolution (10 questions)
# ==========================================================================

BANK.append(Q(
    qid="CV-YL-001",
    chapter=CHAPTERS[0],
    title="מה המהפכה של YOLO v1 לעומת R-CNN?",
    difficulty="בסיסי",
    prompt="בראיון שואלים אותך מה ההבדל המהותי בין YOLO v1 (2016) לגישות R-CNN/Fast R-CNN שקדמו לו. מהי התשובה הנכונה ביותר?",
    options=[
        "YOLO משתמש בפחות פרמטרים ולכן מהיר יותר.",
        "YOLO בצע בסיס single-shot — פורס את התמונה לגריד ומנבא bboxes + classes ברשת אחת, לעומת R-CNN שמריץ CNN נפרד על אלפי Region Proposals.",
        "YOLO משתמש ב-Transformer במקום CNN.",
        "YOLO מאומן על יותר קלאסים מ-R-CNN."
    ],
    correct=1,
    answer=(
        "YOLO הפך את ה-detection ל-regression problem על גריד: התמונה נחלקת ל-S×S תאים, "
        "כל תא מנבא B boxes (coords + confidence) + class probabilities. הכל ברשת אחת, forward pass יחיד. "
        "R-CNN צריך: Selective Search → CNN על כל region (אלפי פעמים) → SVM classifier → bbox regression. "
        "זה ההבדל של ~45 FPS מול <1 FPS. מחיר: YOLO v1 היה חלש בחפצים קטנים וקרובים (רק 2 boxes לתא)."
    ),
    gotchas="YOLO v1 לא היה הכי מדויק — Fast R-CNN היה עדיף ב-mAP. המהפכה הייתה ב-FPS, לא ב-accuracy.",
    followups="מתי בכל זאת תעדיף Faster R-CNN? (דיוק קריטי, אין real-time constraint, חפצים קטנים צפופים)."
))

BANK.append(Q(
    qid="CV-YL-002",
    chapter=CHAPTERS[0],
    title="Anchor-based vs Anchor-free — מתי ולמה",
    difficulty="בינוני",
    prompt="YOLOv5/v8 הם anchor-based; YOLOX ו-YOLO26 הם anchor-free. מה ההבדל הפונקציונלי המרכזי ומתי זה משנה?",
    options=[
        "Anchor-based צופה זווית של כל bbox, anchor-free לא.",
        "Anchor-based משתמש ב-priors של גדלי bbox (מחושבים מ-k-means על הדאטה) שכל head חוזה עליהם offsets; anchor-free חוזה center+size ישירות לכל נקודה ברזולוציית ה-feature map.",
        "Anchor-free דורש יותר GPU memory.",
        "הם זהים, רק שמות שיווקיים."
    ],
    correct=1,
    answer=(
        "**Anchor-based**: 3 anchors לכל scale (P3/P4/P5), כל אחד חוזה tx,ty,tw,th כ-offset. "
        "יתרון: priors טובים למקרים נפוצים, convergence מהיר יותר. חסרון: צריך להתאים anchors לדאטה ייחודי (autoanchor ב-YOLOv5/v8). "
        "**Anchor-free**: כל נקודה ב-feature map היא מועמדת, חוזה (cx,cy,w,h) ישירות + classification. "
        "יתרון: פחות hyperparameters, טוב לגדלי חפצים מגוונים (באמת מגוון), פחות FP במקרי edge. "
        "YOLO26-X שבפרויקט Real-Time CV Tracking הוא anchor-free — לכן הוא עבד טוב על צפיפויות שונות של רחוב תאילנד."
    ),
    project="Real_Time_CV_Object_Tracking_YOLO26",
    gotchas="Anchor-free עדיין צריך סוג של 'assignment' בזמן אימון — לרוב SimOTA או TAL (Task Aligned Learner).",
    followups="כיצד TAL פותר את בעיית ה-assignment? במה הוא שונה מ-ATSS?"
))

BANK.append(Q(
    qid="CV-YL-003",
    chapter=CHAPTERS[0],
    title="Backbone / Neck / Head",
    difficulty="בינוני",
    prompt="בריאיון מבקשים ממך לפרט את הרכיבים של YOLOv8. מהו התיאור הנכון של תפקיד כל שלושת הרכיבים?",
    options=[
        "Backbone = classification, Neck = regression, Head = NMS.",
        "Backbone (CSPDarknet) מחלץ features hierarchiים בכמה רזולוציות; Neck (PANet/BiFPN) מבצע feature fusion bottom-up+top-down בין הרזולוציות; Head חוזה bbox+class לכל scale (P3/P4/P5).",
        "Backbone = ResNet בלבד, Neck = FPN, Head = שכבה לינארית.",
        "אין neck ב-YOLOv8, רק backbone וheads."
    ],
    correct=1,
    answer=(
        "**Backbone** (CSPDarknet53 ב-YOLOv5/v8, Efficient-X ב-YOLO26): מחלץ feature maps ברזולוציות יורדות — "
        "P3 (80×80, לחפצים קטנים), P4 (40×40), P5 (20×20, לחפצים גדולים). CSP = Cross Stage Partial מפחית חישוב בלי לאבד accuracy. "
        "**Neck** (PANet): מחבר feature maps בין הרמות — top-down path מעביר semantics מלמעלה למטה, bottom-up מעביר localization מלמטה למעלה. "
        "התוצאה: כל head מקבל גם semantics עשיר וגם localization מדויק. "
        "**Head**: 3 detection heads, אחד לכל scale. ב-YOLOv8 זה decoupled head (cls ו-reg הם שני subnetworks נפרדים)."
    ),
    gotchas="ב-YOLOv5 ה-head היה coupled (cls+reg באותה convolution) — YOLOv8 פיצל אותם לשיפור accuracy.",
    followups="למה דווקא 3 scales? למה לא 5?",
    code="# YOLOv8 — 3 detection heads\n# P3: stride 8  → חפצים קטנים (40×40 pixels במקור)\n# P4: stride 16 → חפצים בינוניים\n# P5: stride 32 → חפצים גדולים (640×640 → 20×20)"
))

BANK.append(Q(
    qid="CV-YL-004",
    chapter=CHAPTERS[0],
    title="למה YOLOv8 הוא decoupled head?",
    difficulty="מתקדם",
    prompt="מה היתרון של decoupled head (cls ו-reg בשני תתי-רשתות נפרדים) על coupled head (שניהם באותה convolution)?",
    options=[
        "חוסך זיכרון GPU.",
        "מנתק קונפליקט ב-gradient בין שתי משימות — classification רוצה invariance, regression רוצה precision. הפרדה משפרת mAP בכ-1-1.5 נקודות.",
        "מאפשר לאמן על פחות epochs.",
        "נדרש ע\"י anchor-free."
    ],
    correct=1,
    answer=(
        "ההרציונל נטבע ב-YOLOX (2021): classification דורש feature invariant לmicro-shifts (אחרת תייג נכון גם אם החפץ זז 1 פיקסל); "
        "bbox regression דורש precision פיקסלית (כל pixel משנה את ה-IoU). שני head זהים מתחרים על אותם features — gradient conflict. "
        "הפרדה ל-2 subnetworks נפרדים (כל אחד עם 2 conv layers משלו) מאפשרת לכל משימה ללמוד features מותאמים. "
        "YOLOX הראה +1.1 mAP ב-COCO; YOLOv8 אימץ את זה עם TAL."
    ),
    gotchas="Decoupled head מגדיל חישוב בכ-10-15% — מחיר קל שמצדיק את ה-accuracy.",
    followups="מה זה TAL (Task Aligned Learner) ואיך הוא שונה מ-SimOTA?"
))

BANK.append(Q(
    qid="CV-YL-005",
    chapter=CHAPTERS[0],
    title="YOLO v8n, v8s, v8m, v8l, v8x — מה לבחור?",
    difficulty="בינוני",
    prompt="בפרויקט RoadGuard השתמשת ב-YOLOv8n; בפרויקט Turkey Business ב-YOLOv8s. למה לא אותו גודל בשניהם?",
    options=[
        "YOLOv8n יותר מדויק.",
        "YOLOv8n רץ ב-browser עם onnxruntime-web ב-<100ms על טלפון ממוצע — הכרחי ל-RoadGuard (detection client-side). YOLOv8s רץ על GCP e2-micro (CPU) עם ~300ms/frame — מאוזן לדיוק על street cameras.",
        "YOLOv8n לא תומך בפיינט-יון.",
        "אין הבדל אמיתי."
    ],
    correct=1,
    answer=(
        "**YOLOv8n** (~3.2M params, 8.7 GFLOPs): נבחר ל-RoadGuard כי ה-detection רץ בדפדפן של האזרח עם onnxruntime-web — "
        "חייב להיות קטן מספיק שייטען ב-3G ויסיים inference בפחות מ-200ms על טלפון שנתיים. "
        "**YOLOv8s** (~11.2M params, 28.6 GFLOPs): נבחר ל-Turkey Business כי רץ על GCP e2-micro (2 vCPU, 1GB RAM). "
        "הוא מזהה אנשים רחוקים (חפצים קטנים — 20-30px) טוב יותר מ-n. הקצב של sample כל 40s מאפשר 300ms inference בלי baggage. "
        "היחסים: n vs s = פי 2 במספר הפרמטרים, +2-3 ב-mAP על COCO, פי 2-3 בזמן inference."
    ),
    project="RoadGuard + Turkey Business",
    gotchas="v8m/l/x עדיפים לדיוק אך לא מעשיים ללא GPU. ב-CPU, v8s הוא לרוב ה-sweet spot.",
    followups="איך תדע שעברת את הנקודה של diminishing returns כשאתה עולה בגודל?"
))

BANK.append(Q(
    qid="CV-YL-006",
    chapter=CHAPTERS[0],
    title="YOLO26 vs YOLOv11 — מה החידוש?",
    difficulty="מתקדם",
    prompt="YOLO26 (2026) הוכרז כ-NMS-free. מה המשמעות הטכנית של זה?",
    options=[
        "ה-NMS רץ על GPU בלבד.",
        "הראש חוזה bbox אחד-לאחד (one-to-one matching) במקום one-to-many, ולכן לא נדרש NMS post-processing — מקצר latency ב-~5-10% ומאפשר export נקי יותר ל-edge devices.",
        "NMS הוחלף ב-soft-NMS.",
        "NMS נשאר, רק מאיץ."
    ],
    correct=1,
    answer=(
        "בדיטקטורים מסורתיים כל head חוזה הרבה bbox overlapping סביב אותו חפץ (one-to-many), "
        "ולכן NMS מסיר כפילויות לפי IoU threshold. חסרון: NMS הוא non-differentiable, תלוי hyperparameter, ובפועל צוואר בקבוק ב-latency על edge. "
        "**YOLO26** משתמש בגישה שמקורה ב-DETR: one-to-one matching בזמן אימון (כל GT מקבל prediction יחיד מתוך Hungarian assignment), "
        "ולכן ה-inference מוציא set of bboxes ייחודי ללא כפילויות. אין NMS, אין hyperparameter להכוון, ההזוי גם export ל-ONNX/OpenVINO קל יותר. "
        "בפרויקט Real_Time_CV_Object_Tracking_YOLO26 זה קריטי — 10 layers חיות על CPU לא יכולות לשאת NMS על כל frame."
    ),
    project="Real_Time_CV_Object_Tracking_YOLO26",
    gotchas="One-to-one דורש יותר epochs של אימון להתייצב. בדאטה קטן אפשר לראות ירידה ב-mAP.",
    followups="איך Hungarian matching עובד? מה ה-cost function?"
))

BANK.append(Q(
    qid="CV-YL-007",
    chapter=CHAPTERS[0],
    title="מהו SPPF ולמה יש רק אחד?",
    difficulty="מתקדם",
    prompt="SPPF (Spatial Pyramid Pooling — Fast) מופיע בסוף ה-backbone. מה הוא עושה ולמה חשוב?",
    options=[
        "מייבא משקלי pretrained.",
        "מבצע max-pool ב-3 kernel sizes (5×5, 9×9, 13×13) ומחבר אותם — כך ה-backbone 'רואה' כמה receptive fields במקביל ומאחד semantic context לכל scale.",
        "מסיר פיקסלים חריגים.",
        "מייצר anchors."
    ],
    correct=1,
    answer=(
        "**SPP** המקורי (YOLOv3) הריץ 3 max-pools במקביל. **SPPF** (YOLOv5+) מריץ אותם ברצף — מבחינת תוצאה זהה, מבחינת זמן פי 2 מהיר. "
        "התפקיד: אחרי שהרשת עברה דרך stride 32, כל פיקסל מכסה 32×32 פיקסלים מקוריים. SPPF מוסיף 'שכבה' של receptive field גדולים יותר (160×160 אפקטיבי) "
        "ומחבר ל-feature. זה קריטי לחפצים גדולים או לחפצים עם הקשר חשוב (רכב בסצנת רחוב). "
        "יש רק אחד כי זה יקר חישובית, ולרוב רוצים אותו ב-P5 (הרזולוציה הנמוכה ביותר) שם receptive field גדולים טבעיים."
    ),
    gotchas="ב-SPPF הפעלה ברצף עם אותו kernel: לא 3 ברצף, אלא kernel=5 בשלושה רצפים — equivalent מתמטית ל-3 kernels שונים."
))

BANK.append(Q(
    qid="CV-YL-008",
    chapter=CHAPTERS[0],
    title="למה YOLO לא עושה Region Proposal?",
    difficulty="בינוני",
    prompt="Faster R-CNN משתמש ב-RPN (Region Proposal Network) לייצר מועמדים. YOLO לא. מה ההיגיון ומה ההשלכה?",
    options=[
        "YOLO אינו מדויק מספיק בלי RPN.",
        "YOLO מסתמך על כך שכל תא בגריד (P3/P4/P5) הוא כבר 'אזור מועמד' — ההנחה היא שצפיפות הגריד מכסה את רוב חפצי התמונה. חסכון חישובי ענק, מחיר של קושי עם חפצים קטנים צפופים.",
        "YOLO מקבל RPN כקלט חיצוני.",
        "YOLO מייצר anchors באותה רשת."
    ],
    correct=1,
    answer=(
        "RPN ב-Faster R-CNN מייצר ~300 proposals בטולוגיה two-stage, ואז ROI Align עבור כל proposal. זה מדויק אבל יקר. "
        "YOLO אומר: P3 (80×80) × P4 (40×40) × P5 (20×20) = 8400 candidates לכל תמונה — מספיק כיסוי לרוב המקרים. "
        "היתרון: single-shot, latency נמוכה, simple. החסרון: חפצים קרובים+קטנים (אנשים בצילום רחוב מלמעלה, 4-5 אנשים ב-10×10 פיקסלים) — כל ה-candidates נופלים על אותו תא, בעיית density. "
        "בפרויקט Turkey Business נתקלנו בזה בצילומי Hukumet Meydani — שימוש ב-imgsz=640 וגישה של sampling (לא ניתוח כל frame) מצמצם את הבעיה."
    ),
    project="Turkey Business"
))

BANK.append(Q(
    qid="CV-YL-009",
    chapter=CHAPTERS[0],
    title="imgsz — איך בוחרים?",
    difficulty="בינוני",
    prompt="ב-Turkey Business בחרת imgsz=640. מה ההיגיון ומה היית עושה אם היית רוצה לזהות license plates?",
    options=[
        "640 הוא ברירת המחדל, אין סיבה לשנות.",
        "640 בוחן את התמונה ב-80×80/40×40/20×20 feature maps — הפיקסל הקטן ביותר ב-P3 הוא 8×8 בפיקסלים מקוריים. אם אדם <8px הוא יוחמץ. ללוחית רישוי צריך imgsz גבוה יותר (1280) כי הלוחית בכלל הפריים קטנה יותר מאדם.",
        "imgsz גדול תמיד עדיף.",
        "imgsz תלוי רק ב-batch size."
    ],
    correct=1,
    answer=(
        "**מתמטיקה**: ב-imgsz=640, stride 8 של P3 = 80×80 feature map. כל 'פיקסל' של feature map רואה 8×8 פיקסלים במקור. "
        "אם אדם מופיע ב-5×5 פיקסלים — הוא פחות מתא אחד של P3, הסתברות לגילוי גרועה. "
        "**Turkey Business** (640): אנשים בצילום רחוב הם לרוב 30-80 פיקסלים — נופלים על כמה תאי P3 — מזוהים טוב. "
        "**LPR** (Real_Time_CV_Object_Tracking_YOLO26): עושים two-stage — YOLO ראשון מוצא רכב, crop לרכב, YOLO שני (plate finder) מריץ על ה-crop ב-imgsz גבוה (לרוב 640 על crop של 200×200). "
        "אם היית רוצה לזהות plates ישירות ב-full frame — היית צריך imgsz=1920+ עם GPU."
    ),
    project="Turkey Business + Real_Time_CV_Object_Tracking_YOLO26",
    gotchas="imgsz גדול = latency גדל ריבועית (640→1280 = פי 4 זמן), VRAM גדל פי 4.",
    followups="למה בחרת דווקא two-stage LPR ולא end-to-end?"
))

BANK.append(Q(
    qid="CV-YL-010",
    chapter=CHAPTERS[0],
    title="conf threshold — משמעות ובחירה",
    difficulty="בסיסי",
    prompt="בפרויקט Turkey Business conf=0.30. למה לא conf=0.50 (ברירת המחדל)?",
    options=[
        "0.30 נותן יותר true positives אבל יותר false positives. בצילום רחוב שבו כל detection מוזן ל-appearance re-ID ו-anomaly gate, נכון יותר לכסות recall גבוה; המערכת שלב 2 מסננת את ה-FP.",
        "0.30 פי 2 מהיר.",
        "0.50 לא עובד עם YOLOv8s.",
        "המודל אומן עם 0.30."
    ],
    correct=0,
    answer=(
        "conf threshold הוא hyperparameter ב-inference בלבד (לא קשור לאימון). הוא מסנן predictions שבהן הביטחון נמוך. "
        "**0.50**: המלצת ברירת מחדל של Ultralytics, מאוזן בין precision ל-recall על COCO. "
        "**0.30** (Turkey Business): בחירה מדעית — מכיוון שהפרויקט מוסר detections ל-re-ID וסטטיסטיקות מצטברות, "
        "עדיף להחמיץ FP שייסגרו ב-re-ID (לא יהיה להם signature תואם) מאשר להחמיץ אדם שלא נספר כלל. "
        "זה לא conf 'טוב יותר' — זה conf שנבחר לקונטקסט של pipeline עם שלבים בהמשך. "
        "**RoadGuard** דווקא conf גבוה (0.5-0.6) כי כל detection מוביל להחלטת סוכן (urgent/standard) — FP עולים במעורבות אנושית."
    ),
    project="Turkey Business",
    followups="איך תקבע conf ב-production? על דאטה validation? על פידבק אמיתי?"
))


# ==========================================================================
# Chapter 2: Detection Metrics (10 questions)
# ==========================================================================

BANK.append(Q(
    qid="CV-MT-001",
    chapter=CHAPTERS[1],
    title="IoU — הגדרה ונוסחה",
    difficulty="בסיסי",
    prompt="מה הנוסחה של IoU בין bbox חזוי B_p ל-ground truth B_g?",
    options=[
        "IoU = |B_p ∩ B_g| / |B_p ∪ B_g|",
        "IoU = |B_p ∩ B_g| / |B_p|",
        "IoU = |B_p| / |B_g|",
        "IoU = 1 − (distance between centers)"
    ],
    correct=0,
    answer=(
        "IoU (Intersection over Union, Jaccard index) = שטח החפיפה / שטח האיחוד. "
        "טווח 0 (אין חפיפה) עד 1 (חפיפה מלאה). "
        "**ברירת מחדל ב-COCO**: TP דורש IoU ≥ 0.5. ב-autonomous driving לרוב דורשים 0.7+.\n\n"
        "**חישוב מעשי**:\n"
        "x1_i = max(x1_p, x1_g), y1_i = max(y1_p, y1_g)\n"
        "x2_i = min(x2_p, x2_g), y2_i = min(y2_p, y2_g)\n"
        "inter = max(0, x2_i-x1_i) * max(0, y2_i-y1_i)\n"
        "union = area_p + area_g − inter\n"
        "IoU = inter / union"
    ),
    gotchas="IoU לא מעניש רחוק מאוד מהיעד — שני boxes ללא חפיפה הם IoU=0, לא משנה אם הם 10 או 1000 פיקסלים רחוקים. לכן GIoU/CIoU ב-loss.",
    followups="מה זה GIoU? למה CIoU הוא ברירת המחדל ב-YOLOv8?"
))

BANK.append(Q(
    qid="CV-MT-002",
    chapter=CHAPTERS[1],
    title="mAP — מה זה 'mean' ומה 'Average'?",
    difficulty="בינוני",
    prompt="מה מייצגות המילים 'mean' ו-'Average' במדד mAP?",
    options=[
        "mean = ממוצע של precision, Average = ממוצע של recall.",
        "Average = שטח מתחת לעקומת PR של קלאס יחיד (AP לקלאס); mean = ממוצע ה-AP על פני כל הקלאסים.",
        "שניהם אותו דבר, רק accent שונה.",
        "mean = על תמונות, Average = על bboxes."
    ],
    correct=1,
    answer=(
        "**AP (Average Precision)** לקלאס יחיד = השטח מתחת לעקומת Precision-Recall. הוא מחושב ע\"י חישוב P,R בהרבה conf thresholds, יצירת עקומה, ואינטגרל. "
        "**mAP (mean AP)** = ממוצע פשוט של כל ה-AP על פני כל הקלאסים. "
        "**mAP@0.5** = AP עם IoU threshold 0.5 ל-TP (מקלה). "
        "**mAP@0.5:0.95** = הרבה יותר קשה — ממוצע של AP ב-10 IoU thresholds (0.5, 0.55, ..., 0.95). זה המדד הרשמי של COCO. "
        "במאמרים כשכותבים סתם 'mAP' הכוונה לרוב ל-mAP@0.5:0.95."
    ),
    gotchas="COCO AP לפעמים סובל מ-11-point interpolation vs all-points. ה-pycocotools משתמש ב-101-point.",
    followups="למה mAP@0.5:0.95 קשה יותר? מה הקלאס שהכי הורס את ה-mAP לך?"
))

BANK.append(Q(
    qid="CV-MT-003",
    chapter=CHAPTERS[1],
    title="Precision, Recall — הסתירה הבלתי-פתירה",
    difficulty="בסיסי",
    prompt="מה משמעות Precision ו-Recall ב-object detection, ולמה הם סותרים?",
    options=[
        "Precision מודד speed, Recall מודד accuracy.",
        "Precision = TP / (TP+FP) = 'מה אחוז ה-detections שלי נכון?'; Recall = TP / (TP+FN) = 'מה אחוז החפצים האמיתיים תפסתי?'. הורדת conf מעלה Recall אבל גם מכניסה יותר FP → מוריד Precision.",
        "הם לא סותרים — אפשר להעלות שניהם.",
        "Precision = IoU, Recall = mAP."
    ],
    correct=1,
    answer=(
        "**Precision** = 'כמה מה-detections שלי אמיתיים'. גבוה = אני לא מזהה שטויות.\n"
        "**Recall** = 'כמה מהאמיתיים תפסתי'. גבוה = אני לא מחמיץ.\n"
        "**Tradeoff**: conf threshold נמוך → יותר predictions → Recall↑ אבל גם הרבה FP → Precision↓.\n"
        "**איך לבחור?**\n"
        "- אבטחה/התראות fire (Real_Time_CV): Precision גבוה (FP עולה בהודעה שגויה)\n"
        "- crowd counting (Turkey Business): Recall גבוה (re-ID יסנן FP, אבל אדם שלא נספר — אבוד)\n"
        "- RoadGuard: מאוזן (FP מגיע לאופרטור, FN מחמיץ בור)"
    ),
    project="Real_Time_CV, Turkey Business, RoadGuard",
    gotchas="בעסק: 'Recall of 90% at Precision 95%' זה ניסוח פרקטי, לא mAP."
))

BANK.append(Q(
    qid="CV-MT-004",
    chapter=CHAPTERS[1],
    title="NMS — איך עובד",
    difficulty="בינוני",
    prompt="מה שלבי הפעולה של NMS (Non-Max Suppression) הקלאסי?",
    options=[
        "מיון לפי IoU, מחיקה של הראשון.",
        "1) מיון boxes לפי confidence יורד. 2) לקחת את הראשון (ה-box עם confidence הכי גבוה). 3) מחיקה של כל box אחר עם IoU≥threshold לזה שנבחר. 4) חזרה ל-2 עם הנותרים.",
        "NMS הוא random sampling.",
        "NMS מאומן כחלק מהמודל."
    ],
    correct=1,
    answer=(
        "**אלגוריתם**:\n"
        "```\n"
        "sort boxes by conf desc\n"
        "keep = []\n"
        "while boxes not empty:\n"
        "    top = boxes.pop(0)\n"
        "    keep.append(top)\n"
        "    boxes = [b for b in boxes if IoU(b, top) < thr]\n"
        "return keep\n"
        "```\n"
        "**ברירת מחדל**: IoU threshold = 0.45-0.5 (YOLOv8 = 0.7 ב-inference).\n"
        "**Soft-NMS**: במקום למחוק boxes חופפים, מוריד את ה-conf שלהם (לינארית או גאוסיאני). משמש בצפיפויות גבוהות.\n"
        "**Class-aware NMS**: מריץ NMS בנפרד לכל class — שני boxes מ-classes שונים יכולים לחפוף."
    ),
    gotchas="NMS רץ על CPU בברירת מחדל ב-Ultralytics — יכול להיות צוואר בקבוק אם יש אלפי predictions.",
    followups="מה זה WBF (Weighted Boxes Fusion)? במה הוא עדיף על NMS?"
))

BANK.append(Q(
    qid="CV-MT-005",
    chapter=CHAPTERS[1],
    title="Confusion Matrix ב-detection",
    difficulty="בינוני",
    prompt="איך בונים confusion matrix ב-detection, שזה בעיה מורכבת מ-classification?",
    options=[
        "אי אפשר — confusion matrix רק ל-classification.",
        "לכל detection עם IoU≥thr ל-GT מאותו class: TP. IoU≥thr לקלאס אחר: confusion (מעמדים בתא של הקלאסים הרלוונטיים). בלי התאמה ל-GT: FP (עמודת background). GT ללא התאמה: FN (שורת background).",
        "סופרים רק TP לכל class.",
        "בונים שני confusion matrices — אחד ל-location אחד ל-class."
    ],
    correct=1,
    answer=(
        "**הבעיה**: classification הוא 1 הוא 1 — לכל input יש label אחד חזוי וlabel אחד אמיתי. "
        "**Detection**: יכול להיות shifted TP (מצאת חפץ אבל גבול לא מדויק), מעבר (זיהית אדם כלביא), FP (המצאת חפץ), FN (פספסת).\n\n"
        "**בפועל** ב-Ultralytics: matrix של (K+1)×(K+1) כאשר K = classes. השורה האחרונה/עמודה = background.\n"
        "- [true_class, pred_class] += 1 לכל הזוגות matched (IoU≥thr)\n"
        "- [true_class, background] += 1 ל-GT שלא נמצאו = FN\n"
        "- [background, pred_class] += 1 ל-predictions בלי GT תואם = FP\n"
        "זה דומה לדוח הקלסיפיקציה ב-RoadGuard — 4 קלאסים (D00, D10, D20, D40) + background."
    ),
    project="RoadGuard",
    followups="מה הקלאס שהכי מתבלבל עם אחרים בפרויקט שלך? למה?"
))

BANK.append(Q(
    qid="CV-MT-006",
    chapter=CHAPTERS[1],
    title="MOTA ו-MOTP — מדדים ל-Tracking",
    difficulty="מתקדם",
    prompt="בפרויקט Real_Time_CV (YOLO26 tracking), איך תמדוד איכות של tracking מעבר לסתם detection?",
    options=[
        "mAP בלבד.",
        "MOTA = 1 - (FN + FP + IDSW) / GT. מחשיב גם detection errors וגם ID switches. MOTP = ממוצע IoU של ה-matched pairs — מדידת דיוק מקומי. גם HOTA (חדש, 2020) שמחליף MOTA בכמה מאמרים כי הוא פחות biased.",
        "רק מספר ה-tracks.",
        "רק אורך ה-tracks."
    ],
    correct=1,
    answer=(
        "**MOTA** (Multi-Object Tracking Accuracy):\n"
        "MOTA = 1 - (FN + FP + IDSW) / Σ GT\n"
        "- FN = חפץ אמיתי שלא זוהה\n"
        "- FP = זוהה חפץ שלא קיים\n"
        "- IDSW (ID Switch) = track שינה ID על אותו חפץ — הבעיה הכי כואבת ב-Turkey Business: אותו אדם נספר כמה פעמים בגלל re-ID חלש.\n\n"
        "**MOTP** = ממוצע IoU של matched pairs. נפרד מ-MOTA.\n\n"
        "**HOTA** (2020, Luiten et al.): מפצל ל-DetA (detection) ו-AssA (association). פחות sensitive לפרופורציות של GT. "
        "בפרויקט Real_Time_CV — כשמבקשים במצלמת רחוב דלילה ID stability גבוה, HOTA מציג ביצועים מציאותיים יותר מ-MOTA."
    ),
    project="Real_Time_CV, Turkey Business",
    gotchas="MOTA יכול להיות שלילי (כשיש יותר שגיאות מ-GT).",
    followups="מה זה IDF1 ולמה הוא לעתים מעניין יותר מ-MOTA?"
))

BANK.append(Q(
    qid="CV-MT-007",
    chapter=CHAPTERS[1],
    title="AP by size — small / medium / large",
    difficulty="בינוני",
    prompt="COCO מדווח AP_small, AP_medium, AP_large. מה הספים ולמה זה חשוב לפרויקטי street camera?",
    options=[
        "<10, 10-100, >100 פיקסלים.",
        "AP_small = חפצים < 32² px, medium = 32²-96² px, large = > 96² px. במצלמות רחוב מלמעלה רוב האנשים הם small, ולכן AP_small הוא המדד שמשקף את הביצוע האמיתי.",
        "<100, 100-500, >500.",
        "לא חשוב — COCO אומר ממוצע."
    ],
    correct=1,
    answer=(
        "**הספים** (area ב-pixels, לתמונה של 640×640):\n"
        "- small: area < 32² = 1024 px² (≈ 32×32)\n"
        "- medium: 32² ≤ area < 96² (≈ 96×96)\n"
        "- large: area ≥ 96² = 9216 px²\n\n"
        "במצלמת רחוב מלמעלה (Turkey Business, Real_Time_CV):\n"
        "- אדם רחוק: 15×25 = 375 px² → small\n"
        "- רכב רחוק: 40×25 = 1000 px² → small\n"
        "- אדם קרוב: 80×160 = 12800 px² → large\n\n"
        "**המסקנה**: בפרויקט שלך AP_small הוא המדד שמשנה. YOLOv8s עם imgsz=640 נותן AP_small ~25-30 בלבד, AP_large 50+. "
        "זה מסביר למה Turkey Business דוגם sample כל 40s — לייצר מספיק frames 'טובים' סטטיסטית."
    ),
    project="Turkey Business, Real_Time_CV"
))

BANK.append(Q(
    qid="CV-MT-008",
    chapter=CHAPTERS[1],
    title="KS test ו-AUC — למה Beirut השתמש בשניהם?",
    difficulty="מתקדם",
    prompt="בפרויקט Beirut דיווחת על AUC=0.901 ו-KS=0.666 על מסווג CLIP לנזק. מה הסיבה לשני מדדים?",
    options=[
        "שניהם אותו דבר, כפילות.",
        "AUC מודד sortable separability (האם המסווג ממיין את הדגימות נכון), אבל יכול להיות גבוה כשחיתוך הערך האופטימלי רחוק. KS = max|F_pos(t) − F_neg(t)| — מודד את המרחק בפועל של ההתפלגויות ונותן את החיתוך הנכון לייצור הטבלה.",
        "KS חליפי ל-mAP.",
        "AUC רק ל-classification binary."
    ],
    correct=1,
    answer=(
        "**AUC** (Area Under ROC) = הסתברות שהמסווג ידרג דגימה positive גבוה יותר מ-negative אקראית. AUC=0.9 מעולה — סדר טוב.\n"
        "**KS (Kolmogorov-Smirnov)** = מרחק מקסימלי בין ה-CDFs של החיובים מול השליליים. KS=0.666 פירושו שיש threshold שמפריד את 66.6% של החיובים מה-66.6% של השליליים.\n\n"
        "למה שניהם? AUC יכול להיות 0.9 עם KS=0.4 — ממיין טוב אבל אין חיתוך מוחלט. KS אומר לך גם 'יש נקודה שבה ההתפלגויות ממש נפרדות'.\n\n"
        "**Beirut context**: המסווג של בניינים חשודים לנזק (top-K ranking). AUC גבוה אומר שה-ranking טוב — מאשר את הציר של השליפה. KS בינוני (0.666) אומר שיש overlap — יש בניינים 'חשודים' שלא ניתנים להפרדה ויזואלית לפני אינספקציה ידנית."
    ),
    project="Beirut Street-View",
    gotchas="KS רגיש לגדלי מדגם. עם <100 דגימות בכל קבוצה הוא רעשן."
))

BANK.append(Q(
    qid="CV-MT-009",
    chapter=CHAPTERS[1],
    title="ROC ולמה לא תמיד מתאים",
    difficulty="מתקדם",
    prompt="מתי ROC curve מטעה במסווג detection, ומה התחליף?",
    options=[
        "ROC תמיד מתאים.",
        "כשיש class imbalance קיצוני (10 אנומליות מתוך 10,000 frames — Turkey Business crowd anomaly gate). ROC לא עונש FPR כי הדנומינטור (TN) ענק. PR curve עדיף — גם precision וגם recall נשארים משמעותיים.",
        "רק ל-multi-class.",
        "רק ל-regression."
    ],
    correct=1,
    answer=(
        "**הבעיה**: ROC = TPR מול FPR. FPR = FP / (FP + TN). כשיש המון TN (רוב התמונות לא מכילות אנומליה), FPR קטן גם כשיש הרבה FP בפועל.\n"
        "דוגמה: 10,000 frames ללא אנומליה, 100 אנומליות אמיתיות. המסווג מסמן 500 כ-אנומליה (100 TP + 400 FP).\n"
        "FPR = 400 / 10,000 = 4% — נראה טוב.\n"
        "Precision = 100 / 500 = 20% — בפועל גרוע!\n\n"
        "**Turkey Business anomaly gate**: כל sample (40s) מייצר candidate anomaly. אחוז הקטן של אנומליות אמיתיות = class imbalance. שם PR-AUC הוא המדד האמיתי.\n"
        "**Beirut**: פחות קיצוני (בניינים חשודים הם ~5%) — שם AUC עדיין שימושי."
    ),
    project="Turkey Business",
    followups="מה זה Average Precision כ-approximation של שטח PR? למה 11-point interpolation מוותר עליו?"
))

BANK.append(Q(
    qid="CV-MT-010",
    chapter=CHAPTERS[1],
    title="GroupKFold — הפאזל של Beirut",
    difficulty="מתקדם",
    prompt="בפרויקט Beirut בחרת 5-fold GroupKFold עם group=sequence. למה לא KFold רגיל?",
    options=[
        "GroupKFold מהיר יותר.",
        "תמונות מאותו Mapillary sequence הן near-duplicates (frames צמודים של אותו רחוב). KFold רגיל ישים אותן בשתי חטיבות — train ו-test רואים כמעט אותה תמונה, ה-CV overestimate accuracy. GroupKFold מבטיח sequence שלם נשאר באותה חטיבה → CV מציאותי.",
        "GroupKFold הוא default ב-sklearn.",
        "GroupKFold מייצר פחות folds."
    ],
    correct=1,
    answer=(
        "**הבעיה**: Data Leakage. Mapillary sequence הוא רצף תמונות ממצלמה אחת שעוברת ברחוב. frames רצופים נראים כמעט זהים (הבניין זז ב-2 פיקסלים).\n\n"
        "אם tan KFold: tree 0 מאמן על 80% random של frames, test על 20% random. התוצאה: המודל 'ראה' בניין X מזווית 1, ונבחן על בניין X מזווית 2. AUC=0.98 — מרמה, לא יכליל לסצנה חדשה.\n\n"
        "**GroupKFold עם group=sequence**: כל sequence שלם בחטיבה אחת. train_fold לא מכיל frame מאותו sequence של test_fold. התוצאה ב-Beirut: AUC=0.901 — מציאותי.\n\n"
        "**הטיפ לראיון**: כל פעם שיש structured correlation (time, geography, user, session) — GroupKFold או StratifiedGroupKFold. לא KFold נאיבי.\n\n"
        "**RoadGuard**: אותה עקרון — reports מאותו submission user לא יפוזרו בין train/test (אחרת המודל לומד את הצילום של היוזר, לא את הפגם)."
    ),
    project="Beirut Street-View + RoadGuard",
    gotchas="StratifiedGroupKFold (sklearn 1.0+) שומר גם class balance — שימושי כשיש בעיית imbalance.",
    followups="איך תזהה data leakage בפרויקט חדש?"
))


# ==========================================================================
# Chapter 3: Training, Finetuning & Augmentation (10 questions)
# ==========================================================================

BANK.append(Q(
    qid="CV-TR-001",
    chapter=CHAPTERS[2],
    title="Transfer Learning — fine-tune vs feature extraction",
    difficulty="בסיסי",
    prompt="שני חוקרים מתחילים מ-YOLOv8s pretrained על COCO. אחד מקפיא את ה-backbone, השני פותח הכל. מתי לבחור מה?",
    options=[
        "תמיד לפתוח הכל.",
        "Freeze backbone כשהדאטה שלך קטן ודומה ל-COCO (אנשים, רכבים). Unfreeze כשהדאטה שונה סמנטית (צילומי רנטגן, אינפרא-אדום) או שיש לך עשרות אלפי תמונות.",
        "להקפיא תמיד — מהיר יותר.",
        "לא משנה, התוצאה זהה."
    ],
    correct=1,
    answer=(
        "**Freeze backbone**: מאמן רק את ה-head. יתרון: מהיר, פחות overfitting, דאטה קטן מספיק.\n"
        "**Unfreeze full**: מאמן את הכל. יתרון: המודל מסתגל לדומיין חדש.\n\n"
        "**RoadGuard**: YOLOv8n על RDD2022. דאטה ~10K תמונות, classes דומים ל-COCO (objects on road). אפשר להתחיל frozen, ואז unfreeze אחרי 20 epochs (gradual unfreezing) — אסטרטגיה שנותנת את הטוב משני העולמות.\n\n"
        "**Turkey Business**: pretrained COCO עובד מצוין כי classes (person, vehicle) הם אותם classes של COCO. לא צריך fine-tune בכלל!\n\n"
        "**Beirut Building Damage**: CLIP frozen + logistic regression בראש. אופטימלי כאשר הדאטה קטן (~2000 labeled images) וה-feature extractor (CLIP) כבר חזק."
    ),
    project="RoadGuard, Turkey Business, Beirut",
    gotchas="ב-PyTorch, freeze = set requires_grad=False. לא לשכוח לגם לא להכניס ל-optimizer param_groups."
))

BANK.append(Q(
    qid="CV-TR-002",
    chapter=CHAPTERS[2],
    title="Mosaic augmentation — איך ולמה",
    difficulty="בינוני",
    prompt="Mosaic (הושק ב-YOLOv4) הוא הטריק המרכזי של data augmentation ב-YOLO. מה הוא עושה?",
    options=[
        "מסובב כל תמונה ב-90°.",
        "לוקח 4 תמונות random, מורכיב אותן ל-2x2 grid אחד, ומשתמש בהרכב כתמונת אימון אחת. כל אחד מה-bboxes עובר התאמה ל-grid החדש. התוצאה: המודל רואה עד 4x יותר חפצים בכל batch, כולל חפצים באזורים שוליים.",
        "מוסיף רעש לבן.",
        "מעביר canal RGB לאפור."
    ],
    correct=1,
    answer=(
        "**המנגנון**:\n"
        "1. בחר 4 תמונות random מהאימון\n"
        "2. חתוך כל אחת לקצוות random\n"
        "3. הדבק ב-2x2 grid (חלק מהתמונה לפינה העליונה-שמאלית, חלק לתחתונה-שמאלית וכו')\n"
        "4. חשב bboxes מחדש — חפץ שנחתך חצי → bbox מוקטן, חפץ שלם → bbox שלם בתוך ה-grid\n"
        "5. resize ל-imgsz הסופי\n\n"
        "**יתרונות**:\n"
        "- Batch effective = 4x (כל image טעון = 4 images לוגיים)\n"
        "- חפצים באזורים שוליים (רוב ה-datasets מרכזיים חפצים ב-center) — משפר generalization\n"
        "- חפצים small — נוצרים טבעית עוד מהם\n"
        "**מכבים ב-10 epochs אחרונים** כדי שהמודל יראה תמונות 'רגילות' ויתאזן.\n"
        "**אזהרה ל-Real_Time_CV**: Mosaic לא עובד על tracking — כל frame של video צריך להיות בלי scramble. לכן training נעשה על תמונות בודדות ואז val על video."
    ),
    project="Real_Time_CV",
    gotchas="Ultralytics: close_mosaic=10 = מכבה ב-10 epochs אחרונים.",
    followups="מה זה mixup? למה Ultralytics משאיר אותו כברירת מחדל על 0?"
))

BANK.append(Q(
    qid="CV-TR-003",
    chapter=CHAPTERS[2],
    title="Class imbalance ב-RoadGuard",
    difficulty="מתקדם",
    prompt="ב-RDD2022 יש ~4 קלאסים אבל D00 (longitudinal cracks) יותר נפוץ פי 10 מ-D40 (potholes). איך תטפל?",
    options=[
        "מתעלמים — YOLO אוטומטית מאזן.",
        "שלוש גישות: (1) Weighted sampler — בחירת דוגמאות מה-minority classes בהסתברות גבוהה יותר. (2) Focal loss — מקנוס בזמן אימון על easy negatives ובזמן הזה מחזק learning על hard positives. (3) Augmentation ייעודי ל-minority — אם 90% עלי D00, אגמנטציה אגרסיבית רק של D40 images.",
        "רק data augmentation פתרון.",
        "רק weighted loss."
    ],
    correct=1,
    answer=(
        "**YOLOv8 ברירת מחדל**: מאפשר cls_pw (class positive weight) כ-argument. אם class 3 (D40) מופיע פי 10 פחות, ניתן לשים cls_pw = [1, 1, 1, 10].\n\n"
        "**Focal Loss** (γ=2, α=0.25):\n"
        "FL = -α(1-p)^γ log(p)\n"
        "כשmodel כבר חוזה נכון (p גבוה), (1-p)^γ קטן → תרומה קטנה ל-gradient. כשlow (p קטן), החישוב גדול → focusing.\n\n"
        "**RoadGuard בפועל**: השתמשת ב-policy.yaml עם thresholds שונים ל-classes. זה trick — במקום לשנות אימון, שינית את ה-decision layer. D40 יכול להיות עם conf=0.3 (גרור) כי FP לא כזה יקר; D00 עם conf=0.5 (עלה verdict urgent).\n\n"
        "**Trick רב-עוצמה**: confidence-aware agent. שני מודלים, אחד sensitive למעט class, השני מאוזן. הסכמה ביניהם → trigger."
    ),
    project="RoadGuard",
    followups="מה זה Class Balanced Loss (CB Loss)? מתי עדיף על focal?"
))

BANK.append(Q(
    qid="CV-TR-004",
    chapter=CHAPTERS[2],
    title="Learning Rate Schedules — cosine annealing",
    difficulty="בינוני",
    prompt="Ultralytics משתמש ב-cosine LR schedule. מה ההיגיון ומה הפרמטרים המרכזיים?",
    options=[
        "LR יורד לינארית.",
        "lr(t) = lr_0 × (1 + cos(πt/T)) / 2. מתחיל ב-warmup (3-5 epochs בהדרגה), אז עולה ל-lr_0 ויורד cosine ל-lr_f = lr_0 × 0.01. היתרון: יציאה חלקה מ-local minima בהתחלה, השקפה מדויקת בסוף.",
        "LR קבוע כל האימון.",
        "LR עולה לאורך האימון."
    ],
    correct=1,
    answer=(
        "**אלגוריתם**:\n"
        "```python\n"
        "lr(t) = lr_0 * ((1 + cos(π * t/T)) / 2) * (1 - lrf) + lrf*lr_0\n"
        "```\n"
        "כאשר t=epoch, T=total epochs, lrf=final LR ratio (default 0.01).\n\n"
        "**Warmup** (3 epochs ב-YOLOv8): LR מתחיל מ-0, עולה לinearly ל-lr_0. נחוץ כי:\n"
        "1. BatchNorm statistics לא יציבות בהתחלה\n"
        "2. Gradients גדולים של pretrained ו-random init head → gradient explosion\n\n"
        "**למה cosine ולא step?** Step drops (lr /= 10 every 30 epochs) הם נשקיים — המודל חווה 'שוק'. Cosine חלק, לא יוצר instabilities.\n\n"
        "**RoadGuard**: אימון YOLOv8n על RDD2022 ~100 epochs, lr0=0.01, lrf=0.01. cosine הוריד את ה-LR ל-0.0001 בסוף — מאפשר fine-tuning של בסיס."
    ),
    project="RoadGuard",
    gotchas="ב-fine-tuning (לא אימון מאפס), lr0 צריך להיות נמוך יותר (0.001 במקום 0.01)."
))

BANK.append(Q(
    qid="CV-TR-005",
    chapter=CHAPTERS[2],
    title="Early stopping — מתי לעצור?",
    difficulty="בסיסי",
    prompt="איך Ultralytics מחליט מתי להפסיק אימון? מה ה-patience?",
    options=[
        "קבוע 100 epochs תמיד.",
        "פטיינס=50 על default. אם fitness (combination של metrics) לא השתפר ב-50 epochs רצופים, עצור. fitness = 0.1*mAP@0.5 + 0.9*mAP@0.5:0.95. נרמול שלם: מתעלם מ-noise ב-early stages.",
        "מחליט רנדומלית.",
        "אין early stopping ב-YOLOv8."
    ],
    correct=1,
    answer=(
        "**המנגנון**: Ultralytics עוקב אחרי 'fitness' (weighted metrics). אם אין שיפור ב-patience epochs (ברירת מחדל 50), עצור.\n\n"
        "**Fitness** = 0.0*mAP50 + 0.1*mAP50 + 0.9*mAP@0.5:0.95 (בתנאים חדשים).\n\n"
        "**Patience ארוך מדי**: מבזבז GPU time.\n"
        "**Patience קצר מדי**: יכול לעצור בdip של noise, לפני שיפור אמיתי.\n"
        "**המלצה**: patience=30-50 לאימון גדול, 10-15 לfine-tuning.\n\n"
        "**RoadGuard context**: RDD2022 קטן יחסית, אימון מתכנס ב-~80 epochs. עם patience=30, ייתכן שהאימון נעצר ב-epoch 60 — חוסך 20 epochs של GPU.\n\n"
        "**Turkey Business**: אין אימון — pretrained. אין שאלה של early stopping."
    ),
    project="RoadGuard",
    followups="מה זה best.pt ו-last.pt? למה Ultralytics שומר את שניהם?"
))

BANK.append(Q(
    qid="CV-TR-006",
    chapter=CHAPTERS[2],
    title="HSV augmentation — שני בפריקל Beirut",
    difficulty="מתקדם",
    prompt="בפרויקט Beirut אתה מאמן על תמונות Mapillary מ-2014-2024. איזה augmentation הכי קריטי?",
    options=[
        "שום augmentation.",
        "HSV (Hue/Saturation/Value) הוא קריטי — תמונות מ-2014 היו בחילוף טון ובאיזון לבן שונה. בלעדיה המודל לומד את הצבע של המצלמה, לא של החפץ. גם rotation קטן (±10°) כי Mapillary לפעמים מסובב panoramas.",
        "Mosaic בלבד.",
        "Cutout בלבד."
    ],
    correct=1,
    answer=(
        "**הבעיה ב-Beirut**: 43,611 תמונות מכמה מצלמות שונות (GoPro, iPhones, dedicated mapillary cams), לאורך 10 שנים. כל מצלמה עם חתימת צבע שונה.\n\n"
        "**אם לא תשתמש ב-HSV aug**: המודל ילמד שIP5 מ-2015 = damaged, או שGoPro = buildings. הוא לא ילמד נזק אמיתי.\n\n"
        "**HSV augmentation ב-Ultralytics**:\n"
        "- hsv_h=0.015 (H shift ±1.5%)\n"
        "- hsv_s=0.7 (S scale ±70%)\n"
        "- hsv_v=0.4 (V scale ±40%)\n"
        "זה אגרסיבי אבל שימושי כשdataset מכיל מגוון מצלמות.\n\n"
        "**CLIP-based approach** שלך ב-Beirut: CLIP כבר invariant ל-HSV כי אומן על מיליארד תמונות מכל העולם — לכן עקפת את ההיזקקות לאימון ייעודי ואגמנטציה מורכבת. זה trick חכם.\n\n"
        "**RoadGuard**: אותה בעיה — נזק מצולם באור יום/לילה, עם flash/בלי. HSV aug חיוני."
    ),
    project="Beirut, RoadGuard",
    gotchas="HSV aug לא עובדת על אינפרא-אדום. שם צריכים augmentations שונים לגמרי."
))

BANK.append(Q(
    qid="CV-TR-007",
    chapter=CHAPTERS[2],
    title="Copy-Paste augmentation",
    difficulty="מתקדם",
    prompt="Copy-Paste (Ultralytics 'copy_paste' parameter) — מה הוא עושה ומתי זה עוזר?",
    options=[
        "מעתיק כל תמונה פעמיים.",
        "לוקח חפצים segmented ממופרדים (צריך segmentation mask — לא רק bbox) ממקום אחד בסט ומדביק אותם על תמונה אחרת. מייצר הקשרים חדשים. ובמיוחד מפעיל minority classes.",
        "מחלק את התמונה לשני חצאים.",
        "זה רק ל-classification."
    ],
    correct=1,
    answer=(
        "**המנגנון**: דוחף חפץ (עם שלו mask) מ-image_source ל-image_target. חשוב — צריך segmentation mask, לא רק bbox — כי מעתיקים את הסיליוטה.\n\n"
        "**איפה הכי עוזר**: minority classes שדרושים עוד דוגמאות. Copy-paste של pothole (D40) מ-10 תמונות על 100 תמונות חדשות = 100 דוגמאות חדשות בחינם.\n\n"
        "**Ultralytics**: copy_paste=0.5 פירושו 50% מה-batches יכילו copy-paste.\n\n"
        "**הבעיה עם צילומי רחוב חיים (Turkey Business, Real_Time_CV)**: copy-paste יוצר תמונות לא-מציאותיות. אדם 'מרחף' על כביש. זה מזיק יותר מעוזר כשaugmentation מייצר דוגמאות out-of-distribution.\n\n"
        "**המלצה**: copy-paste מעולה בנתונים עם אובייקטים static (מסמכים, מדפים, road damage) וגרוע בנתונים דינמיים (dynamic scenes)."
    ),
    project="RoadGuard (יכול להיות שימושי)",
    gotchas="RDD2022 לא מכיל segmentation masks — רק bboxes. כדי להשתמש ב-copy-paste צריך להוסיף masks ידנית."
))

BANK.append(Q(
    qid="CV-TR-008",
    chapter=CHAPTERS[2],
    title="ניהול dataset — train/val/test split",
    difficulty="בינוני",
    prompt="בפרויקט RoadGuard, מה החלוקה הנכונה של RDD2022 ל-train/val/test?",
    options=[
        "33% לכל אחד.",
        "70%/15%/15% או 80%/10%/10%. train ל-fitting, val ל-early stopping ו-hyperparameter selection, test רק בסוף (ואסור להציץ אליו תוך כדי פיתוח). בפרויקט RoadGuard השתמשת ב-scenarios synthetic לtests.",
        "אין חלוקה — הכל לאימון.",
        "רק train ו-val, אין test."
    ],
    correct=1,
    answer=(
        "**70/15/15 או 80/10/10**: תלוי בגודל הדאטה. קטן (<5K) → 80/10/10 (צריך train גדול יחסית). גדול (>50K) → 70/15/15 (test יכול להיות גדול).\n\n"
        "**הקאש של val ו-test**:\n"
        "- **val**: מוערך ב-עם כל epoch. משפיע על החלטות אימון (LR, early stopping, best.pt).\n"
        "- **test**: מוערך פעם בסוף. הוא UNBIASED estimate של ה-generalization.\n\n"
        "**Sin cardinal**: אל תעשה hyperparameter tuning על test. זה 'מלמד' את המודל הבחירות שלך את test, וה-generalization est. נהיה אופטימי מדי.\n\n"
        "**RoadGuard**: אתה מוסיף על זה 73 synthetic scenarios + 27 labeled = 100 tests ל-agent layer. זה פרקטיקה מצוינת — מכסה edge cases שדאטה אמיתי לא מכיל (photos blurred, adversarial lighting).\n\n"
        "**Beirut**: 5-fold CV כבר משלב train/val, ואת ה-test עושים על 2024 images (temporal split) שלא היו בשום fold."
    ),
    project="RoadGuard, Beirut",
    followups="מה זה temporal split? למה ב-Beirut זה עדיף על random split?"
))

BANK.append(Q(
    qid="CV-TR-009",
    chapter=CHAPTERS[2],
    title="Loss ב-YOLOv8 — שלושה חלקים",
    difficulty="מתקדם",
    prompt="YOLOv8 loss מחושב כממוצע של שלושה losses. מה הם?",
    options=[
        "rms_loss, smoothed_loss, total_loss.",
        "box_loss (CIoU, ממקד bbox), cls_loss (BCE, classification), dfl_loss (Distribution Focal Loss, localization עדין). total = box + cls + dfl עם weights default.",
        "L1, L2, L∞.",
        "רק box_loss."
    ],
    correct=1,
    answer=(
        "**box_loss (CIoU)**:\n"
        "CIoU = 1 - IoU + ρ²/c² + αv\n"
        "- ρ²/c² = distance between centers / diagonal of enclosing box\n"
        "- v = aspect ratio consistency\n"
        "יתרון על IoU: גם boxes ללא חפיפה מקבלים gradient (unlike IoU=0).\n\n"
        "**cls_loss (BCE)**: Binary Cross Entropy, one-vs-all לכל class.\n\n"
        "**dfl_loss (Distribution Focal Loss)**: חדשנות של YOLOv8. במקום לחזות ערך אחד של coordinate (cx), חוזה התפלגות על 16 bins. הAP נהיה מדויק יותר (אפשר עכשיו לייצר coords עם 0.1 pixel precision).\n\n"
        "**Default weights** ב-Ultralytics:\n"
        "- box: 7.5\n"
        "- cls: 0.5\n"
        "- dfl: 1.5\n"
        "מכפילים לפני total.\n\n"
        "**למה?** box גבוה — localization קריטי. cls נמוך — רוב datasets קלים classifier-wise."
    ),
    gotchas="YOLOv8n (nano) שומר את אותם weights — לא מאוזן לפי מודל.",
    followups="מה זה Varifocal Loss? למה YOLO8 לא עבר עליו?"
))

BANK.append(Q(
    qid="CV-TR-010",
    chapter=CHAPTERS[2],
    title="TTA — Test Time Augmentation",
    difficulty="בינוני",
    prompt="מה זה TTA ומתי כדאי להשתמש?",
    options=[
        "שכבה במודל.",
        "בזמן inference, מריצים את המודל גם על augmented versions של הקלט (flipped, multi-scale) ומאחדים predictions (לרוב averaging). משפר accuracy ב-0.5-1.5 mAP במחיר פי 2-5 בinference time.",
        "שדרוג של training.",
        "אלגוריתם NMS חדש."
    ],
    correct=1,
    answer=(
        "**המנגנון ב-Ultralytics**: `model.predict(img, augment=True)`.\n"
        "בפנים: מריץ 3 versions — original, flipped horizontal, multi-scale (imgsz*0.83 ו-imgsz*1.00).\n"
        "NMS מסנן את החיבור.\n\n"
        "**מתי TTA כדאי**:\n"
        "- Competition/benchmark (כל 0.1 mAP סופר)\n"
        "- Offline batch inference (לא קריטי ל-latency)\n"
        "- הערכה סופית של מודל\n\n"
        "**מתי לא**:\n"
        "- Real-time (פי 2-5 בזמן = לא pass)\n"
        "- Production (RoadGuard, Turkey Business, Real_Time_CV — כל אחד צריך inference מהיר)\n\n"
        "**RoadGuard**: אפשר TTA ב-admin validation stage, לא ב-citizen inference.\n"
        "**Beirut**: יכולת אפשרית — כל inference כבר offline batch. אפשר TTA לקבלת top-K דיוק גבוה.\n\n"
        "**הפירוש הראוי**: TTA הוא ensemble קטן — גם הוא עם הsame trade-off של ensemble הקלאסי."
    ),
    project="Beirut (יכול להועיל)",
    followups="מה זה Ensemble ב-detection? איך תממש ensemble של 3 YOLOs?"
))


# ==========================================================================
# Chapter 4: Real-time Inference & Optimization (10 questions)
# ==========================================================================

BANK.append(Q(
    qid="CV-RT-001",
    chapter=CHAPTERS[3],
    title="ONNX — למה, מה ואיך",
    difficulty="בינוני",
    prompt="בפרויקט RoadGuard אתה עושה export של YOLOv8.pt ל-ONNX כדי להריץ ב-browser. מה ONNX באמת?",
    options=[
        "פורמט תמונה.",
        "ONNX (Open Neural Network Exchange) הוא פורמט מאוחד לגרף חישוב של רשת — מייצג operators וטנסורים באופן שלא תלוי framework. PyTorch, TensorFlow, sklearn מייצאים אליו; ONNX Runtime (או backends אחרים — TensorRT, OpenVINO, CoreML) מריצים.",
        "שכבה במודל.",
        "סוג של quantization."
    ],
    correct=1,
    answer=(
        "**הרעיון**: הפרדה בין 'מי אימן' ל-'מי מריץ'. אתה יכול לאמן ב-PyTorch, להריץ ב-TensorFlow, ב-browser (onnxruntime-web), ב-iPhone (CoreML), ב-NVIDIA Jetson (TensorRT). הכל דרך .onnx אחד.\n\n"
        "**Export מ-Ultralytics**:\n"
        "```python\n"
        "from ultralytics import YOLO\n"
        "model = YOLO('yolov8n.pt')\n"
        "model.export(format='onnx', opset=17, dynamic=True, simplify=True)\n"
        "```\n\n"
        "- **opset=17**: גרסת operators (שכבות) הנתמכת. גבוה יותר = פונקציות חדשות, אבל צריך runtime מתאים.\n"
        "- **dynamic=True**: batch ו-imgsz יכולים להשתנות בזמן inference (שימושי ב-browser שלא יודע מראש את גודל frame).\n"
        "- **simplify=True**: מריץ onnx-simplifier שמבטל operations מיותרים (const folding).\n\n"
        "**RoadGuard** exports l-onnxruntime-web (JavaScript) שרץ בדפדפן של האזרח. הקובץ yolov8n.onnx הוא ~12MB.\n"
        "**Real_Time_CV** exports ל-OpenVINO (לא ישירות ONNX) — OpenVINO משתמש ב-ONNX כ-intermediate, מקמפל ל-IR format optimized ל-Intel CPU."
    ),
    project="RoadGuard, Real_Time_CV",
    gotchas="ONNX runtime-web תומך רק בחלק מ-operators. אם YOLO עם custom layer (פחות נפוץ), export נכשל.",
    followups="מה זה ONNX opset? איך תדע איזה opset לבחור?"
))

BANK.append(Q(
    qid="CV-RT-002",
    chapter=CHAPTERS[3],
    title="OpenVINO — למה CPU כזה מהיר?",
    difficulty="מתקדם",
    prompt="בפרויקט Real_Time_CV הריצת YOLO26-X על CPU בלבד עם OpenVINO. איך זה רץ real-time?",
    options=[
        "CPU חדש מאוד.",
        "OpenVINO מבצע (1) graph-level fusion (conv+BN+ReLU → one op), (2) INT8 quantization calibrated על דאטה ייצוגי, (3) שימוש ב-AVX-512 ו-VNNI (vector neural network instructions) של Intel. התוצאה: speedup של x5-x10 מול PyTorch CPU.",
        "רק INT8 quantization.",
        "זה לא רץ real-time באמת."
    ],
    correct=1,
    answer=(
        "**OpenVINO Toolkit (Intel)**: compiler ו-runtime ל-Intel hardware (CPU, iGPU, NPU).\n\n"
        "**השלבים**:\n"
        "1. **ONNX → OpenVINO IR** (Intermediate Representation): .xml + .bin\n"
        "2. **Graph optimizations**: fusion של Conv+BN+Activation, decomposition של complex ops\n"
        "3. **Quantization (אופציונלית)**: INT8 במקום FP32 — 4x פחות memory bandwidth, x2-3 במהירות\n"
        "4. **Runtime execution**: משתמש ב-oneDNN (Intel MKL) עם AVX-512/VNNI\n\n"
        "**VNNI (Vector Neural Network Instructions)**: הוראות CPU של Intel שמבצעות INT8 dot product ב-hardware accelerated. פי 4 מהיר מ-fp32.\n\n"
        "**Real_Time_CV**: YOLO26-X ~70M params, ב-PyTorch CPU זה ~5 FPS. ב-OpenVINO INT8 זה ~15-20 FPS על Intel Core i5 דור 11+. זה מגוון 10 layers של analysis שיכולות לרוץ בתורות.\n\n"
        "**הערה**: OpenVINO פחות טוב ב-AMD או ב-ARM. שם TensorRT (NVIDIA) או CoreML (Apple) מובילים."
    ),
    project="Real_Time_CV",
    gotchas="INT8 calibration דורש 100-500 תמונות representative. בלי calibration נכון — accuracy drop של 1-5 mAP.",
    followups="מה זה QAT (Quantization-Aware Training)? איך הוא עדיף על post-training?"
))

BANK.append(Q(
    qid="CV-RT-003",
    chapter=CHAPTERS[3],
    title="FP32 vs FP16 vs INT8",
    difficulty="בינוני",
    prompt="מה ההבדל בפרקטיקה בין FP32, FP16 ו-INT8 inference?",
    options=[
        "רק בזיכרון.",
        "FP32: 4 bytes/weight, accuracy מלאה, לאט. FP16: 2 bytes, ~2x מהיר ב-GPU עם Tensor Cores, drop קטן ב-accuracy (<0.5 mAP). INT8: 1 byte, 4x מהיר, דרוש calibration, drop של 0.5-2 mAP.",
        "FP16 תמיד יותר מדויק.",
        "INT8 לא עובד על YOLO."
    ],
    correct=1,
    answer=(
        "**FP32** (Float32): הסטנדרט של אימון. 4 bytes, range רחב, accuracy גבוהה.\n"
        "**FP16** (Half): 2 bytes, range מצומצם (-65504 עד 65504), tensor cores של NVIDIA מריצים אותו פי 2-3 מהר. accuracy drop בדרך כלל זניח (0-0.3 mAP).\n"
        "**BF16** (BFloat16): 2 bytes אבל עם range של FP32 (exponent זהה, mantissa מצומצם). עדיף על FP16 ל-training. NVIDIA A100+ תומך.\n"
        "**INT8**: 1 byte, range 0-255 (unsigned) או -128 עד 127 (signed). דורש calibration (חישוב scale/zero-point לכל layer). drop של 0.5-2 mAP לרוב.\n\n"
        "**הסתברויות באמת**:\n"
        "- **GPU (NVIDIA)**: FP16 default ל-inference. INT8 עם TensorRT.\n"
        "- **CPU (Intel)**: FP16 לא זריז (AVX FP16 רק בדורות החדשים). INT8 עם VNNI הוא המנצח.\n"
        "- **Mobile/Browser**: INT8 הכרחי (memory bandwidth מוגבל).\n\n"
        "**RoadGuard**: YOLOv8n.onnx ב-FP32 הוא ~12MB, ב-INT8 ~3MB — חשוב כי מוריד ב-3G."
    ),
    project="RoadGuard, Real_Time_CV",
    gotchas="INT8 calibration על דאטה שאינה ייצוגית = accuracy drop קשה. calibrate על validation set."
))

BANK.append(Q(
    qid="CV-RT-004",
    chapter=CHAPTERS[3],
    title="Batch size בinference",
    difficulty="בינוני",
    prompt="איך batch size משפיע על latency ו-throughput ב-inference?",
    options=[
        "Batch תמיד מעלה throughput.",
        "Throughput (FPS) עולה עם batch בגלל GPU utilization. Latency לתמונה ספציפית עולה כי מחכה לכולן. trade-off: online (Turkey Business, per-second decisions) → batch=1; offline (Beirut, 43K images) → batch=32-128.",
        "Batch תמיד מוריד latency.",
        "Batch לא משפיע."
    ],
    correct=1,
    answer=(
        "**Throughput (FPS)** = images/second processed.\n"
        "**Latency** = time for a single image to be processed.\n\n"
        "**Batch 1**: latency=50ms, throughput=20 FPS.\n"
        "**Batch 32**: latency=300ms (כל התמונה בbatch מחכה), throughput=100+ FPS (יעיל יותר GPU).\n\n"
        "**הבחירה**:\n"
        "- **Real-time streaming** (Turkey Business, Real_Time_CV): batch=1 חיוני. כל frame של live stream צריך להיעבד מיד.\n"
        "- **Batch processing** (Beirut 43K images, retro-analysis): batch=32-64 ממקסם GPU utilization — חוסך שעות.\n"
        "- **Interactive** (RoadGuard user submission): batch=1 או 4. המשתמש מחכה — <500ms.\n\n"
        "**Trick**: dynamic batching בserver. הfastapi של RoadGuard יכול לאסוף 4 requests ב-100ms ולהריץ כ-batch. עלייה לאיזון throughput מול latency המתקבל.\n\n"
        "**GPU memory**: batch גדול יותר = יותר VRAM. RTX 3060 (12GB) יכול YOLO8s imgsz=640 ב-batch~64."
    ),
    project="Turkey Business, Beirut, RoadGuard",
    followups="מה זה dynamic axes ב-ONNX? למה זה חשוב ל-batch inference?"
))

BANK.append(Q(
    qid="CV-RT-005",
    chapter=CHAPTERS[3],
    title="TensorRT — למה מהיר מ-PyTorch?",
    difficulty="מתקדם",
    prompt="בלא פרויקט מסוים — אילו features של TensorRT עושים אותו פי 5-10 מהיר מ-PyTorch על אותו GPU?",
    options=[
        "נשלט ע\"י CUDA.",
        "(1) Kernel fusion (conv+bn+relu → one CUDA kernel), (2) precision mixing (FP16 ב-conv, FP32 ב-softmax), (3) memory layout optimization (NHWC ב-Tensor Cores), (4) plug-ins ל-layers נפוצים (NMS plugin).",
        "TensorRT לא יותר מהיר.",
        "רק דחיסה של המודל."
    ],
    correct=1,
    answer=(
        "**TensorRT הוא compiler specific ל-NVIDIA GPUs**. הוא עושה:\n\n"
        "1. **Kernel fusion**: Conv+BN+ReLU הם 3 operations ב-PyTorch. TensorRT ממזג לkernel CUDA אחד — חוסך 2 memory reads/writes.\n"
        "2. **Layer tactics**: לכל layer, TensorRT מאגד את 30+ CUDA implementations שונות וסורק את הטוב לגודל/precision. לא 'generic'.\n"
        "3. **Memory reuse**: מקצה memory pool אחד שנופח ומשתחרר בין layers — חוסך allocations.\n"
        "4. **INT8 calibration engine** מובנה.\n"
        "5. **Sparsity (Ampere+)**: אם 50% מה-weights אפסים (structured sparsity), מריץ פי 2 מהר.\n\n"
        "**תוצאה מעשית**: YOLOv8n ב-PyTorch GPU 3060 = 10ms. ב-TensorRT FP16 = 2-3ms. INT8 = 1-1.5ms.\n\n"
        "**Trade-offs**:\n"
        "- **Build time**: engine build יכול לקחת 5-30 דקות (מחפש tactics)\n"
        "- **Hardware specific**: engine חייב להיבנות על GPU היעד (או בdevice compatible)\n"
        "- **Deployment**: engine=binary blob, לא cross-platform\n\n"
        "**הערה**: אם היית בונה עוד פרויקט על NVIDIA Jetson, TensorRT היה ברור."
    ),
    gotchas="Engine הוא GPU-specific. לא לשים engine של RTX 3090 ב-edge RTX A100 — צריך rebuild.",
    followups="מה זה הvנושא polygraphy? איך דיבגת accuracy drop של TensorRT?"
))

BANK.append(Q(
    qid="CV-RT-006",
    chapter=CHAPTERS[3],
    title="Streamlit + YOLOv8 — איך זה רץ?",
    difficulty="בינוני",
    prompt="Streamlit הוא framework ל-UI של Python. איך אתה מריץ YOLOv8 real-time ב-Streamlit כמו בפרויקט Turkey Business?",
    options=[
        "Streamlit לא תומך ב-video.",
        "המודל נטען פעם אחת ב-@st.cache_resource. frames נקלטים מ-HLS stream עם OpenCV (VideoCapture), עוברים inference, ומוחזרים עם st.image או WebRTC stream. באמת Turkey Business עבר ל-VM נפרד לקולט ו-Firebase ל-pub/sub כי Streamlit לא scale well למשתמש רב.",
        "רק sync code עובד ב-Streamlit.",
        "Streamlit לא מדלת YOLO."
    ],
    correct=1,
    answer=(
        "**הרעיון הבסיסי**:\n"
        "```python\n"
        "@st.cache_resource\n"
        "def load_model():\n"
        "    return YOLO('yolov8s.pt')\n"
        "\n"
        "model = load_model()\n"
        "cap = cv2.VideoCapture('https://stream.m3u8')\n"
        "placeholder = st.empty()\n"
        "\n"
        "while True:\n"
        "    ret, frame = cap.read()\n"
        "    results = model(frame, conf=0.3, imgsz=640)\n"
        "    annotated = results[0].plot()\n"
        "    placeholder.image(annotated, channels='BGR')\n"
        "```\n\n"
        "**הבעיות ב-production (Turkey Business)**:\n"
        "1. **single-session**: Streamlit מריץ code מחדש בכל user. 100 users = 100 YOLO instances = GPU/CPU רסיסה.\n"
        "2. **HLS latency**: stream לא מתעדכן ב-real-time — חזיתי frames הם 3-10s ישנים.\n"
        "3. **Memory leak**: VideoCapture objects לא משוחררים בין sessions.\n\n"
        "**הפתרון ב-Turkey Business** (שאתה עברת אליו):\n"
        "- **Collector**: VM GCP עם YOLO אחד שרץ 24/7, מזין Firestore.\n"
        "- **Dashboard**: plain HTML/JS + Firestore onSnapshot. אין inference מבוזר.\n"
        "- **Live streams**: iframes ישירות ל-YouTube, מראים frames אמיתיים\n"
        "התוצאה: נסבל גם 100 users, 1 collector.\n\n"
        "**רע של Streamlit**: prototype מהיר, לא production."
    ),
    project="Turkey Business",
    followups="למה WebRTC עדיף על HLS ל-real-time?"
))

BANK.append(Q(
    qid="CV-RT-007",
    chapter=CHAPTERS[3],
    title="Profiling — איך מגלים bottleneck",
    difficulty="מתקדם",
    prompt="Real_Time_CV רץ ב-15 FPS במקום 30 FPS המצופים. איך תזהה איפה ה-bottleneck?",
    options=[
        "טיימר על כל קוד.",
        "כלי ייעודי. torch.profiler (או PyTorch Profiler) לניתוח inference. הEn gave nvtx ל-CUDA. cProfile ל-Python־level. בכל מקרה: מדידה time per stage: video read, preprocess, inference, NMS, postprocess.",
        "נחש.",
        "להריץ על GPU חזק יותר."
    ],
    correct=1,
    answer=(
        "**Stages לנתח** (per frame):\n"
        "1. **Video read**: cv2.VideoCapture.read() — לפעמים bottleneck אם stream איטי.\n"
        "2. **Preprocess**: resize, BGR→RGB, /255, ToTensor. יכול להיות 10-30% מהזמן.\n"
        "3. **Inference**: המודל עצמו.\n"
        "4. **NMS**: יכול להיות איטי אם יש אלפי predictions (לפעמים 20-30% מהזמן!).\n"
        "5. **Postprocess**: resize boxes ל-original resolution, draw על frame.\n\n"
        "**ב-PyTorch**:\n"
        "```python\n"
        "from torch.profiler import profile, ProfilerActivity\n"
        "with profile(activities=[ProfilerActivity.CPU, ProfilerActivity.CUDA]) as prof:\n"
        "    results = model(frame)\n"
        "print(prof.key_averages().table(sort_by='cpu_time_total'))\n"
        "```\n\n"
        "**ב-Python**:\n"
        "```python\n"
        "import cProfile\n"
        "cProfile.run('main()', 'output.prof')\n"
        "# Then: python -m snakeviz output.prof\n"
        "```\n\n"
        "**Real_Time_CV specific**: 10 layers tree. לפעמים layer מסוים (pose estimation) איטי משמעותית — חשוב לאמוד לכל layer. אולי layer נוטה לשילב בCPU-bound postprocess (Mediapipe hand landmarks)."
    ),
    project="Real_Time_CV",
    gotchas="Profiler עצמו מוסיף overhead — אל תפרופיל בinner loop של production."
))

BANK.append(Q(
    qid="CV-RT-008",
    chapter=CHAPTERS[3],
    title="Streamlit vs FastAPI vs Gradio",
    difficulty="בסיסי",
    prompt="מתי לבחור כל אחד מה-frameworks האלה לפריסת מודל CV?",
    options=[
        "שווים.",
        "Streamlit: prototype מהיר, UI reactive (data scientists). Gradio: demo ל-HuggingFace, shareable links. FastAPI: production API (React frontend, mobile). בפרויקטים שלך: Turkey Business ל-Streamlit (prototype), RoadGuard ל-FastAPI (production with auth).",
        "רק FastAPI.",
        "אין הבדל."
    ],
    correct=1,
    answer=(
        "**Streamlit**:\n"
        "- **Good for**: data explorations, internal dashboards, demo ל-stakeholders\n"
        "- **Pros**: 100 lines Python = dashboard, reactive updates, widgets\n"
        "- **Cons**: single-session state, re-runs full script on interaction, לא API יצרן\n\n"
        "**Gradio**:\n"
        "- **Good for**: ML model demos, HuggingFace Spaces integration\n"
        "- **Pros**: Queue management, shareable URL via gradio.live, examples built-in\n"
        "- **Cons**: פחות מותאם אישית מ-Streamlit\n\n"
        "**FastAPI**:\n"
        "- **Good for**: production APIs, microservices, frontend decoupled\n"
        "- **Pros**: async support, auto OpenAPI docs, performance (Starlette/Uvicorn)\n"
        "- **Cons**: אין UI מובנה, צריך להצמיד React/Vue\n\n"
        "**הפרויקטים שלך**:\n"
        "- **Turkey Business**: התחלת ב-Streamlit (prototype) ואז עברת ל-pure HTML+Firestore. נכון!\n"
        "- **RoadGuard**: FastAPI לAPI + webapp פרידה. production-ready.\n"
        "- **Real_Time_CV**: Jupyter notebook עם live cells — לא framework אלא pattern של interactive demo.\n"
        "- **Beirut**: Jupyter + Plotly להצגה inter-sequentia. דומה ל-Real_Time_CV."
    ),
    project="All",
    followups="איך תממש queue של requests ב-FastAPI עם GPU inference?"
))

BANK.append(Q(
    qid="CV-RT-009",
    chapter=CHAPTERS[3],
    title="Model serving — BentoML, Triton, TorchServe",
    difficulty="מתקדם",
    prompt="מעבר ל-FastAPI, אילו frameworks ייעודיים קיימים לserving של מודלים ML?",
    options=[
        "אין.",
        "BentoML: python-friendly, packaging+deploy. Triton (NVIDIA): multi-model serving, dynamic batching, GPU scheduling. TorchServe (Meta): מותאם PyTorch. כולם רצים כservers, לא frameworks של UI.",
        "רק TensorFlow Serving.",
        "רק Docker."
    ],
    correct=1,
    answer=(
        "**BentoML**:\n"
        "- Python-first. מגדירים service בpython עם decorators.\n"
        "- אריזה כ-'Bento' (שם של עצם הפריסה) שאפשר להריץ ב-Docker, k8s, Sagemaker.\n"
        "- Good for: אם הצוות Python-focused ורוצים עלייה מהירה.\n\n"
        "**Triton Inference Server (NVIDIA)**:\n"
        "- **The Big Boy**: תומך ב-PyTorch, TensorFlow, ONNX, TensorRT, OpenVINO.\n"
        "- **Dynamic batching**: אוסף requests לbatches אופטימליים.\n"
        "- **Concurrent model execution**: כמה מודלים באותו GPU בבת אחת.\n"
        "- **Ensemble**: chains של מודלים (YOLO → tracker → classifier).\n"
        "- **gRPC ו-HTTP**: גרפיך ו-protobuf.\n\n"
        "**TorchServe**:\n"
        "- Meta. טוב ל-PyTorch ישיר.\n"
        "- Handler system: קל להוסיף custom preprocessing.\n"
        "- Less feature-rich מ-Triton.\n\n"
        "**הפרויקטים שלך**: עדיין לא הגעת לscale שdeserves Triton, אבל RoadGuard בproduction עם 10+ citizens ליום — FastAPI מספיק. ב-100+ בדקה: Triton היה הבחירה.\n\n"
        "**הפרקטיקה**: לא ROI לעשות Triton לפרויקט פרונטי-פרוייקט. אלא כשrepresentative אחד ממש ללוקוש scale."
    ),
    followups="איך Triton עושה dynamic batching? מה preferred_batch_size vs max_batch_size?"
))

BANK.append(Q(
    qid="CV-RT-010",
    chapter=CHAPTERS[3],
    title="Docker ל-CV — שיקולים",
    difficulty="מתקדם",
    prompt="איך לבנות Docker image ל-YOLOv8 inference (כמו RoadGuard)? מה הpitfalls?",
    options=[
        "FROM python.",
        "FROM nvidia/cuda:12.x-base (אם GPU) או python:3.11-slim (אם CPU). התקנת pytorch, ultralytics. COPY של משקלי המודל (לא mount בinstruction, אלא build-time). multi-stage build להקטנת image (FROM ... AS builder, FROM slim ...).",
        "רק Python slim.",
        "Windows base."
    ],
    correct=1,
    answer=(
        "**Best practice Dockerfile**:\n"
        "```dockerfile\n"
        "# Multi-stage: builder + runtime\n"
        "FROM python:3.11-slim AS builder\n"
        "RUN pip install --no-cache-dir torch==2.1 ultralytics==8.0 --index-url https://download.pytorch.org/whl/cpu\n"
        "\n"
        "FROM python:3.11-slim AS runtime\n"
        "COPY --from=builder /usr/local/lib/python3.11/site-packages /usr/local/lib/python3.11/site-packages\n"
        "COPY weights/yolov8n.pt /app/weights/\n"
        "COPY src/ /app/src/\n"
        "WORKDIR /app\n"
        "CMD [\"uvicorn\", \"src.main:app\", \"--host\", \"0.0.0.0\", \"--port\", \"8000\"]\n"
        "```\n\n"
        "**Pitfalls**:\n"
        "1. **GPU image גדול**: nvidia/cuda:12-base = 500MB. runtime tag קטן יותר.\n"
        "2. **Ultralytics downloads on first run** — pre-download משקלים בbuild stage למנוע latency.\n"
        "3. **CUDA version mismatch**: host CUDA 11.x עם image CUDA 12.x = crash.\n"
        "4. **Pillow ו-libGL**: OpenCV דורש libgl1-mesa-glx ב-slim base → apt-get install.\n"
        "5. **Cache pip**: --no-cache-dir באמת חוסך 200MB.\n\n"
        "**RoadGuard**: deploy על Oracle A1.Flex (Ampere ARM CPU). Docker ARM build — צריך `--platform=linux/arm64` ו-torch wheels compatible.\n\n"
        "**Turkey Business collector**: GCP e2-micro (x86_64 vanilla). image ~1GB עם CUDA skipped (pytorch CPU בלבד, ~200MB)."
    ),
    project="RoadGuard, Turkey Business",
    gotchas="מודל הוא layer של Docker - rebuild בכל שינוי משקלים. שקול download בstart-up במקום build.",
    followups="מה זה BuildKit? איך הוא מאיץ multi-stage builds?"
))


# ==========================================================================
# Chapter 5: Tracking & Re-ID (10 questions)
# ==========================================================================

BANK.append(Q(
    qid="CV-TK-001",
    chapter=CHAPTERS[4],
    title="SORT — Simple Online and Realtime Tracking",
    difficulty="בינוני",
    prompt="מה הם 2 הרכיבים של SORT ואיך הם עובדים יחד?",
    options=[
        "Detector ו-classifier.",
        "(1) Kalman filter — חוזה את המיקום הבא של כל track לפי מודל מהירות קבועה. (2) Hungarian algorithm — מבצע matching אופטימלי בין predictions ל-detections חדשות לפי IoU. הsorking של משחק היא לסיים להיתחבר כשtrack חסר detection ב-N frames רצופים.",
        "רק Kalman filter.",
        "רק Hungarian."
    ],
    correct=1,
    answer=(
        "**SORT** (Simple Online Realtime Tracker, Bewley et al. 2016):\n\n"
        "**Step 1 — Kalman predict**: לכל track קיים, חוזה את bbox של ה-frame הבא. המודל מניח constant velocity ב-x ו-y.\n"
        "**Step 2 — Detect**: המודל (YOLO למשל) נותן detections חדשות.\n"
        "**Step 3 — Hungarian matching**: פותר assignment optimization: איזה detection משייך לאיזה track. עלות = 1 - IoU.\n"
        "**Step 4 — Update**: matched → Kalman update עם detection חדש (corrects velocity estimate). unmatched detections → new tracks. unmatched tracks → aging (N frames בלי match → delete).\n\n"
        "**יתרונות**: מהיר (פשוט), real-time, לא דורש network נוסף.\n"
        "**חסרונות**:\n"
        "- **ID Switch** בחסימות ארוכות — אם אדם נעלם 2 seconds (מעבר מאחורי רכב), ה-track נמחק, הוא מקבל ID חדש. בפרויקט Turkey Business זה בעיה גדולה עם צמיקה של crowds.\n"
        "- **אין appearance** — רק גיאומטריה. שני אנשים חוצים זה את זה — יכולים להחליף IDs.\n\n"
        "**הפתרון לשני החסרונות**: DeepSORT (מוסיף CNN embedding) ו-ByteTrack (שומר low-conf detections)."
    ),
    project="Turkey Business",
    followups="מה זה Mahalanobis distance ב-Kalman filter? למה זה עדיף על Euclidean?"
))

BANK.append(Q(
    qid="CV-TK-002",
    chapter=CHAPTERS[4],
    title="DeepSORT — מה מוסיף על SORT?",
    difficulty="מתקדם",
    prompt="DeepSORT (2017) הוסיף רכיב על SORT. מהו והאיך עוזר?",
    options=[
        "שכבה classification.",
        "CNN embedding network (appearance features) לכל detection. ה-matching עכשיו משלב IoU + cosine similarity בין embeddings. שומר גם 'gallery' של embeddings האחרונים לכל track לשיוך מחדש אחרי חסימה ארוכה.",
        "רק Kalman גדול יותר.",
        "שינוי loss."
    ],
    correct=1,
    answer=(
        "**DeepSORT** (Wojke et al. 2017):\n\n"
        "**הרכיב החדש**: Re-ID network — CNN קטן (או OSNet, MobileNet) שלוקח crop של כל detection ומחזיר embedding (vector 128-512 dim).\n\n"
        "**המשחק**:\n"
        "1. Kalman predict (כמו SORT)\n"
        "2. Detect + extract appearance embedding לכל detection\n"
        "3. **Matching cascade**: מתאים first לפי age (tracks צעירים first). לכל age:\n"
        "   - Cost = λ * cos_dist(embed_track, embed_det) + (1-λ) * Mahalanobis_dist(Kalman_pred, det)\n"
        "4. לאחר cascade, IoU matching ל-unmatched tracks (fallback).\n\n"
        "**Gallery**: לכל track, שמור את 100 ה-embeddings האחרונים. בmatch, השווה mean/min cos_dist מול הgallery.\n\n"
        "**הvaluable**: אחרי חסימה של 5 שניות, אם אדם חוזר — ה-embedding דומה לאחד ב-gallery → אותו track.\n\n"
        "**Turkey Business**: השתמשת ב-OSNet x0.25 (קטן, CPU-friendly) ל-re-ID. זה אותו רעיון של DeepSORT אבל embedding חזק יותר (OSNet מאומן על person re-ID datasets).\n\n"
        "**חסרון של DeepSORT**: איטי (כל detection = 1 CNN inference). לכן ByteTrack לפעמים עדיף."
    ),
    project="Turkey Business, Real_Time_CV",
    gotchas="Cosine similarity רגיש ל-normalization. תמיד L2-normalize embeddings לפני השוואה.",
    followups="למה OSNet x0.25 ולא OSNet full? כמה accuracy drop?"
))

BANK.append(Q(
    qid="CV-TK-003",
    chapter=CHAPTERS[4],
    title="ByteTrack — מה החידוש",
    difficulty="מתקדם",
    prompt="ByteTrack (2022) הוא SOTA בלי CNN embedding. איך הוא עולה על DeepSORT?",
    options=[
        "רק גודל מודל.",
        "שומר גם high-conf וגם low-conf detections. שני שלבי matching: (1) high-conf detections מתאימים לtracks קיימים (IoU). (2) low-conf detections מתאימים ל-tracks שנשארו unmatched. כך אנשים שזוהו קלוש (חצי מוסתרים) לא אובדים כ-track.",
        "יותר layers.",
        "רק Kalman גדול יותר."
    ],
    correct=1,
    answer=(
        "**ByteTrack** (Zhang et al. 2022):\n\n"
        "**הinsight**: ב-tracking, detections במהלך חסימה יורדים ב-confidence. SORT/DeepSORT דוחה אותם (conf < 0.3), מאבד את ה-track, יוצר ID switch.\n\n"
        "**הרעיון**: לשמור גם low-conf detections (0.1-0.3) ולשלב אותם בmatching cascade.\n\n"
        "**המשחק**:\n"
        "1. Detect — מקבל High (>0.5) + Low (0.1-0.5) detections.\n"
        "2. **Stage 1**: Kalman predict → Hungarian matching בין tracks + High detections.\n"
        "3. **Stage 2**: Hungarian matching בין unmatched tracks + Low detections (כדי לשמור את ה-track 'חי' גם על detection חלשה).\n"
        "4. Unmatched High detections → new tracks. Unmatched Low → discarded.\n\n"
        "**Metrics** (MOT17, MOT20): ByteTrack עלה על DeepSORT ב-5-10 MOTA, ב-10-15 IDF1.\n\n"
        "**יתרון מעשי**: אין צורך ב-Re-ID network — מהיר יותר, פשוט יותר.\n\n"
        "**Real_Time_CV**: ByteTrack הוא ברירת המחדל של layer 'Paths'. איזה trade-off כדאי?\n"
        "- **BusinessTrack**: אנשים שחומקים חצי שנייה ואז נעלמים — ByteTrack לא ייצא ID חדש.\n"
        "- **Turkey Business crowd counting**: OSNet embedding חשוב לספירה ייחודית — אנשים דומים שרק זה עתה עברו. שם DeepSORT עדיף."
    ),
    project="Real_Time_CV, Turkey Business",
    gotchas="Low-conf threshold חשוב - 0.1 = הרבה רעש, 0.3 = מפספס tracking.",
    followups="מתי ByteTrack לא מספיק ואיך תשלב אותו עם Re-ID?"
))

BANK.append(Q(
    qid="CV-TK-004",
    chapter=CHAPTERS[4],
    title="Hungarian algorithm — הבסיס של matching",
    difficulty="מתקדם",
    prompt="Hungarian algorithm פותר bipartite assignment. איך הוא עובד עקרונית?",
    options=[
        "נחש random.",
        "מוצא assignment אופטימלי ב-O(n³). input: matrix של costs (כל track מול כל detection). output: permutation שממזערת סכום cost. השלבים: (1) הפחת min של כל שורה. (2) הפחת min של כל עמודה. (3) כיסוי אפסים במינימום קווים. (4) התאמה — אם n → success, אחרת התאם ועבור לשלב 3.",
        "סכום של כל הcosts.",
        "רק greedy."
    ],
    correct=1,
    answer=(
        "**הבעיה**: יש n tracks ו-m detections. cost[i][j] = cost של assigning track i לdetection j. מצא assignment שמקמים את כל ה-tracks (או את כל ה-detections, depending), עם סכום cost מינימלי.\n\n"
        "**Hungarian (Kuhn 1955, משופר ע\"י Munkres)**: O(n³).\n\n"
        "**Intuition**:\n"
        "1. הפחת minimum של כל שורה (כל track חייב שיוך לפחות רע). עכשיו לכל שורה יש אפס אחד לפחות.\n"
        "2. הפחת minimum של כל עמודה. הקונסטנטה מציגה שהcost שמור.\n"
        "3. כסה את כל האפסים במינימום קווים. אם מספר הקווים = n, סיימת — יש assignment אופטימלי.\n"
        "4. אחרת, התאם את ה-matrix (הפחת min שלא מכוסה מכולם, הוסף למי שפעמיים מכוסה).\n\n"
        "**בפועל**:\n"
        "```python\n"
        "from scipy.optimize import linear_sum_assignment\n"
        "cost_matrix = compute_iou_matrix(tracks, detections)  # shape [n,m]\n"
        "row_idx, col_idx = linear_sum_assignment(cost_matrix)  # returns optimal assignment\n"
        "```\n\n"
        "**SORT/DeepSORT/ByteTrack** - כולם משתמשים בזה. scipy.linear_sum_assignment הוא ה-go-to implementation.\n\n"
        "**הערת מורכבות**: O(n³) נורא עם 1000 tracks. אבל יופי של real-time tracking: לרוב n=10-50 (אנשים בframe), m=10-50 (detections), ה-cube מוזל."
    ),
    followups="איך לעשות matching כשיש costs אינסופיים (gating)?"
))

BANK.append(Q(
    qid="CV-TK-005",
    chapter=CHAPTERS[4],
    title="Re-ID — מה ההבדל בין embedding space ל-classifier",
    difficulty="מתקדם",
    prompt="איזה loss מאמן Re-ID network? למה לא cross-entropy רגיל?",
    options=[
        "BCE.",
        "Triplet loss או ArcFace/Contrastive — הרעיון: אותו person → embeddings קרובים, persons שונים → embeddings רחוקים. Cross-entropy מאמן לקלאסיפיקציה על set סגור, לא general ל-identities לא-נראות.",
        "MSE.",
        "Cross-entropy מספיק."
    ],
    correct=1,
    answer=(
        "**הבעיה הייחודית של Re-ID**: בtime של inference, רואים person חדש שלא היה ב-training (open-set). classifier רגיל (cross-entropy על N known identities) לא יכול להתמודד.\n\n"
        "**Triplet Loss** (Schroff et al. 2015):\n"
        "L = max(0, d(a, p) - d(a, n) + margin)\n"
        "- a = anchor (embedding)\n"
        "- p = positive (אותו person, תמונה אחרת)\n"
        "- n = negative (person אחר)\n"
        "- d = L2 או cosine distance\n"
        "הloss דורש d(a,n) > d(a,p) + margin.\n"
        "**Hard negative mining**: לקחת את ה-negative הכי קרוב (הקשה לדיסקרימינציה) בכל batch.\n\n"
        "**ArcFace** (2019): שיפור. מוסיף 'angular margin' ב-softmax classification. מייצר embedding ש-clusters לכל identity הם צרים (ב-hypersphere).\n\n"
        "**OSNet** (בפרויקט Turkey Business ו-Real_Time_CV): מאומן עם combination של cross-entropy (על training identities) + triplet. הembedding dim = 512, L2 normalized.\n\n"
        "**המסקנה**: Re-ID embedding learn similarity metric, לא prediction. גם שתי תמונות של person חדש לגמרי → cos_sim(embed1, embed2) > 0.85 אם אותו אדם."
    ),
    project="Turkey Business, Real_Time_CV",
    followups="מה זה Contrastive Loss? במה שונה מ-Triplet?"
))

BANK.append(Q(
    qid="CV-TK-006",
    chapter=CHAPTERS[4],
    title="ID Switch — מה זה ולמה קורה",
    difficulty="בינוני",
    prompt="בפרויקט Turkey Business, 'אותו אדם נספר כמה פעמים' — למה זה קורה?",
    options=[
        "YOLO לא מדויק.",
        "ID Switch בטrackerר — חסימה (אדם הולך מאחורי רכב), tracker מוחק את הtrack אחרי 30 frames בלי match. כשהאדם חוזר → new ID → נספר שוב. גם: crowd density — שני אנשים חוצים זה את זה ו-Hungarian מבצע swap.",
        "הוא לא קורה.",
        "בלחץ CPU בלבד."
    ],
    correct=1,
    answer=(
        "**הסיבות ל-ID Switch**:\n\n"
        "1. **Occlusion (חסימה)**:\n"
        "   - Track 'אובד' לאחר N frames בלי detection match.\n"
        "   - כשהאדם חוזר מאחורי אובייקט → new track created → ID חדש.\n"
        "   - **פתרון**: patience ארוך יותר (אבל שומר tracks 'רפאים'). Re-ID gallery — אם embedding דומה לtrack שנמחק בmin זמן, reassign.\n\n"
        "2. **Crossing paths**:\n"
        "   - 2 אנשים מצטלבים, ב-frame אחד Hungarian מתאים Track1→Det2 ו-Track2→Det1.\n"
        "   - **פתרון**: Re-ID embedding — הappearance של כל track שונה.\n\n"
        "3. **Detection noise**:\n"
        "   - conf נמוך באזור — YOLO מחמיץ person פעם אחת → patience נמוך → Track יאבד.\n"
        "   - **פתרון**: ByteTrack (שומר low-conf detections).\n\n"
        "**Turkey Business specific**:\n"
        "- Sample-based (every 40s) — 'tracking' הוא בעצם spot counting, לא ongoing track.\n"
        "- **Appearance re-ID** בין samples: אדם שנכנס בsample 1 ויוצא ב-sample 2, מזוהה כ-'returning visitor' בהtrackingbase של re-ID stats.\n"
        "- Key: sampling רחוק מלמנוע ID switches קצרים — כל sample הוא פעולה עצמאית."
    ),
    project="Turkey Business",
    followups="איך תמדוד IDSW count? מהו קצב IDSW / minute שתחשב acceptable?"
))

BANK.append(Q(
    qid="CV-TK-007",
    chapter=CHAPTERS[4],
    title="Sample-based counting vs continuous tracking",
    difficulty="מתקדם",
    prompt="בפרויקט Turkey Business בחרת sample כל 40s במקום continuous tracking. למה?",
    options=[
        "קל יותר.",
        "יתרון תפעולי: e2-micro VM לא יכולה להריץ real-time 24/7. חסרון: 'counting' מתארז כ-snapshots ולא כ-continuous flow. הרעיון חכם: re-ID מייצר פרופורציה סטטיסטית בין samples — 'כמה אנשים חדשים הופיעו בין sample לsample הבא'.",
        "רק GPU יכל.",
        "Firebase limit."
    ],
    correct=1,
    answer=(
        "**GPU costs**:\n"
        "Continuous tracking על 4 cameras = 4 streams × 30 FPS × 24h. גם YOLOv8s על CPU = ~5 FPS per stream. לא עובד real-time.\n"
        "Sample every 40s = 4 cameras × 1 inference / 40s = 0.1 FPS. קל מאוד.\n\n"
        "**Trade-offs**:\n"
        "- **Sample-based**:\n"
        "  - ✓ עלות zero (free tier e2-micro)\n"
        "  - ✓ פשוט (batch job every 40s)\n"
        "  - ✗ אינדיקציה רק על point-in-time, לא flow\n"
        "  - ✗ 'counting' הוא approximate: person שהופיע בין samples לא נספר\n\n"
        "- **Continuous**:\n"
        "  - ✓ מדויק mamdא\n"
        "  - ✓ flow data (in/out per second)\n"
        "  - ✗ GPU, יקר, מורכב\n\n"
        "**הפתרון בפרויקט**: Re-ID בין samples. כל detection ב-sample מקבל appearance signature (OSNet embedding). הSignature נשמר ב-Firestore. sample הבא: compare new signatures מול gallery. 'returning visitor' זו התאמה, 'new visitor' זה embedding חדש.\n\n"
        "**result**: counts + 'returning visitors ratio'. גם לא מדויק statistically (40s יכולים להגיד יותר מדי) — אבל מספיק לניתוח business activity."
    ),
    project="Turkey Business",
    followups="איך תבדוק אם 40s הוא ה-interval הנכון? מה ה-signal-to-noise trade-off?"
))

BANK.append(Q(
    qid="CV-TK-008",
    chapter=CHAPTERS[4],
    title="Line Crossing — counter ב-Real_Time_CV",
    difficulty="בינוני",
    prompt="הlayer 'Line' של Real_Time_CV סופר In/Out של line שהאופרטור צייר. איך מממשים?",
    options=[
        "YOLO מזהה דרך קווים.",
        "לכל track, עקוב אחר היחס של bottom-of-bbox ל-line (ax + by + c = 0). כש-sign משתנה בין 2 frames רצופים (חיובי → שלילי או הפוך), count crossing. כיוון (In/Out) נקבע ע\"י normal של הקו.",
        "סופר כל מי שחוצה bbox.",
        "רק כל X frames."
    ],
    correct=1,
    answer=(
        "**הרעיון מתמטית**:\n"
        "קו = a*x + b*y + c = 0. לכל נקודה (x0, y0):\n"
        "- f(x0,y0) > 0: צד אחד\n"
        "- f(x0,y0) < 0: הצד השני\n"
        "- f(x0,y0) = 0: on the line\n\n"
        "**המנגנון לtrack**:\n"
        "1. לכל frame, חשב f(cx, foot_y) עבור 'foot of bbox' (center x, bottom y).\n"
        "2. שמור f בframe הקודם.\n"
        "3. אם sign(f_now) != sign(f_prev): crossing!\n"
        "4. כיוון: אם f_prev > 0 ו-f_now < 0 → One side to the other. הגדרת In/Out תלויה ב-direction vector של הקו.\n\n"
        "**Code בערך**:\n"
        "```python\n"
        "line = (a, b, c)\n"
        "def signed_dist(x, y): return a*x + b*y + c\n"
        "\n"
        "for track in tracks:\n"
        "    cx, cy = track.bbox[0] + track.bbox[2]/2, track.bbox[3]\n"
        "    sign_now = signed_dist(cx, cy)\n"
        "    if track.prev_sign and sign(sign_now) != sign(track.prev_sign):\n"
        "        # Crossed! Determine direction:\n"
        "        if track.prev_sign < 0: counter_in += 1\n"
        "        else: counter_out += 1\n"
        "    track.prev_sign = sign_now\n"
        "```\n\n"
        "**Edge cases**:\n"
        "- Track חדש (prev_sign = None) → אל תספור.\n"
        "- Track מתנודד על הקו (foot_y = exactly y0) → סף של 2-3 pixel.\n"
        "- **Foot of bbox חשוב** (לא center): אנשים על כביש → הראש שלהם יכול להיות מעל הקו גם כשהרגל לא חצתה."
    ),
    project="Real_Time_CV",
    gotchas="Angled line (לא אופקית/אנכית) - השתמש בכיוון ההנורמל, לא רק דלתא y."
))

BANK.append(Q(
    qid="CV-TK-009",
    chapter=CHAPTERS[4],
    title="Track Fragmentation — Fragment rate",
    difficulty="מתקדם",
    prompt="מעבר ל-IDSW, מדד MotChallenge נוסף הוא Fragmentation (FM). מה הוא ולמה חשוב?",
    options=[
        "כמה frames.",
        "FM = מספר הפעמים שtrack הצליח-נשבר-חזר ל-same GT. שונה מ-IDSW (לשם צריך GT להתאים לtrack אחר). Track שהתהפך 5 פעמים בדרך הוא FM=5. חשוב במצלמות עם הרבה חסימות.",
        "מספר ה-frames בdataset.",
        "אחוז FP."
    ],
    correct=1,
    answer=(
        "**FM (Fragmentation)** (Li et al. 2008):\n"
        "בכל GT trajectory, סופר כמה פעמים ה-matched track 'נעלם' (hypothesis ends) ו-'חזר' (new hypothesis starts) שמתאים לאותו GT.\n\n"
        "**הדוגמה בפרויקט Turkey Business**:\n"
        "- אדם GT 1 נראה ב-frame 0-50, 80-100 (חסימה ב-51-79).\n"
        "- Tracker: track A (ID=5) ב-0-50, track B (ID=23) ב-80-100.\n"
        "- **IDSW (ID Switch)**: אפס — אף track לא 'גנב' את ה-ID של אחר.\n"
        "- **FM**: 1 — ה-GT נקטע פעם.\n\n"
        "**יחסית ל-IDSW**: FM יכול להיות גבוה גם כשIDSW אפס. הsituation:\n"
        "- IDSW חשוב ל-re-identification (צ'יוב קרה).\n"
        "- FM חשוב ל-counting accuracy (אם FM גבוה, המצב שאותו אדם נספר כמה פעמים בגלל שהtrack נשבר).\n\n"
        "**Real_Time_CV - Paths layer**:\n"
        "אם FM גבוה על tracks של אנשים — החבילות 'משתברות' ב-מסכה. חוויה לא מקצועית. הפתרון: פchi patience גבוה יותר לtracker (trade-off: FP tracks שדבוקים), וappearance-based re-identification למנוע ש-'אותו אדם' יתחיל track חדש."
    ),
    project="Turkey Business, Real_Time_CV",
    followups="יחס IDF1 ל-MOTA — למה IDF1 מענייש FM חזק יותר?"
))

BANK.append(Q(
    qid="CV-TK-010",
    chapter=CHAPTERS[4],
    title="Kalman Filter — constant velocity לא רלוונטי?",
    difficulty="מתקדם",
    prompt="SORT מניח constant velocity. באילו situations זה נכשל וכיצד להתמודד?",
    options=[
        "תמיד עובד.",
        "נכשל כשהחפץ מאיץ פתאום (אדם עוצר, רכב פונה), או תנועה לא-לינארית. פתרונות: (1) IMM (Interacting Multiple Models) — כמה Kalmanים מקבילים. (2) מודל acceleration (constant acceleration model). (3) LSTM-based tracker.",
        "נכשל רק על אנשים.",
        "אין פתרון."
    ],
    correct=1,
    answer=(
        "**המודל של SORT** (constant velocity):\n"
        "state = [cx, cy, s, r, dcx, dcy, ds]\n"
        "- cx, cy: center\n"
        "- s: scale (area)\n"
        "- r: aspect ratio\n"
        "- dcx, dcy, ds: velocities (ההנחה: קבועות)\n\n"
        "**הוא נכשל כש**:\n"
        "1. **רכב פונה**: velocity משתנה מהר → Kalman predict חיזוי שגוי → IoU נמוך → unmatched.\n"
        "2. **אדם משנה כיוון**: הולך ימינה, פתאום עוצר ומתחיל שמאלה. דומה.\n"
        "3. **Camera motion**: אם המצלמה זזה (drone, PTZ), כל החפצים זזים — constant velocity לא תקף.\n\n"
        "**פתרונות**:\n"
        "- **Constant acceleration model**: הוסף שני derivatives ל-state (ddcx, ddcy). מודל מורכב יותר.\n"
        "- **IMM (Interacting Multiple Models)**: 3 Kalmanים במקביל (constant velocity, constant acceleration, turn). המודל שומר probability לכל אחד ומשקל.\n"
        "- **Learning-based**: LSTM מקבל sequence של 5 bboxes ומחזה את ה-6. מדיד יותר, אבל דורש training data של trajectories.\n\n"
        "**Turkey Business**: Sample every 40s — בין samples הפרט זז הרבה, constant velocity לא רלוונטי. לכן הפרויקט לא משתמש ב-continuous tracker אלא בappearance re-ID.\n"
        "**Real_Time_CV**: 30 FPS — constant velocity טוב ב-5 frames (0.17s). nature רציפה.\n\n"
        "**Trick**: גם אם Kalman לא מושלם, עדיף לאשר match גם עם IoU הנמוך יחסית (0.3) ולתת ל-appearance (re-ID) להיכנס."
    ),
    project="Real_Time_CV, Turkey Business",
    followups="מתי Extended Kalman Filter (EKF) נדרש? למה Unscented Kalman (UKF) יכול להיות עדיף?"
))


# ==========================================================================
# Chapter 6: Street Cameras & Live Streaming (10 questions)
# ==========================================================================

BANK.append(Q(
    qid="CV-ST-001",
    chapter=CHAPTERS[5],
    title="HLS vs RTSP vs WebRTC",
    difficulty="בינוני",
    prompt="בפרויקט Turkey Business אתה קולט מ-HLS streams. למה HLS ולא RTSP או WebRTC?",
    options=[
        "HLS חדש יותר.",
        "HLS = HTTP Live Streaming. work over HTTP (no firewall issues), chunks של 2-10 שניות, תומך ב-browsers נטיב. RTSP נמוך-latency אבל דורש UDP port open (לא עובד מאחורי NAT). WebRTC לאמת real-time אבל מורכב לsetup, דורש server STUN/TURN.",
        "HLS מהיר יותר.",
        "אין הבדל."
    ],
    correct=1,
    answer=(
        "**HLS (HTTP Live Streaming)** — Apple 2009:\n"
        "- Video מחולק ל-chunks (.ts) של 2-10 שניות.\n"
        "- Playlist (.m3u8) מציין את סדר ה-chunks.\n"
        "- **Pros**: over HTTP/HTTPS (firewall-friendly), native Safari/iOS, adaptive bitrate.\n"
        "- **Cons**: latency גבוהה (10-30s typical).\n\n"
        "**RTSP**: Real-Time Streaming Protocol (כמו מצלמות אבטחה).\n"
        "- Latency נמוך (<1s).\n"
        "- **Cons**: UDP ports, לא עובד מאחורי NAT, דורש ffmpeg לפענוח בבר.\n\n"
        "**WebRTC**: peer-to-peer real-time.\n"
        "- Latency מינימלי (<500ms).\n"
        "- **Cons**: מורכב (signaling server, ICE, STUN/TURN), לא gen-purpose לshare stream.\n\n"
        "**Turkey Business בחירה**:\n"
        "- IBB (Istanbul Municipality) ו-Konya → HLS. סטנדרט של municipal cameras.\n"
        "- YouTube Live (TH/JP/US) → HLS דרך youtube-dl/yt-dlp.\n"
        "- Latency לא קריטי כי sample every 40s. HLS מושלם.\n\n"
        "**Real_Time_CV**: demo על live cameras. 30 FPS דורש HLS עם low-latency mode (LLHLS, chunks 200ms) או RTSP."
    ),
    project="Turkey Business, Real_Time_CV",
    followups="מה זה LL-HLS (Low-Latency HLS)? איך הוא משיג <3s latency?"
))

BANK.append(Q(
    qid="CV-ST-002",
    chapter=CHAPTERS[5],
    title="Frame sampling — strategies",
    difficulty="בינוני",
    prompt="איך לדגום frames מstream חי? מה ההבדל בין sampling קצב קבוע ל-sampling event-driven?",
    options=[
        "רק FPS קבוע.",
        "(1) Fixed rate: every N frames or every T seconds. פשוט, deterministic. (2) Event-driven: דגום כשmovement detected (background subtraction) או בתום פרק זמן של אי-פעילות. חוסך inference על frames ריקים.",
        "רק event-driven.",
        "זה אותו דבר."
    ],
    correct=1,
    answer=(
        "**Fixed-rate sampling** (Turkey Business: every 40s):\n"
        "- **Pros**: פשוט, measurable, לא תלוי בscene.\n"
        "- **Cons**: מבזבז inference על scenes ריקות (4am, אין אנשים).\n\n"
        "**Event-driven sampling**:\n"
        "- **Background subtraction** (BackgroundSubtractorMOG2, KNN): מזהה pixels שזזו.\n"
        "  - threshold: >1% מהimage זז → trigger inference.\n"
        "- **Optical flow** (Lucas-Kanade, Farneback): מדד תנועה מדוייק.\n"
        "  - heavy, לרוב רק על ROI.\n\n"
        "**הSweet spot**: combine שניהם.\n"
        "- Background subtraction על CPU (זול), אם motion detected → run YOLO.\n"
        "- אם אין motion, sample fallback כל 60s (למקרה שbackground learning misses).\n\n"
        "**Turkey Business**: בחר fixed-rate (40s) כי:\n"
        "1. מצלמות rural, לפעמים ממש ריקות.\n"
        "2. Background subtraction דורש הרבה memory לכל camera.\n"
        "3. Simplicity — לא לסבך deployment של collector.\n"
        "4. 4am/empty scenes → YOLO returns empty detections במהירות (~30ms) — לא עלות גדולה.\n\n"
        "**Real_Time_CV**: 30 FPS continuous — אין sampling. אלא per-layer optimization (heatmap accumulates, לא inference per frame)."
    ),
    project="Turkey Business",
    followups="איך תממש motion-gated inference? מה ה-MOG2 parameters שימושיים?"
))

BANK.append(Q(
    qid="CV-ST-003",
    chapter=CHAPTERS[5],
    title="מצב לילה — איך YOLO מתמודד",
    difficulty="מתקדם",
    prompt="בפרויקט Turkey Business ב-README כתבת ש'night scenes' מתמודדים. מה הסיבות שlight conditions משנות ואיך לפתור?",
    options=[
        "YOLO לא עובד בלילה.",
        "YOLO אומן על COCO (רובה day). בלילה: IR illumination מייצר מבנה שונה, image noise גבוה, saturated lights (מנורות רחוב) מייצרים artifacts. פתרונות: (1) finetune על night data, (2) preprocessing (gamma correction, histogram equalization), (3) low-light aug.",
        "רק GPU יותר חזק.",
        "לשנות conf threshold."
    ],
    correct=1,
    answer=(
        "**הבעיות הטיפוסיות**:\n\n"
        "1. **Color distribution shift**: COCO רובו day (RGB balanced). night: ערוצים dominant (orange streetlights) או monochrome (IR).\n"
        "2. **Noise**: sensor בISO גבוה → grain visible → YOLO רואה 'features' שלא קיימות.\n"
        "3. **Saturated lights**: מנורות רחוב, פנסי רכב → blobs לבנים שהמודל יכול לטעות ב-persons/objects.\n"
        "4. **Motion blur**: shutter פתוח לאוזן אור → אובייקטים מטושטשים.\n\n"
        "**פתרונות**:\n"
        "- **Finetune**: לקחת את YOLOv8s וfinetune על dataset night (Cityscapes night, או labeled night scenes).\n"
        "- **Preprocessing**:\n"
        "  - Gamma correction (γ=1.5-2.0): מבריק dark regions.\n"
        "  - CLAHE (Contrast Limited Adaptive Histogram Equalization): מאזן אזורים דינמית.\n"
        "  - Gaussian blur → noise reduction לפני inference.\n"
        "- **Augmentation**: באימון — add noise, reduce brightness, color jitter extreme.\n\n"
        "**Turkey Business בפועל**: YOLOv8s COCO-pretrained, ללא finetune. המצבגים של הcameras קבועים (לא זז קימה) → background subtraction עוזר — 'אנשים' מזוהים גם כ-delta מהfrac הקבוע. גם README מציג night scenes עובדות. confidences יורדות, אבל אנשים ורכבים עם lights נראים.\n\n"
        "**Real_Time_CV**: Fire detector (YOLO26 fire finetune) מאומן על fire imagery שכוללת night. גם faces: YuNet עם 'far-face rescue pass' — שני scales."
    ),
    project="Turkey Business, Real_Time_CV",
    gotchas="Day/night detection הוא meta-problem. אפשר לשלב classification פשוט (brightness average) ולנתב ל-model מתאים."
))

BANK.append(Q(
    qid="CV-ST-004",
    chapter=CHAPTERS[5],
    title="Host breaker & backoff",
    difficulty="מתקדם",
    prompt="בTurkey Business יש HostBreaker שמנוחה 20 דקות אחרי 4 דחיות HTTP 403/429 רצופות. למה?",
    options=[
        "stylistic.",
        "אם stream מחזיר 403 (blocked) או 429 (rate limited), המשך retry יגדיל block ויבזבז resources. Host breaker = circuit breaker pattern — resting הhost, מבצע probe בסוף הrest, ורק אז ממשיך. מונע cascading failures.",
        "HTTP דורש.",
        "רק בeverything."
    ],
    correct=1,
    answer=(
        "**Circuit Breaker Pattern** (Nygard 2007):\n\n"
        "**States**:\n"
        "- **Closed**: הכל עובד, requests עוברים.\n"
        "- **Open**: אחרי N failures רצופות, דוחה requests מיד (לא ניסה לפנות לhost). מעבר ל-open על כמה זמן.\n"
        "- **Half-open**: אחרי timeout, מנסה 1 probe. אם הצליח → Closed. אם נכשל → Open שוב.\n\n"
        "**Turkey Business implementation**:\n"
        "- 4 consecutive 403/429 → Open (host breaker)\n"
        "- 20 דקות rest\n"
        "- Single probe → resume\n\n"
        "**למה זה חיוני ב-production**:\n"
        "- **Rate limits**: אם IBB יאשר 100 req/h והקוד ימשיך לדחוף → עוד blocking → escalation עם Host.\n"
        "- **Geo-blocking**: אם GCP IP נחסם → אין טעם לsper.\n"
        "- **Cascading failures**: 4 cameras של הhost אחד → אם אחד blocked, כולם מקבלים 403. בלי breaker, כל ה-4 ינסו שוב ב-loop → DDoS עצמי → Worse Block.\n\n"
        "**הערה**: גם CameraPool עם patience דומה — 3 misses רצופות → rest 15 דקות לאותה camera. זה ברמת camera, לא host.\n\n"
        "**General pattern**: Libraries כמו tenacity (Python) או circuitbreaker (Node) מספקות. גם resilience4j ב-Java."
    ),
    project="Turkey Business",
    followups="מה זה Exponential Backoff? איך משלבים אותו עם Circuit Breaker?"
))

BANK.append(Q(
    qid="CV-ST-005",
    chapter=CHAPTERS[5],
    title="TTL ו-data lifecycle",
    difficulty="בינוני",
    prompt="Turkey Business משתמש ב-Firestore TTL של 24h לmetric data. למה זה חשוב?",
    options=[
        "Firestore דורש.",
        "Cost control: Firestore costs scale עם data size. 4 cameras × 24h × sample per 40s = ~8,640 documents/day. ללא TTL ב-30 days, זה 260K docs. TTL מוחק אוטומטית → pay-per-day, not pay-per-year. גם GDPR-friendly (short retention).",
        "בגלל Security.",
        "רק בחירה."
    ],
    correct=1,
    answer=(
        "**הcalculation**:\n"
        "- Sample every 40s = 2160 samples/day per camera\n"
        "- 4 active cameras = 8640 documents/day\n"
        "- Storage per doc ~1KB = 8MB/day\n"
        "- Firestore free tier = 1GB\n\n"
        "**בלי TTL**: 8MB/day × 365 = 2.9GB/year. עוברים free tier אחרי 4 חודשים.\n"
        "**עם TTL 24h**: תמיד <8MB active. free tier לעולמים.\n\n"
        "**Cost breakdown בFirestore**:\n"
        "- Reads: $0.06 / 100K\n"
        "- Writes: $0.18 / 100K\n"
        "- Storage: $0.18 / GB-month\n"
        "8640 writes/day = 260K writes/month = ~$0.47 (free tier 20K/day covers).\n\n"
        "**Firebase Storage** ל-snapshots (anomaly, returning visitor): 24h lifecycle הגם (מוגדר ב-Storage Rules).\n\n"
        "**Trade-offs**:\n"
        "- **Short retention**: data lost אחרי 24h. לא אפשרי analytics long-term.\n"
        "- **Solution**: daily digest — 5:00 UTC batch שאוסף ומסכם את היום, שומר summary בCloud Storage נפרד (long-term cheap).\n\n"
        "**RoadGuard**: אותה retention policy על citizen photos. 30 days לfrom report date, אחרי agentic verdict. GDPR-compliant.\n\n"
        "**General principle**: הפרידו hot data (live, short-TTL, expensive storage) מ-cold data (aggregates, long retention, cheap storage כגון BigQuery)."
    ),
    project="Turkey Business, RoadGuard",
    followups="מתי BigQuery כדאי על Firestore? איך תעבור data בין השניים?"
))

BANK.append(Q(
    qid="CV-ST-006",
    chapter=CHAPTERS[5],
    title="Anomaly detection ב-counts time series",
    difficulty="מתקדם",
    prompt="Turkey Business מזהה anomalies בcounts של כל camera. איזה gate מתאים?",
    options=[
        "שוני random.",
        "Z-score עם חלון זמני נעצר (rolling): if |value - rolling_mean| > k*rolling_std, אנומליה. גם EWMA (exponentially weighted moving average) למתכנס מהר. שני אלו detect spikes/dips ללא seasonal-free data.",
        "רק max threshold.",
        "ML model."
    ],
    correct=1,
    answer=(
        "**Z-score עם rolling window**:\n"
        "window = last 60 samples (40 minutes)\n"
        "μ = mean(window), σ = std(window)\n"
        "if |x - μ| > 3*σ: anomaly\n\n"
        "**יתרונות**: פשוט, אינטואיטיבי, לא דורש training.\n"
        "**חסרונות**:\n"
        "- **Seasonality**: 9am rush hour בטבעיות גבוה. z-score יסמן anomaly.\n"
        "- **Concept drift**: אם baseline משתנה אט-אט, window לא מעדכן מהר.\n\n"
        "**EWMA**: עדיף אם baseline זז.\n"
        "μ_t = α*x_t + (1-α)*μ_{t-1}\n"
        "σ_t דומה.\n\n"
        "**יותר מתקדם - seasonal decomposition**:\n"
        "STL: splits signal ל-trend + seasonal + residual. anomaly על residual בלבד.\n"
        "עובד טוב ל-daily patterns.\n\n"
        "**Turkey Business בפועל**: anomaly gate — כנראה z-score או heuristic simple. העיקר snapshot לstorage כשanomaly מתרחשת — researcher יכול לבדוק בדיעבד.\n\n"
        "**Neural**: Isolation Forest, LSTM autoencoder — יותר כוח אבל overkill לstream של 4 מצלמות.\n\n"
        "**Real_Time_CV — Body anomalies layer**: אלה לא time-series אלא pose-based (sudden motion, fall detection). אחר לגמרי."
    ),
    project="Turkey Business",
    followups="מה זה Prophet של Facebook? למה הוא פופולרי ל-time series anomaly?"
))

BANK.append(Q(
    qid="CV-ST-007",
    chapter=CHAPTERS[5],
    title="YouTube Live as camera source",
    difficulty="בינוני",
    prompt="Turkey Business קולט מ-YouTube Live (TH/JP/US cameras). מה הקאצ'ים?",
    options=[
        "קל מאוד.",
        "youtube-dl/yt-dlp מייצר stream URL אבל: URL expires (צריך re-extract periodic), bitrate varies (adaptive), YouTube מגביל region (VPN lock). פתרון: refresh URL כל X דקות, fallback ל-alternative cameras.",
        "YouTube לא עובד.",
        "אין ממשק."
    ],
    correct=1,
    answer=(
        "**הפרקטיקה**:\n"
        "```bash\n"
        "yt-dlp -g 'https://youtube.com/watch?v=<id>' --live-from-start\n"
        "# Returns direct HLS/DASH URL\n"
        "```\n\n"
        "**Challenges**:\n"
        "1. **URL expiration**: YouTube signed URLs expire אחרי ~6h. הcollector חייב לחדש.\n"
        "2. **Live cameras drop**: streamer נעלם (nighttime, maintenance). YouTube מחזיר 'private video' או 'stream ended'.\n"
        "3. **Adaptive bitrate**: HLS playlist מציע כמה qualities. yt-dlp בחירה ברירת מחדל נכונה אבל לפעמים בorna.\n"
        "4. **Region lock**: cameras ב-US/TH/JP → YouTube מאפשר מ-GCP (US) אבל לפעמים חוסם.\n"
        "5. **Geo hopping**: Turkey Business הצהיר rotation country (TR→TH→JP→US). כל country = מציאותיות טריות של עבודה.\n\n"
        "**Turkey Business בפועל**:\n"
        "- CameraPool per country עם bench של cameras.\n"
        "- Miss 3 times in a row → camera rest 15 min.\n"
        "- HostBreaker ל-youtube.com אחרי 4 failures → rest 20 min.\n"
        "- Priority ladder: TR first, fallback ל-TH/JP/US כש-TR empty.\n"
        "- Periodic re-probe של TR לחזור שם כשזמין.\n\n"
        "**Alternative**: ה-IBB (Istanbul Municipality) מציע cameras רשמיות משלהם. הפרויקט אוהב אותן אבל מ-GCP (UShz) הן blocked. לכן ה-YouTube fallback."
    ),
    project="Turkey Business",
    followups="איך תממש health-check של stream לבדוק שהוא live ולא frozen?"
))

BANK.append(Q(
    qid="CV-ST-008",
    chapter=CHAPTERS[5],
    title="Parking discovery from persistence",
    difficulty="מתקדם",
    prompt="Real_Time_CV Layer 'Parking' מגלה ספים לבד. איך?",
    options=[
        "מוגדר ידנית.",
        "Vehicle persistence: אם vehicle מזוהה באותו bbox (IoU>0.8) במשך N דקות רצופות, זהו 'parked'. המיקום נרשם. אחרי threshold של vehicles שונים שחנו שם → זה parking spot. אחרי זה, occupancy detected כ-vehicle in/out of defined zone.",
        "YOLO למד parking.",
        "רק PTZ."
    ],
    correct=1,
    answer=(
        "**הunsupervised discovery**:\n"
        "1. **Vehicle tracking**: לכל track של vehicle, מדוד אחוז frames שהIoU עם הbbox הממוצע שלו > 0.8.\n"
        "2. **Parked classification**: אם persistence_ratio > 0.95 ו-duration > 5 min → 'parked'.\n"
        "3. **Spot localization**: clusters של parked locations (DBSCAN על bbox centers) = candidate spots.\n"
        "4. **Validation**: spot מאושר אחרי שראה ≥ 3 vehicles שונים חונים שם ב-24h.\n\n"
        "**Live occupancy**: אחרי שspot מוגדר, check:\n"
        "- vehicle bbox with IoU > 0.5 to spot → occupied\n"
        "- else → empty\n"
        "עדכון real-time בלי re-tracking מלא.\n\n"
        "**Edge cases**:\n"
        "- **Illegal parking**: vehicle on a crosswalk ירשם כ-'parked' ופרס 'ספוט'. פתרון: לbq וGIS data (לא לפרויקט real-time פרטי).\n"
        "- **Delivery vans**: חונים קצת (5-10 min). threshold נדרש — 20 min למנוע FP.\n"
        "- **Very long stays**: vehicle שחונה 24h (לא זז) → background subtraction יטפוס אותו כ-background. הוא 'יעלם'. פתרון: refresh background learning אחת ל-X דקות.\n\n"
        "**RoadGuard comparison**: RoadGuard מזהה static damage, לא moving vehicles. אין persistence detection. שתי בעיות שונות.\n\n"
        "**הערה**: זה approach classic CV (background subtraction, tracking) שמסקנה semantic (what's a spot). Neural network לשלב זה overkill."
    ),
    project="Real_Time_CV",
    followups="איך תממש zoning של spots לקבוצות (disabled / EV / short-term)?"
))

BANK.append(Q(
    qid="CV-ST-009",
    chapter=CHAPTERS[5],
    title="Background subtraction — MOG2 vs KNN",
    difficulty="בינוני",
    prompt="OpenCV מציע cv2.createBackgroundSubtractorMOG2() ו-KNN. איזה עדיף מתי?",
    options=[
        "MOG2 תמיד.",
        "MOG2 (Mixture of Gaussians 2): מהיר, טוב לsemi-static scenes, שליטה בshadows. KNN: מדויק יותר במצבים מורכבים (shadows, illumination changes), איטי יותר. סטריט קמריה רבים → MOG2; indoor עם אור משתנה → KNN.",
        "KNN תמיד.",
        "שניהם זהים."
    ],
    correct=1,
    answer=(
        "**MOG2** (Zivkovic 2004):\n"
        "- **איך**: לכל pixel, מודל של K Gaussian distributions. הגדול של קבוצות ה-frequent = background.\n"
        "- **Pros**: מהיר (O(K) per pixel), יציב, תומך shadow detection (shadows = 127 ב-mask).\n"
        "- **Cons**: פחות מדויק בmix dynamic.\n\n"
        "**KNN** (Zivkovic & van der Heijden 2006):\n"
        "- **איך**: per-pixel KNN — שומר N samples היסטוריים, סופר כמה 'קרובים' ל-current pixel value.\n"
        "- **Pros**: מדויק יותר, לא מניח Gaussian, מתאים מהר לshadows/illumination.\n"
        "- **Cons**: איטי, memory גדול (N samples per pixel).\n\n"
        "**הפרקטיקה**:\n"
        "```python\n"
        "sub = cv2.createBackgroundSubtractorMOG2(\n"
        "    history=500,           # הלמידה recent 500 frames\n"
        "    varThreshold=16,       # threshold לforegground decision\n"
        "    detectShadows=True      # gray shadows instead of black\n"
        ")\n"
        "fg_mask = sub.apply(frame)\n"
        "# fg_mask: 0=background, 127=shadow, 255=foreground\n"
        "```\n\n"
        "**Real_Time_CV**: Body anomaly/tripwire layer משתמש בmotion gating. MOG2 הוא נכון ל-street cameras (שיניים dominant עם חפצים מעבר — הvariances ב-מנהג trust-background model טוב).\n\n"
        "**Turkey Business**: לא משתמש ב-background subtraction (sample-based, לא continuous). אבל אם היה continuous, MOG2 היה עוזר לscreen frames ריקים לפני inference.\n\n"
        "**Edge**: Cities עם עלים שזזים ברוח, מים (מסלולי הכחול), תנועת עננים → כל אלו 'יטולטלו' ב-background model → MOG2 לומד אותם ולא מעביר כ-foreground."
    ),
    project="Real_Time_CV",
    followups="מה זה ViBe ו-PBAS? למה הם עדיפים על MOG2 במקרים מסוימים?"
))

BANK.append(Q(
    qid="CV-ST-010",
    chapter=CHAPTERS[5],
    title="Homography — transform ground plane",
    difficulty="מתקדם",
    prompt="Real_Time_CV dry camera על רחוב בTh. איך למדוד מהירויות אמיתיות (km/h) של רכבים?",
    options=[
        "YOLO נותן את זה.",
        "Homography matrix H שעוברת pixels → world coordinates. calibrate ב-4 landmark points עם ground truth coords. לכל track, ניתן לקבל (x_world, y_world) ולחשב velocity ב-m/s → km/h.",
        "רק ב-GPS.",
        "אי אפשר."
    ],
    correct=1,
    answer=(
        "**הבעיה**: bbox displacement ב-pixels לא = displacement ב-meters. perspective.\n\n"
        "**הפתרון — Homography**:\n"
        "Matrix 3x3 H ש-maps points מ-image plane ל-world plane (ground).\n"
        "[x', y', w']^T = H · [u, v, 1]^T\n"
        "(x, y) = (x'/w', y'/w')\n\n"
        "**Calibration**:\n"
        "1. בחר 4 landmark points בimage (4 פינות של crosswalk, 4 פינות של lane markers).\n"
        "2. מדוד את ה-world coords שלהם ב-meters (מGIS, Google Maps, GPS, או מדידה ידנית).\n"
        "3. cv2.findHomography(image_points, world_points) → H.\n\n"
        "**Velocity computation**:\n"
        "- לכל track, בכל frame, מקם את foot-of-bbox בmeter-space ע\"י H.\n"
        "- Δworld_distance ÷ Δtime = m/s.\n"
        "- × 3.6 = km/h.\n\n"
        "**Real_Time_CV — Paths layer**: 'honest speed tiers'. כנראה לא מדידות מדויקות לכל rchicle (צריך calibration per camera), אלא tier-based:\n"
        "- Slow (walking pace): trail short, identity color specific\n"
        "- Medium (cycling/slow car): medium trail\n"
        "- Fast (car at speed): long trail\n\n"
        "**הערה**: 'Honest' ב-README המקורי רומז שמציג את ההגבלות — לא מתחזה למדידה מהירות אמיתית ללא calibration.\n\n"
        "**Edge cases**:\n"
        "- **Non-flat ground**: הומוגרפיה דורשת planar. קאפ עולה → distortion.\n"
        "- **Zoom/PTZ**: H משתנה עם כל זז. דורש re-calibration או continuous feature tracking.\n\n"
        "**Turkey Business**: לא מודד speed — רק counting. אין צורך ב-homography."
    ),
    project="Real_Time_CV",
    followups="איך לtargetomate calibration? האם יש עוד features של הread שמציעים landmarks?"
))


# ==========================================================================
# Chapter 7: Segmentation, Pose, LPR, CLIP (10 questions)
# ==========================================================================

BANK.append(Q(
    qid="CV-SG-001",
    chapter=CHAPTERS[6],
    title="Semantic vs Instance Segmentation",
    difficulty="בינוני",
    prompt="מה ההבדל בין semantic segmentation (כמו SegFormer ב-Beirut) ל-instance segmentation (כמו YOLOv8-seg)?",
    options=[
        "semantic הוא classification.",
        "Semantic: לכל pixel → class label. אין הפרדה בין חפצים מאותו class (שני אנשים = גוש 'person' אחד). Instance: לכל pixel → (class, instance_id). אנשים אינדיבידואליים. Semantic עדיף לשדות כמו 'אחוז ירק בעיר' (Beirut), instance ל-counting.",
        "הם זהים.",
        "רק instance באמת ZH."
    ],
    correct=1,
    answer=(
        "**Semantic Segmentation**:\n"
        "- Input: H×W×3 image\n"
        "- Output: H×W map of class IDs\n"
        "- **דוגמה Beirut**: SegFormer-Cityscapes מחזיר maps עם classes {road, sky, vegetation, building, ...}.\n"
        "- **Metric**: vegetation_frac = #pixels[class=vegetation] / (H*W). פשוט משמעי!\n\n"
        "**Instance Segmentation**:\n"
        "- Input: H×W×3 image\n"
        "- Output: H×W×N (N binary masks, one per instance) + class labels\n"
        "- **דוגמה**: YOLOv8-seg, Mask R-CNN.\n"
        "- **משתמש אם צריך לספור דברים** (אנשים, רכבים), או לretrieveלי instance.\n\n"
        "**Panoptic Segmentation**:\n"
        "- Combination. 'stuff' classes (sky, road) → semantic; 'things' (person, car) → instance.\n"
        "- Cityscapes panoptic challenge.\n\n"
        "**Beirut specific**:\n"
        "- SegFormer-Cityscapes → semantic. חישוב vegetation_frac = פשוט.\n"
        "- 'greenery map' (fig 4 ב-README) = per-image vegetation_frac scatter על מפה.\n"
        "- אין צורך ב-instance — שאלת greenery היא 'כמה ירק', לא 'כמה עצים בודדים'.\n\n"
        "**SegFormer specific**:\n"
        "- Transformer-based (לא CNN)\n"
        "- Hierarchical features (4 scales)\n"
        "- lightweight MLP decoder\n"
        "- State-of-the-art on Cityscapes in 2021"
    ),
    project="Beirut",
    followups="מה זה mIoU metric ולמה לא pixel accuracy?"
))

BANK.append(Q(
    qid="CV-SG-002",
    chapter=CHAPTERS[6],
    title="SegFormer — למה transformer ולא CNN",
    difficulty="מתקדם",
    prompt="SegFormer (2021) השתמש ב-transformer במקום בCNN הקלאסי (U-Net, DeepLab). מה היתרון?",
    options=[
        "מהיר יותר.",
        "Hierarchical Transformer Encoder (אופן דומה ל-Swin): multi-scale features (stride 4, 8, 16, 32) עם global receptive field מהשכבה הראשונה. decoder הוא MLP פשוט בלי convolutions. התוצאה: mIoU גבוה על Cityscapes עם פחות פרמטרים.",
        "יותר BlueRange.",
        "רק ClassIfication."
    ],
    correct=1,
    answer=(
        "**הarchitecture**:\n"
        "**Encoder**: Mix Transformer (MiT). דומה ל-Swin אבל יעיל יותר:\n"
        "- 4 stages, כל stage מוריד רזולוציה ב-2x\n"
        "- self-attention עם 'overlap patch embedding' (שומר spatial context)\n"
        "- 'efficient self-attention' עם sequence reduction ratio\n\n"
        "**Decoder**: 'All-MLP decoder':\n"
        "- לכל feature map: MLP → unify channels to 256\n"
        "- Upsample כולם ל-H/4 × W/4\n"
        "- Concatenate → MLP → predict\n"
        "- אין convolution בdecoder כלל. פשוט מדהים.\n\n"
        "**יתרונות**:\n"
        "1. **Global context מוקדם**: self-attention רואה כל הimage כבר בstage 1. CNN צריך הרבה שכבות לreceptive field גדול.\n"
        "2. **Less parameters**: SegFormer-B0 = 3.7M, SegFormer-B5 = 84.7M. DeepLabv3+ >40M לprofile דומה.\n"
        "3. **SOTA**: B4 = 51.1 mIoU על Cityscapes val (2021).\n\n"
        "**Beirut context**: SegFormer-B1/B2 (בחירה מקובלת ל-production) על Cityscapes weights. inference ~100ms per image GPU, 500ms CPU. ב-43,611 תמונות: GPU = ~1.5h, CPU = 6h. סביר לbatch.\n\n"
        "**הערה**: Mask2Former (2022) עקף SegFormer. SAM (2023) שינה את המשחק לחלוטין עם promptable segmentation."
    ),
    project="Beirut",
    followups="מה זה positional encoding בSegFormer? למה זה שונה מ-ViT?"
))

BANK.append(Q(
    qid="CV-SG-003",
    chapter=CHAPTERS[6],
    title="Mask R-CNN — שני שלבים",
    difficulty="מתקדם",
    prompt="Mask R-CNN שני שלבי detection-then-segment. איך זה עובד?",
    options=[
        "שלב אחד בלבד.",
        "(1) RPN (Region Proposal Network) מייצר candidate bboxes. (2) ROI Align (שיפור של ROI Pool) חותך features לגודל קבוע. (3) שני heads במקביל: class + bbox regression, וmask prediction (FCN על ה-ROI). Mask = 28x28 per-class, upsampled ל-bbox size.",
        "רק boxes.",
        "ARs."
    ],
    correct=1,
    answer=(
        "**Architecture**:\n\n"
        "1. **Backbone** (ResNet-50/101 + FPN): features multi-scale.\n"
        "2. **RPN**: לכל anchor, חוזה objectness + bbox refinement. Top-K proposals.\n"
        "3. **ROI Align**: per proposal, חותך features לגודל קבוע (לרוב 7x7 או 14x14). Align (לא Pool) שומר sub-pixel alignment.\n"
        "4. **Heads** (parallel):\n"
        "   - **Classification head**: K+1 classes (K classes + background)\n"
        "   - **Box regression head**: refinement\n"
        "   - **Mask head**: FCN (4 conv + upsample). Output: 28×28×K masks (one per class).\n\n"
        "**Inference**:\n"
        "1. Mask head מחזיר K masks per ROI.\n"
        "2. בחר את הmask של ה-predicted class.\n"
        "3. Resize ל-bbox size.\n"
        "4. Binarize (>0.5).\n\n"
        "**יתרונות**:\n"
        "- **Accuracy**: SOTA on COCO לשנים.\n"
        "- **Mask בqualidad גבוהה**: 28x28 גרידים softmasks → smooth boundaries.\n\n"
        "**חסרונות**:\n"
        "- **Slow**: two-stage, ~200ms per image GPU.\n"
        "- **Complex**: הרבה hyperparameters.\n\n"
        "**השוואה YOLOv8-seg**:\n"
        "- **Single-stage** (כמו YOLO), inference ~30ms GPU.\n"
        "- **Prototypes**: במקום mask per-ROI, חוזה K prototypes גלובליים + coefficients per-detection.\n"
        "- Mask(i) = sigmoid(sum_j coef[i,j] * proto[j])\n"
        "- חוסך הרבה חישוב.\n\n"
        "**הפרויקטים שלך**: לא השתמשת ב-Mask R-CNN ישירות. Real_Time_CV — YOLOv8-seg עבור שמות וstuff. Beirut — semantic בלבד (SegFormer)."
    ),
    project="Real_Time_CV",
    followups="מה זה ROI Align? למה זה עדיף על ROI Pool?"
))

BANK.append(Q(
    qid="CV-SG-004",
    chapter=CHAPTERS[6],
    title="Pose estimation — COCO keypoints",
    difficulty="בינוני",
    prompt="Real_Time_CV Layer 'Pose' משתמש ב-yolov8-S pose. מה זה 'COCO-17 keypoints'?",
    options=[
        "17 רשתות.",
        "COCO Human Pose dataset הגדיר 17 keypoints לכל body: nose, left_eye, right_eye, left_ear, right_ear, left_shoulder, right_shoulder, left_elbow, right_elbow, left_wrist, right_wrist, left_hip, right_hip, left_knee, right_knee, left_ankle, right_ankle. yolov8-pose חוזה (x,y,conf) לכל אחד.",
        "17 layers.",
        "17 classes."
    ],
    correct=1,
    answer=(
        "**17 COCO keypoints**:\n"
        "1. nose\n"
        "2-3. left/right eye\n"
        "4-5. left/right ear\n"
        "6-7. left/right shoulder\n"
        "8-9. left/right elbow\n"
        "10-11. left/right wrist\n"
        "12-13. left/right hip\n"
        "14-15. left/right knee\n"
        "16-17. left/right ankle\n\n"
        "**Per-keypoint output**: (x, y, visibility). visibility=0 (not present), 1 (occluded but labeled), 2 (visible).\n\n"
        "**Training / Evaluation**:\n"
        "- **OKS (Object Keypoint Similarity)**: PCK-like metric, אומדן similarity בין predicted לGT keypoints.\n"
        "- **mAP@OKS**: analog ל-mAP@IoU ב-detection.\n\n"
        "**YOLOv8-pose**:\n"
        "- Head מוסיף keypoint regression: לכל detection, 17 × (x, y, conf) = 51 outputs נוספים.\n"
        "- Loss: MSE על coords + BCE על visibility.\n\n"
        "**Real_Time_CV — Pose layer**:\n"
        "- 'Six-region skeletons with left/right limb separation': כנראה מחבר keypoints לקבוצות:\n"
        "  - Head (0-4)\n"
        "  - Torso (5-6, 11-12)\n"
        "  - Left arm (5, 7, 9)\n"
        "  - Right arm (6, 8, 10)\n"
        "  - Left leg (11, 13, 15)\n"
        "  - Right leg (12, 14, 16)\n"
        "- הsix regions צבע קווים/joints במהלך drawing.\n\n"
        "**Body anomaly detection** (Real_Time_CV Layer 'Body'):\n"
        "- משתמש ב-pose: sudden motion (velocity spike בkeypoints), fall suspect (hip y > knee y = שכב), posture abnormal.\n"
        "- \"st-gcn\" spatiotemporal graph conv network — מודל extra לaction recognition מעל keypoints."
    ),
    project="Real_Time_CV",
    followups="מה זה OpenPose? מה ההבדל מ-YOLOv8-pose?"
))

BANK.append(Q(
    qid="CV-SG-005",
    chapter=CHAPTERS[6],
    title="Two-stage LPR — למה לא end-to-end?",
    difficulty="מתקדם",
    prompt="Real_Time_CV LPR הוא two-stage: (1) YOLOv11-S plate finetune מוצא plates בvehicle crop. (2) fast-plate-ocr קורא. למה לא end-to-end?",
    options=[
        "הם אותו דבר.",
        "End-to-end cogent אבל: (1) LPR datasets קטנים (10K-50K) ⇒ model overfits. (2) OCR דורש resolution high (plate crop 200x60) ⇒ דרוש crop-before-read. (3) flexibility — משנה את הOCR bez שינוי detector. (4) classic CV wisdom: two simple models > one complex.",
        "Slow yotr.",
        "Memory."
    ],
    correct=1,
    answer=(
        "**הpipeline הDetailed**:\n\n"
        "**Stage 1 — Vehicle detection** (YOLO26):\n"
        "- Input: full frame (e.g. 1280x720)\n"
        "- Output: vehicle bboxes (cars, trucks, motorcycles)\n\n"
        "**Stage 2 — Plate detection** (yolov11-S plate finetune):\n"
        "- Input: crop of vehicle (e.g. 400x300)\n"
        "- Output: plate bbox within crop\n"
        "- Trained specifically on plates. detects small text regions.\n\n"
        "**Stage 3 — Super-resolution (optional)** (ESPCN x4):\n"
        "- Input: plate crop (often 50x20 pixels)\n"
        "- Output: 200x80 upscaled\n"
        "- helps OCR on far plates\n\n"
        "**Stage 4 — OCR** (fast-plate-ocr cct_s_v2):\n"
        "- CRNN or transformer-based\n"
        "- Input: plate crop\n"
        "- Output: character string\n\n"
        "**Advantages of multi-stage**:\n"
        "1. **Composability**: Swap plate detector without changing vehicle detector.\n"
        "2. **Data efficiency**: Each stage trained on task-specific data (vehicle datasets are HUGE, plate datasets are smaller).\n"
        "3. **Resolution**: OCR needs high-res input. Cropping first lets us only resize the plate region, not the whole frame.\n"
        "4. **Per-country grammar**: Layer 4 (OCR) can have country-specific postprocessing (Thai script fallback, Arabic fallback).\n\n"
        "**Disadvantages**:\n"
        "- **Cascading errors**: If Stage 1 misses a vehicle, Stages 2-4 never run.\n"
        "- **Latency**: 4 stages = cumulative time.\n\n"
        "**Real_Time_CV handles this**: 'the system never invents one' — 2-stage OCR earns plate only if both stages confident."
    ),
    project="Real_Time_CV",
    gotchas="'Never invents one' = conf threshold strict on OCR. Better FN than FP — a wrong plate number is legally toxic.",
    followups="How would you handle non-Latin plates (Chinese, Hebrew)?"
))

BANK.append(Q(
    qid="CV-SG-006",
    chapter=CHAPTERS[6],
    title="CLIP — how does it work",
    difficulty="מתקדם",
    prompt="Beirut used CLIP embeddings. מה CLIP עושה ולמה שימושי לclassification של בניינים חשודים?",
    options=[
        "רק text.",
        "CLIP (Contrastive Language-Image Pre-training, OpenAI 2021): שני encoders — image (ViT) וtext. מאומנים contrastively על 400M image-caption pairs. התוצאה: shared embedding space — תמונה ו-text semantically קרובים → similar embeddings. שימוש: feature extractor universal without further training.",
        "סוג של YOLO.",
        "רק regression."
    ],
    correct=1,
    answer=(
        "**Training**:\n"
        "- 400M (image, caption) pairs מScrape של האינטרנט.\n"
        "- Image Encoder (ViT-B/32, ViT-L/14): image → vector 512 or 768 dim.\n"
        "- Text Encoder (Transformer): text → vector same dim.\n"
        "- **Contrastive loss**: batch של 32K pairs. לכל image i, positive הוא ה-text שלה, negatives הם 32K-1 האחרים. softmax cross-entropy.\n\n"
        "**Results**:\n"
        "- **Zero-shot classification**: לכל class, יוצרים prompt ('a photo of a dog'). מחשבים cos_sim בין image embedding לprompt embeddings. argmax.\n"
        "- **Feature extractor**: CLIP embedding הוא feature חזק לכל task (classification, retrieval, clustering).\n\n"
        "**Beirut context — 2 uses**:\n"
        "1. **Feature extractor**: CLIP ViT-L/14 → 768-dim embedding per image. Logistic regression מאומנת על embeddings → damage classifier. AUC=0.901.\n"
        "2. **Similarity search**: FAISS index על CLIP embeddings. query image → find K nearest בimage space. 'find images like this one' feature של הdashboard.\n\n"
        "**למה CLIP עדיף על ImageNet pretrained**:\n"
        "- **Domain generality**: ImageNet-trained features work best on ImageNet-like photos. CLIP ראה הכל.\n"
        "- **Semantic**: CLIP embeddings שוכנים בspace שמקבץ דברים סמנטית דומים (buildings, trees, cars). ImageNet features לפעמים מקבצים textureal features (כחול, אדום).\n\n"
        "**Panorama handling**: CLIP אומן על perspective images (לא 360°). Beirut cubemap-unwraps panoramas ל-4 perspective views, מריץ CLIP על כל אחד, מחבר embeddings.\n\n"
        "**cost**: CLIP inference ~50ms GPU per image. 43K images → ~35 min.\n\n"
        "**Alternative**: DINO, SAM features, DreamSim. CLIP עדיין הכי שימושי לretrieval/classification."
    ),
    project="Beirut",
    followups="מה זה prompt engineering בCLIP? למה 'a photo of X' עדיף על 'X'?"
))

BANK.append(Q(
    qid="CV-SG-007",
    chapter=CHAPTERS[6],
    title="FAISS — חיפוש similarity מהיר",
    difficulty="מתקדם",
    prompt="Beirut משתמש ב-FAISS לsimilarity search על 43K CLIP embeddings. מה FAISS והאלגוריתמים שלו?",
    options=[
        "רק מבנה נתונים.",
        "FAISS (Facebook AI Similarity Search): library לsimilarity search efficient על vectors גדולים. שני אלגוריתמים עיקריים: (1) IndexFlatL2 — brute force, מדויק, O(N). (2) IndexIVFPQ — inverted-file + product-quantization — approximate, O(log N), חסכון ram פי 10-50.",
        "רק database.",
        "גרפים."
    ],
    correct=1,
    answer=(
        "**הצורך**: חיפוש k-NN ב-N vectors d-dim הוא O(N*d) בbrute force. 43K vectors × 768 dims = 33M operations per query. feasible.\n"
        "**אבל** 10M vectors × 768 dims = 7.6B per query. לא feasible → need approximate.\n\n"
        "**FAISS algorithms**:\n\n"
        "1. **IndexFlatL2**: brute force. accurate, slow.\n"
        "```python\n"
        "import faiss\n"
        "index = faiss.IndexFlatL2(768)\n"
        "index.add(embeddings)\n"
        "D, I = index.search(query, k=10)\n"
        "```\n\n"
        "2. **IndexIVFFlat**: partition data ל-N clusters (k-means). query → find nearest clusters → search within. O(N/k) approximate.\n"
        "```python\n"
        "quantizer = faiss.IndexFlatL2(768)\n"
        "index = faiss.IndexIVFFlat(quantizer, 768, nlist=100)\n"
        "index.train(embeddings)  # k-means על sample\n"
        "index.add(embeddings)\n"
        "index.nprobe = 10  # how many clusters to search\n"
        "```\n\n"
        "3. **IndexIVFPQ**: PQ = product quantization. חוסך memory (8 bytes per vector instead of 768*4=3072). loss בaccuracy של ~5-10%.\n\n"
        "4. **IndexHNSW**: Hierarchical Navigable Small World. graph-based, fast, modern SOTA.\n\n"
        "**Beirut בפועל**: עם 43K, IndexFlatL2 מספיק (~100ms per query). IVF לא נדרש.\n\n"
        "**הדcarfire**:\n"
        "- **GPU version**: `faiss-gpu` — 10-100x faster על index גדול.\n"
        "- **Normalize לcosine**: FAISS עושה L2. לcosine: normalize vectors אולי → L2 = 2 - 2*cos."
    ),
    project="Beirut",
    followups="מה זה HNSW וכיצד הוא עובד graph-based?"
))

BANK.append(Q(
    qid="CV-SG-008",
    chapter=CHAPTERS[6],
    title="Face detection — YuNet vs RetinaFace",
    difficulty="מתקדם",
    prompt="Real_Time_CV Layer 'Faces' משתמש ב-YuNet. למה לא RetinaFace (SOTA 2019)?",
    options=[
        "YuNet חדש יותר.",
        "YuNet (OpenCV 2023): שיעור millionים ל-CPU inference, 76KB model size, 1ms per face on laptop. RetinaFace: accurate יותר אבל 10x איטי, 30MB model. Real-time on CPU עדיף YuNet. RetinaFace אם יש GPU ונדרשת accuracy maximum.",
        "RetinaFace לא עובד.",
        "אין הבדל."
    ],
    correct=1,
    answer=(
        "**YuNet** (Chong 2023, OpenCV built-in):\n"
        "- Model size: **76KB** (incredible)\n"
        "- Inference: **1-5ms per image on CPU**\n"
        "- **Architecture**: light-weight CNN with depthwise separable convolutions\n"
        "- **Output**: face bboxes + 5 landmarks (eyes, nose, mouth corners)\n"
        "- **Accuracy**: 83% mAP on WIDER Face (hard subset) — lower than RetinaFace but sufficient\n\n"
        "**RetinaFace** (2019):\n"
        "- Model size: ~30MB (ResNet-50 backbone)\n"
        "- Inference: ~30ms GPU, ~200ms CPU\n"
        "- **Accuracy**: 94%+ on WIDER Face\n"
        "- **Extra**: 5 landmarks + 3D projection\n\n"
        "**Real_Time_CV context**:\n"
        "- Goal: real-time 10 layers on CPU\n"
        "- Budget per frame ~30ms (30 FPS)\n"
        "- YuNet = 1-5ms → fits\n"
        "- RetinaFace = 200ms → doesn't fit\n\n"
        "**'Far-face rescue pass'** (from README):\n"
        "- Run YuNet on full frame (detects big faces)\n"
        "- For each detected vehicle/person bbox, crop and run YuNet again (detects small faces that the full-frame pass missed)\n"
        "- Common pattern for 'small object detection' — multi-scale inference\n\n"
        "**Alternative modern**: SCRFD (2021) — between YuNet and RetinaFace in speed/accuracy.\n\n"
        "**Privacy consideration**: Running face detection on public street cameras has GDPR implications. Real_Time_CV uses Thai cameras (different jurisdiction), but in EU would need anonymization layer or public interest justification."
    ),
    project="Real_Time_CV",
    followups="מה זה FaceNet? למה הוא ל-identification ולא detection?"
))

BANK.append(Q(
    qid="CV-SG-009",
    chapter=CHAPTERS[6],
    title="MediaPipe Hand Landmarks",
    difficulty="מתקדם",
    prompt="Real_Time_CV 'Gestures' משתמש ב-MediaPipe HandLandmarker. מה זה ואיך זה שונה מ-hand detection?",
    options=[
        "YOLO hands.",
        "MediaPipe HandLandmarker: pipeline של Google. Stage 1: palm detector (SSD-like). Stage 2: 21 landmark regression network. Input: cropped palm region. Output: 21 3D coordinates (x, y, z). z = depth relative to wrist.",
        "רק bbox.",
        "classification."
    ],
    correct=1,
    answer=(
        "**MediaPipe pipeline**:\n\n"
        "**Stage 1 — Palm Detector**:\n"
        "- SSD-like single-stage detector\n"
        "- Detects palms (not full hands) — easier to detect than hands at various orientations\n"
        "- Very lightweight model\n\n"
        "**Stage 2 — Hand Landmark Model**:\n"
        "- Input: cropped palm region (224×224)\n"
        "- Output: 21 landmarks × 3 coords (x, y, z)\n"
        "  - 0: wrist\n"
        "  - 1-4: thumb (base to tip)\n"
        "  - 5-8: index\n"
        "  - 9-12: middle\n"
        "  - 13-16: ring\n"
        "  - 17-20: pinky\n"
        "- z: depth relative to wrist (heuristic, not accurate depth)\n\n"
        "**Gesture recognition** (Real_Time_CV Layer 'Gestures'):\n"
        "- **Open palm**: all finger tips (4,8,12,16,20) far from wrist (0)\n"
        "- **Fist**: all finger tips close to wrist\n"
        "- **Pointing**: index tip (8) extended, others bent\n"
        "- **Direction of pointing**: vector from MCP joint (5) to tip (8)\n\n"
        "**Advantage over YOLO + classifier**:\n"
        "- **Structured output**: landmarks give geometry directly\n"
        "- **Robust to variations**: Same 'open palm' gesture at different sizes/angles → same landmark topology\n"
        "- **No gesture training data needed**: gestures are heuristic rules on landmarks\n\n"
        "**Challenges**:\n"
        "- **Occluded fingers**: if thumb is behind palm, landmark 4 may hallucinate\n"
        "- **Distance**: Works well at 1-5m. Far hands (>5m) → palm detector misses\n\n"
        "**Real_Time_CV integration**: Runs per person detection (from YOLO person bbox), crop → MediaPipe. Not on full frame (too slow).\n\n"
        "**Alternative**: openpose's hand model, or YOLOv8-pose 21-keypoint fine-tune."
    ),
    project="Real_Time_CV",
    followups="איך תזהה ASL signs (sign language)? האם landmarks מספיקים?"
))

BANK.append(Q(
    qid="CV-SG-010",
    chapter=CHAPTERS[6],
    title="Cubemap unwrap — panoramas ב-Beirut",
    difficulty="מתקדם",
    prompt="Beirut READMEה: 'panoramas are cubemap-unwrapped into 4 perspective views'. למה ואיך?",
    options=[
        "בלי סיבה.",
        "CLIP (וmost CV models) מאומן על perspective images (rectilinear). panorama (equirectangular) מעוותת — לא מעבדת נכון. הcubemap מחליק את הpanorama ל-6 פאות קיוב; 4 לאלים (צפון, דרום, מזרח, מערב) מתאימים לperspective views טבעיים. Top/Bottom נזרקים — בשמים/קרקע רוב הפעמים.",
        "רק בעיה של גודל.",
        "אין קשר."
    ],
    correct=1,
    answer=(
        "**הבעיה עם equirectangular panoramas**:\n"
        "- Resolution: 360° × 180° → 2:1 aspect ratio\n"
        "- **Distortion**: קרוב לקטבים (שמים/קרקע) → הכל נמתח. קרוב לקו המשווה → תקין.\n"
        "- CLIP/ResNet/YOLO לא ראו כזה בhyper. הם יטעו.\n\n"
        "**Cubemap projection**:\n"
        "- הsphere (הpanorama) projected על 6 פאות של קובייה.\n"
        "- כל פאה: perspective image 90° FoV.\n"
        "- +X = מזרח (right), -X = מערב (left)\n"
        "- +Y = למעלה, -Y = למטה\n"
        "- +Z = צפון, -Z = דרום\n\n"
        "**מה Beirut עשה**:\n"
        "- לקחת 4 side faces (לא top/bottom, כי שם רק sky/road).\n"
        "- כל פאה 512×512 perspective image.\n"
        "- CLIP רץ על כל אחד, מחבר embeddings (mean pooling או concatenate).\n"
        "- התוצאה: embedding שמכסה את כל הpanorama אבל מ-perspective plausible ל-CLIP.\n\n"
        "**Code approach** (conceptual):\n"
        "```python\n"
        "from py360convert import e2c\n"
        "cubemap = e2c(equirectangular_image, face_w=512)\n"
        "# cubemap shape: (H*3, W*4, 3)\n"
        "# 4 side faces are: cubemap[H:2H, 0:W], cubemap[H:2H, W:2W], etc.\n"
        "```\n\n"
        "**Trade-off vs full equirectangular**:\n"
        "- **Pros**: CLIP gives real semantic embeddings\n"
        "- **Cons**: 4x inference time (4 faces instead of 1 image). Some overlap between faces (but pooling handles it).\n\n"
        "**Alternative**: 'random crop' של perspective patches מתוך panorama. יותר פשוט אבל פחות מכסה."
    ),
    project="Beirut",
    followups="מה זה Mercator projection? מתי הוא עדיף על cubemap?"
))


# ==========================================================================
# Chapter 8: System Design & Production (10 questions)
# ==========================================================================

BANK.append(Q(
    qid="CV-SD-001",
    chapter=CHAPTERS[7],
    title="Model serving architecture — RoadGuard",
    difficulty="מתקדם",
    prompt="RoadGuard = citizen webapp + FastAPI + agent layer. מה הheavy decisions הarchitectural?",
    options=[
        "Monolith.",
        "(1) YOLO inference בdefault browser (onnxruntime-web) — decentralizes compute, saves server GPU. (2) Agent layer server-side (privacy: אין PII לסטור בserver). (3) LangGraph סובב LLM calls לדיסציפון — retry, fallbacks, guardrails. (4) SQLite (not PostgreSQL) — pragmatic בscale קטן, backup פשוט.",
        "רק PyTorch Serve.",
        "All server-side."
    ],
    correct=1,
    answer=(
        "**Decisions**:\n\n"
        "1. **YOLO in browser** (onnxruntime-web):\n"
        "   - ✓ Zero GPU cost\n"
        "   - ✓ Privacy: photo never leaves device until verified\n"
        "   - ✓ Offline-capable (PWA)\n"
        "   - ✗ Model limited to ~12MB (yolov8n), bandwidth constraint\n"
        "   - ✗ Slow on old phones\n\n"
        "2. **Agent layer server-side** (FastAPI):\n"
        "   - ✓ LLM tokens stay on server (API keys)\n"
        "   - ✓ RAG index centralized (ChromaDB)\n"
        "   - ✓ Audit logging\n"
        "   - ✗ Network latency per decision\n\n"
        "3. **LangGraph** (not bare LangChain):\n"
        "   - ✓ Explicit state machine: supervisor → signal_extractor → profile_builder → rag_retriever → decision\n"
        "   - ✓ Retry/fallback per node\n"
        "   - ✓ State serializable — resumable if crash\n"
        "   - ✓ Human-in-loop: approval gate as LangGraph node\n\n"
        "4. **SQLite** (not PostgreSQL):\n"
        "   - ✓ Single-file, backup = cp\n"
        "   - ✓ Zero-config\n"
        "   - ✓ 10K reports/day easily handled\n"
        "   - ✗ No concurrent writes (WAL mode helps)\n"
        "   - ✗ Would switch to PG at 100K+/day\n\n"
        "5. **ChromaDB for RAG**:\n"
        "   - In-process vector store\n"
        "   - 15 seed passages → grows with project\n"
        "   - Alternative: pgvector (if PG already there), Pinecone (cloud)\n\n"
        "**הScale**: Oracle A1.Flex free tier (4 OCPU, 24GB RAM). Handles 1000s of citizens. NOT planned for nationwide."
    ),
    project="RoadGuard",
    followups="מה זה WAL mode ב-SQLite? כיצד לענות לתשאלות concurrent?"
))

BANK.append(Q(
    qid="CV-SD-002",
    chapter=CHAPTERS[7],
    title="Async vs Sync endpoints",
    difficulty="מתקדם",
    prompt="RoadGuard API מציע 3 hazard submission modes: sync, async, live. מתי כל אחד?",
    options=[
        "שווים.",
        "Sync: small/fast verdict (known image, obvious class). Async: complex pipeline (agent + RAG + LLM = several seconds), client polls. Live: long-lived connection (SSE/WebSocket) שחוזה events per agent step — UX טוב ל'agent flow page'.",
        "רק sync.",
        "רק async."
    ],
    correct=1,
    answer=(
        "**Sync endpoint** (`POST /hazard`):\n"
        "- Client waits for response (blocking HTTP request).\n"
        "- **Use case**: Known image (catalogue hit) — verdict in <500ms.\n"
        "- **Pros**: Simple. Client code straightforward.\n"
        "- **Cons**: HTTP timeout if pipeline slow. Connection tied up.\n\n"
        "**Async endpoint** (`POST /hazard/async` + `GET /hazard/{id}/status`):\n"
        "- Client submits → gets report_id.\n"
        "- Background task runs agent pipeline.\n"
        "- Client polls `GET /hazard/{id}/status` every 1-2s.\n"
        "- **Use case**: Full agent pipeline (supervisor → signal_extractor → ... → decision = 5-15 seconds).\n"
        "- **Pros**: HTTP-friendly, client can disconnect/reconnect.\n"
        "- **Cons**: Polling overhead, no progress details.\n\n"
        "**Live endpoint** (`POST /hazard/live` + SSE or WebSocket):\n"
        "- Connection stays open.\n"
        "- Server streams events as pipeline progresses:\n"
        "  - `{event: agent_start, agent: signal_extractor}`\n"
        "  - `{event: agent_done, agent: signal_extractor, latency_ms: 230}`\n"
        "  - `{event: verdict, verdict: urgent}`\n"
        "- **Use case**: Agent flow page (UX with per-step progress bar).\n"
        "- **Pros**: Real-time UX. Very clear feedback.\n"
        "- **Cons**: Connection management complex. Needs WebSocket infrastructure.\n\n"
        "**הChoice בRoadGuard**:\n"
        "- **Mobile webapp (citizen)**: async. Simple, retry-safe.\n"
        "- **Admin dashboard (operator)**: live (SSE). Show live trace terminal.\n"
        "- **Known image fast path**: sync (verdict immediate).\n\n"
        "**Implementation**:\n"
        "- FastAPI supports all 3 natively.\n"
        "- `BackgroundTasks` for async.\n"
        "- `StreamingResponse` for SSE."
    ),
    project="RoadGuard",
    followups="מה זה SSE (Server-Sent Events)? מתי עדיף על WebSocket?"
))

BANK.append(Q(
    qid="CV-SD-003",
    chapter=CHAPTERS[7],
    title="Monitoring CV models in production",
    difficulty="מתקדם",
    prompt="איך לעקוב אחרי YOLO בproduction (Turkey Business על 4 cameras 24/7)? מה metrics?",
    options=[
        "רק server logs.",
        "(1) Technical: latency per inference, memory, CPU util, queue depth. (2) Input: stream availability (up/down), camera health (miss rate). (3) Output: detections per sample (anomaly on sudden drop = camera broken or model broken). (4) Distribution drift: mean confidence per class — שינוי = data drift.",
        "MSE only.",
        "אין הערכה."
    ],
    correct=1,
    answer=(
        "**הMetrics 4 רמות**:\n\n"
        "**1. Technical (system health)**:\n"
        "- CPU/memory utilization (Prometheus + node_exporter)\n"
        "- Inference latency (p50, p95, p99)\n"
        "- Queue depth (if using async workers)\n"
        "- Disk usage (model weights, temp files)\n\n"
        "**2. Input health**:\n"
        "- Stream availability: % of samples where `cap.isOpened() == True`\n"
        "- Frame rate: how many frames/sec we actually read (vs claimed by stream)\n"
        "- Camera health: `miss_count` per camera (Turkey Business tracks this → rest after 3 misses)\n"
        "- Image quality: brightness mean (detects night/broken camera), blur score (Laplacian variance)\n\n"
        "**3. Output health**:\n"
        "- Detections per sample (histogram over time)\n"
        "- **Anomaly**: sudden drop to 0 = model broken, camera feed black, or genuine empty\n"
        "- **Class distribution**: % person vs vehicle over time. Drift = scene change or data drift.\n"
        "- Mean confidence per class: decline over weeks = distribution shift\n\n"
        "**4. Business (if relevant)**:\n"
        "- For Turkey Business: Daily activity index, returning visitor rate, anomaly count\n"
        "- For RoadGuard: verdicts/day, approval rate, time-to-verdict\n\n"
        "**Tooling**:\n"
        "- **Logs**: structured JSON → Loki/Cloud Logging\n"
        "- **Metrics**: Prometheus + Grafana dashboards\n"
        "- **Alerts**: PagerDuty/Slack on anomalies (stream down > 5 min, inference latency > 1s)\n"
        "- **Traces**: OpenTelemetry for per-request flow\n\n"
        "**Turkey Business dashboard** kinda does this already — 'counts from 38s ago' badge goes red when collector not keeping up. User-visible monitoring."
    ),
    project="Turkey Business, RoadGuard, Real_Time_CV",
    gotchas="Latency p99 ≠ p50. p50 OK, p99 30s = many users experiencing timeouts."
))

BANK.append(Q(
    qid="CV-SD-004",
    chapter=CHAPTERS[7],
    title="Model versioning and rollback",
    difficulty="מתקדם",
    prompt="איך לנהל גרסאות של YOLO weights בproduction? מה שיקולים?",
    options=[
        "אחד תמיד.",
        "Semantic versioning (v1.0.0). Store in object storage (GCS/S3/HuggingFace Hub) עם metadata (training data, metrics). Deploy via config pointer (not baked into image). A/B test new version on 10% traffic. Rollback = change pointer, no redeploy.",
        "רק last.pt.",
        "Force update."
    ],
    correct=1,
    answer=(
        "**Best practices**:\n\n"
        "**1. Semantic versioning**:\n"
        "- **MAJOR**: Breaking changes (new classes added/removed)\n"
        "- **MINOR**: New features (new post-processing, new size)\n"
        "- **PATCH**: Bug fixes (retrain with fixed labels)\n"
        "- Example: `yolov8s_turkey_v2.1.3.pt`\n\n"
        "**2. Artifact storage**:\n"
        "- HuggingFace Hub (versioned, free for public)\n"
        "- S3/GCS with versioning enabled\n"
        "- **Metadata sidecar** (v2.1.3.json):\n"
        "  - training_data: \"COCO 2017 + turkey_street_5k\"\n"
        "  - metrics: mAP=0.52, AP_small=0.28\n"
        "  - git_sha: \"abc123\"\n"
        "  - trained_on: \"2026-11-15\"\n\n"
        "**3. Deploy via config (not baked)**:\n"
        "- Container image contains code only\n"
        "- On startup: download model from `env MODEL_URL`\n"
        "- Rollback: update `MODEL_URL`, restart (no image rebuild)\n\n"
        "**4. Progressive rollout**:\n"
        "- 10% traffic → new model (canary)\n"
        "- Compare metrics 24h (mAP drop? latency change?)\n"
        "- If healthy → 50% → 100%\n"
        "- If broken → rollback instantly\n\n"
        "**5. Model registry** (advanced):\n"
        "- MLflow, Weights & Biases, DVC\n"
        "- Track: experiments, hyperparams, datasets, lineage\n\n"
        "**הפרויקטים שלך**:\n"
        "- **Turkey Business**: YOLOv8s standard, never retrained. Ultralytics hub = version source of truth.\n"
        "- **RoadGuard**: Custom trained yolov8n on RDD2022. Stored in `weights/` (committed to repo — fast for simplicity, OK for <20MB).\n"
        "- **Real_Time_CV**: Many models (YOLO26, YOLOv8-pose, YuNet, etc.). README says 'weights download themselves on first run' — lazy-loaded from hub."
    ),
    project="All",
    followups="מה זה champion-challenger pattern? איך לעשות אותו בCV?"
))

BANK.append(Q(
    qid="CV-SD-005",
    chapter=CHAPTERS[7],
    title="Cost optimization — GCP e2-micro",
    difficulty="מתקדם",
    prompt="Turkey Business רץ free tier e2-micro (2 vCPU, 1GB RAM). איך תתחברהFT?",
    options=[
        "מזל.",
        "(1) Sample-based sampling (40s) — מינימום inference load. (2) YOLOv8s (not bigger) — fits in 1GB RAM. (3) No GPU — CPU enough at this frequency. (4) Firestore free tier (1GB storage, 50K reads/day) — avoid Postgres. (5) Static HTML dashboard — no web server required.",
        "רק שימוש בcache.",
        "אין סיבה."
    ],
    correct=1,
    answer=(
        "**Cost breakdown ($0/month target)**:\n\n"
        "**1. Compute** (VM):\n"
        "- GCP Always Free: 1 × e2-micro (us-central1/us-east1/us-west1), 2vCPU, 1GB RAM\n"
        "- **YOLOv8s footprint**: ~350MB RAM loaded\n"
        "- **Headroom**: 650MB for OS, Python, OpenCV, network buffers\n"
        "- **Sample rate**: every 40s = ~0.5 vCPU sustained utilization\n\n"
        "**2. Storage**:\n"
        "- **Firestore free tier**: 1GB data, 50K reads/day, 20K writes/day\n"
        "- **TTL 24h**: keeps DB under 10MB always\n"
        "- **Writes: 8,640/day** — well under 20K\n"
        "- **Reads**: clients via onSnapshot. 100 active users × 200 reads/hour = 480K/day — OVER. But Firestore counts by document, onSnapshot is one long-lived subscription → counted differently\n\n"
        "**3. Egress**:\n"
        "- **GCP free**: 1GB/month egress to internet\n"
        "- **Dashboard**: HTML ~50KB, loaded once per user\n"
        "- **Firestore snapshots**: <1KB each, 100 users × 1K updates = 100MB/month. OK.\n\n"
        "**4. Snapshot storage** (Firebase Storage):\n"
        "- **Free tier**: 5GB\n"
        "- **Lifecycle**: 24h → <500MB active\n\n"
        "**Trade-offs made**:\n"
        "- Cannot do real-time continuous tracking (would need GPU = $$$)\n"
        "- Cannot do large model (ViT-L too big for 1GB)\n"
        "- Cannot serve static files from same VM (low bandwidth)\n\n"
        "**Key insight**: **Architecture decisions flow from cost constraints**. Sample-based + static + Firebase + YOLOv8s = free tier fits."
    ),
    project="Turkey Business",
    followups="מה זה Cloud Run ולמה לא בחרת בו?"
))

BANK.append(Q(
    qid="CV-SD-006",
    chapter=CHAPTERS[7],
    title="LangGraph — why not bare LangChain",
    difficulty="מתקדם",
    prompt="RoadGuard agent layer משתמש ב-LangGraph. למה לא LangChain chain פשוט?",
    options=[
        "LangGraph חדש.",
        "LangChain chains = linear. LangGraph = state machine (explicit states, conditional edges). For RoadGuard: supervisor decides which agent to run next, retries, human-in-loop (approval gate). StateGraph מייצג את זה naturally. Also: state persistence → resume after crash.",
        "אין הבדל.",
        "LangChain בעצם ב-JS."
    ],
    correct=1,
    answer=(
        "**LangChain bare**:\n"
        "- `chain1 | chain2 | chain3` — linear pipeline\n"
        "- No conditional logic (which chain next?)\n"
        "- No state machine (can't go back)\n"
        "- No human-in-loop as first-class\n\n"
        "**LangGraph** (part of LangChain family, 2024):\n"
        "- **StateGraph**: nodes are functions operating on a shared State (TypedDict)\n"
        "- **Edges**: conditional — next node determined by state or function\n"
        "- **Checkpointing**: state serialized after each node → resume on crash\n"
        "- **Human-in-loop**: pause node, wait for input, continue\n\n"
        "**RoadGuard flow**:\n"
        "```\n"
        "START → supervisor → signal_extractor → profile_builder →\n"
        "  rag_retriever → Decision → (conditional)\n"
        "    if verdict in ['urgent', 'human_review']:\n"
        "      → approval_gate (waits for human)\n"
        "      → (after approval) → final_verdict\n"
        "    else:\n"
        "      → final_verdict → END\n"
        "```\n\n"
        "**Code shape**:\n"
        "```python\n"
        "from langgraph.graph import StateGraph\n\n"
        "class State(TypedDict):\n"
        "    photo: bytes\n"
        "    detections: list\n"
        "    profile: dict\n"
        "    rag_passages: list\n"
        "    verdict: str\n\n"
        "graph = StateGraph(State)\n"
        "graph.add_node(\"signal_extractor\", signal_extractor_fn)\n"
        "graph.add_node(\"profile_builder\", profile_builder_fn)\n"
        "# ...\n"
        "graph.add_conditional_edges(\n"
        "    \"decision\",\n"
        "    lambda s: \"approval_gate\" if s[\"verdict\"] in [\"urgent\"] else \"final_verdict\"\n"
        ")\n"
        "app = graph.compile(checkpointer=sqlite_saver)\n"
        "```\n\n"
        "**RoadGuard specific features exploited**:\n"
        "- **Evidence pause**: agent can pause, ask citizen for another photo, wait\n"
        "- **Resume on crash**: checkpoint in SQLite, survives restarts\n"
        "- **Trace**: per-node latency and LLM token count for debugging"
    ),
    project="RoadGuard",
    followups="איך Graph של LangGraph שונה מ-StateGraph של xState (JS)?"
))

BANK.append(Q(
    qid="CV-SD-007",
    chapter=CHAPTERS[7],
    title="Idempotency — RoadGuard submission",
    difficulty="מתקדם",
    prompt="איך לטפל בretry של citizen submission ב-RoadGuard (בglobe flaky)?",
    options=[
        "שום דבר מיוחד.",
        "Idempotency key: client מייצר UUID per submission (מראש). Server: אם כבר ראיתי את ה-UUID → return cached result. Storage: SQLite table (idempotency_keys, created_at, result). TTL 24h. אחרת: retry יוצר duplicate reports.",
        "רק database unique.",
        "אי אפשר."
    ],
    correct=1,
    answer=(
        "**הבעיה**:\n"
        "Citizen submits hazard photo. Network glitch. Client doesn't receive response. Client retries. Now:\n"
        "- Without idempotency: 2 reports, 2 verdicts, 2 approval tickets.\n"
        "- With idempotency: 1 report, single result.\n\n"
        "**Implementation**:\n\n"
        "**1. Client-generated UUID**:\n"
        "```javascript\n"
        "const idempotencyKey = crypto.randomUUID();\n"
        "// Send with request header: Idempotency-Key: <uuid>\n"
        "fetch('/hazard', {headers: {'Idempotency-Key': idempotencyKey}, ...});\n"
        "```\n\n"
        "**2. Server check**:\n"
        "```python\n"
        "@app.post('/hazard')\n"
        "async def submit(request, x_idempotency_key: str = Header()):\n"
        "    cached = db.execute(\"SELECT result FROM idempotency_keys WHERE key = ?\", [x_idempotency_key]).fetchone()\n"
        "    if cached:\n"
        "        return json.loads(cached[0])  # Return original result\n"
        "    \n"
        "    result = process_hazard(request)\n"
        "    db.execute(\"INSERT INTO idempotency_keys VALUES (?, ?, ?)\",\n"
        "               [x_idempotency_key, json.dumps(result), datetime.utcnow()])\n"
        "    return result\n"
        "```\n\n"
        "**3. TTL cleanup**: Scheduled job deletes keys older than 24h.\n\n"
        "**Edge cases**:\n"
        "- **Same key, different payload**: probably client bug. Reject with 409 Conflict.\n"
        "- **Concurrent requests with same key**: use DB row lock (SELECT FOR UPDATE).\n"
        "- **Key collision**: UUID v4 has 2^122 space — collision ~zero.\n\n"
        "**RoadGuard context**:\n"
        "- Citizens on mobile networks → flaky → retries common.\n"
        "- The 'no more evidence since 2026-11-06' trick — once citizen sends photo, idempotency ensures no duplicates if they tap 'submit' twice.\n\n"
        "**Turkey Business**: Not relevant (no user input — stream ingest only).\n\n"
        "**Standard protocols**:\n"
        "- Stripe API uses `Idempotency-Key` header since 2015 (popularized the pattern).\n"
        "- AWS APIs use it extensively."
    ),
    project="RoadGuard",
    followups="איך מניעת double-charge ב-payment APIs? מה ה-PCI-DSS דורש?"
))

BANK.append(Q(
    qid="CV-SD-008",
    chapter=CHAPTERS[7],
    title="Model drift — how to detect",
    difficulty="מתקדם",
    prompt="איך לדעת שYOLO בperiod הראשון על Turkey Business עובד פחות טוב בחודש השישי?",
    options=[
        "nope.",
        "(1) Prediction distribution monitoring: mean confidence per class over time. Drift signal = decrease. (2) Input distribution: brightness histograms, object size distribution. Drift = camera aging, seasonal change. (3) Periodic labeled eval: every month, manually label 100 random detections → precision@1.",
        "רק בדיקת accuracy.",
        "רק log files."
    ],
    correct=1,
    answer=(
        "**הDrift types**:\n\n"
        "1. **Data drift**: input distribution changes. Camera's exposure shifts, weather patterns change, scene evolves (new buildings).\n"
        "2. **Concept drift**: mapping from input to label changes. E.g., a scooter vs bicycle distinction becomes ambiguous (new vehicle types).\n"
        "3. **Label drift**: ground truth distribution shifts (fewer people post-COVID).\n\n"
        "**Detection methods**:\n\n"
        "**1. Input monitoring**:\n"
        "- **Pixel statistics**: brightness mean, variance, entropy. Track over time. Sudden shift = camera event (auto-exposure change, new cable, dirty lens).\n"
        "- **Histogram comparison**: KL divergence between this week's RGB histogram vs reference.\n\n"
        "**2. Prediction monitoring** (no labels needed):\n"
        "- **Mean confidence per class**: If persons usually detected at mean conf 0.8, dropping to 0.6 = something wrong.\n"
        "- **Detection count**: 4am should have ~0 detections. 4pm rush hour ~20. If 4pm drops to 5 consistently = model broken or camera broken.\n"
        "- **Class distribution**: persons usually 70%, vehicles 30%. Shifting to 90% vehicles = scene shift or model selecting weirdly.\n\n"
        "**3. Labeled eval** (the gold standard):\n"
        "- Monthly: manually label 100 random detections (precision@1).\n"
        "- Monthly: manually review 20 random frames for missed objects (recall estimate).\n"
        "- Very expensive but essential.\n\n"
        "**4. Sub-problem: re-ID drift** (Turkey Business):\n"
        "- OSNet trained on Market1501 (pedestrians).\n"
        "- If cameras start catching mostly cyclists, OSNet less reliable.\n"
        "- Monitor: cosine similarity distribution within-match vs cross-match. If overlap increases → re-ID breaking.\n\n"
        "**What to do when drift detected**:\n"
        "1. Root cause (camera, model, scene)\n"
        "2. If model: retrain/fine-tune on recent data\n"
        "3. If camera: fix/replace\n"
        "4. If scene: update expectations, maybe OK\n\n"
        "**RoadGuard specific**: Monthly agent_eval.py runs 100 labeled scenarios — drift detector for the whole pipeline."
    ),
    project="Turkey Business, RoadGuard",
    followups="מה זה Population Stability Index (PSI)? איך הוא quantifies drift?"
))

BANK.append(Q(
    qid="CV-SD-009",
    chapter=CHAPTERS[7],
    title="Ethics & privacy — street cameras",
    difficulty="מתקדם",
    prompt="איזה שיקולים אתיים/משפטיים relevant לTurkey Business (צילום אנשים ברחוב)?",
    options=[
        "אף אחד.",
        "(1) GDPR if EU citizens visible (נאמר: legitimate interest), (2) Turkey's KVKK data protection, (3) Don't store personal data — only aggregate counts (no face recognition, no IDs). (4) Re-ID signatures are embeddings, לא identifiable. (5) 24h TTL prevents long-term profiling. (6) Public cameras (not private) have different legal standing.",
        "רק GDPR.",
        "אין חוקים."
    ],
    correct=1,
    answer=(
        "**Legal frameworks**:\n\n"
        "**GDPR (EU)**: Applicable if:\n"
        "- EU data subjects visible (tourists in Turkey = maybe)\n"
        "- Data processed in EU\n"
        "- **Legal basis required**: consent (impossible), legitimate interest (possible with balancing test), public task.\n\n"
        "**KVKK (Turkey)**: Similar to GDPR, explicit consent rules.\n\n"
        "**Key protections in Turkey Business architecture**:\n\n"
        "1. **No face recognition**: only counts, not identities\n"
        "2. **Re-ID signatures are vectors** (OSNet embeddings). Theoretically可以 reverse-engineer face → embedding → but adversarially hard, and they're not stored > 24h\n"
        "3. **24h TTL on all data** (Firestore + Storage): no long-term profiling\n"
        "4. **Public cameras only**: IBB Istanbul municipality cameras are public domain. YouTube Live cameras are publicly broadcasted.\n"
        "5. **Aggregate metrics only**: dashboard shows counts, not individuals.\n\n"
        "**Things we DON'T do (important)**:\n"
        "- Face recognition (would require explicit consent)\n"
        "- License plate OCR (would be PII — Real_Time_CV does this, different ethics context)\n"
        "- Cross-reference with other datasets (no 'who lives where')\n"
        "- Long-term storage (no surveillance state)\n\n"
        "**Disclosure requirements**:\n"
        "- If deployed commercially, README and dashboard should explicitly disclose: what's collected, retention, no personal data.\n"
        "- The 'model view' on dashboard showing boxed people — might be an ethics concern if identifiable. Mitigation: publish only aggregated stats; show 'model view' only to internal operators.\n\n"
        "**Real_Time_CV extra considerations**:\n"
        "- **License plate OCR**: PII in most jurisdictions. Storage/display requires justification. README implies 'the system never invents one' — good practice, but storage policy should be explicit.\n"
        "- **Face detection**: Real_Time_CV detects but doesn't recognize. Still, face crops are quasi-identifying.\n\n"
        "**RoadGuard**:\n"
        "- **Citizen data**: email, password hash → standard PII → JWT auth, password hashing, secure storage.\n"
        "- **Photos of damage**: typically no people in frame. If present, should be blurred before archival.\n\n"
        "**Recommendation for your CV interview**: mention that you considered these. Employers value awareness of privacy, especially in EU/Israel regulatory environment."
    ),
    project="All",
    followups="מה זה Privacy-Preserving ML? מה זה Differential Privacy וכיצד relevant?"
))

BANK.append(Q(
    qid="CV-SD-010",
    chapter=CHAPTERS[7],
    title="איך ראיון אנליסט CV נראה — הsummary",
    difficulty="בסיסי",
    prompt="איזה נושאים מכסים ראיון טכני ל-CV engineer/analyst, לפי 4 הפרויקטים שלך?",
    options=[
        "YOLO בלבד.",
        "רב-שלבי: (1) CV Fundamentals — IoU, NMS, mAP, backbones. (2) Deep Learning — loss functions, optimizers, drift, transfer learning. (3) System Design — serving, scaling, cost. (4) Project deep dive — הפרויקטים שלך הם לב הראיון, וישאלו 'למה כאן YOLOv8s ולא v8n', 'למה HLS ולא RTSP', 'איך מדדת את הmodel drift'. (5) ML Ethics — privacy.",
        "רק PyTorch.",
        "רק SQL."
    ],
    correct=1,
    answer=(
        "**הראיון הטיפוסי (45-60 דקות)**:\n\n"
        "**1. Icebreaker & background** (5 min):\n"
        "- \"Tell me about your background in CV\"\n"
        "- \"What project are you most proud of and why?\"\n\n"
        "**2. CV Fundamentals** (10 min):\n"
        "- \"Explain mAP@0.5 vs mAP@0.5:0.95\"\n"
        "- \"What is NMS and what's an alternative?\"\n"
        "- \"When would you use semantic vs instance segmentation?\"\n\n"
        "**3. Deep Dive into a Project** (15 min):\n"
        "- Usually they'll pick the project that looks most impressive (likely Real_Time_CV — 10 layers שיכולות להראות width)\n"
        "- \"Walk me through the architecture\"\n"
        "- \"What was the hardest technical challenge?\"\n"
        "- \"If we gave you 3 more months, what would you improve?\"\n\n"
        "**4. System Design** (10 min):\n"
        "- \"Design a system to count people in 100 retail stores real-time\"\n"
        "- \"How would you deploy YOLOv8 in a bandwidth-constrained environment?\"\n"
        "- \"How would you detect model drift?\"\n\n"
        "**5. Code / Whiteboard** (10-15 min):\n"
        "- Implement IoU function from scratch\n"
        "- Write NMS pseudo-code\n"
        "- Optimize a slow inference pipeline\n\n"
        "**6. Ethics / Judgement** (5 min):\n"
        "- \"Citizens object to your face detection. What do you do?\"\n"
        "- \"Regulator asks for model explainability. What's your approach?\"\n\n"
        "**Red flags interviewers look for**:\n"
        "- Not knowing your own project deeply (can't explain why choice X)\n"
        "- Overclaiming accuracy (mAP 99.9% on production = suspicious)\n"
        "- Ignoring privacy/ethics\n"
        "- No monitoring/evaluation strategy\n\n"
        "**Strong signals**:\n"
        "- 'I chose X because of [tradeoff], knowing the cost was Y'\n"
        "- 'We measured metric M weekly and alert at threshold T'\n"
        "- 'If I did it again I'd ... because ...'\n\n"
        "**הפרויקטים שלך הם הכוח**:\n"
        "- **Turkey Business**: Production system, cost-conscious, long-running. שאלות על scale/ops.\n"
        "- **RoadGuard**: Agent-based, modern LLM+CV combo, ethical AI. שאלות על decision-making architecture.\n"
        "- **Real_Time_CV**: Breadth — 10 layers, multi-modal. שאלות על integration.\n"
        "- **Beirut**: Research-flavored, statistical rigor (5-fold GroupKFold). שאלות על evaluation methodology.\n\n"
        "**הצעה**: התכונן ל-2 דקות pitch לכל פרויקט, ול-5 דקות deep dive."
    ),
    project="All",
    followups="מה שאלות שאתה רוצה לשאול את המראיין בסוף?"
))
