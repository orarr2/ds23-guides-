"""CV interview question bank (Hebrew). 80 curated questions.

Each question: generic CV concept as the question; project mentioned in
context/answer rather than being the subject. Option lengths varied so
correct answer cannot be inferred from length.

Projects referenced:
- Turkey Business (YOLOv8 crowd detection on HLS street cameras)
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
    answer: str
    code: str = ""
    gotchas: str = ""
    followups: str = ""
    project: str = ""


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
    title="YOLO v1 לעומת R-CNN",
    difficulty="בסיסי",
    prompt="מה ההבדל המהותי בין YOLO v1 ל-Fast R-CNN מבחינת pipeline?",
    options=[
        "YOLO מאומן על יותר קלאסים.",
        "R-CNN מריץ CNN נפרד על אלפי Region Proposals מה-Selective Search; YOLO פורס את התמונה לגריד ומנבא bboxes + classes ב-forward pass יחיד.",
        "YOLO אינו משתמש ב-convolutions.",
        "שניהם בעלי pipeline זהה, רק YOLO מהיר יותר."
    ],
    correct=1,
    answer=(
        "YOLO הפך את ה-detection ל-regression problem על גריד: התמונה נחלקת ל-S×S תאים, "
        "כל תא מנבא B boxes וclass probabilities ברשת אחת. "
        "R-CNN דורש: Selective Search → CNN על כל region (אלפי פעמים) → SVM classifier → bbox regression. "
        "לכן YOLO ~45 FPS מול <1 FPS. המחיר: YOLO v1 היה חלש בחפצים קטנים וקרובים."
    ),
    gotchas="YOLO v1 לא היה הכי מדויק — Fast R-CNN היה עדיף ב-mAP. המהפכה הייתה ב-FPS.",
    followups="מתי בכל זאת תעדיף Faster R-CNN על YOLO?"
))

BANK.append(Q(
    qid="CV-YL-002",
    chapter=CHAPTERS[0],
    title="Anchor-based vs Anchor-free",
    difficulty="בינוני",
    prompt="מהו ההבדל הפונקציונלי המרכזי בין anchor-based ל-anchor-free detectors?",
    options=[
        "Anchor-free דורש יותר GPU memory.",
        "Anchor-based משתמש ב-priors לגדלי bbox וחוזה offsets עליהם; anchor-free חוזה center+size ישירות לכל נקודה ב-feature map.",
        "Anchor-based צופה זווית של כל bbox.",
        "הם זהים, שמות שיווקיים."
    ],
    correct=1,
    answer=(
        "**Anchor-based** (YOLOv5/v8): 3 anchors לכל scale, כל אחד חוזה tx,ty,tw,th כ-offset. "
        "יתרון: priors טובים למקרים נפוצים, convergence מהיר. חסרון: צריך להתאים anchors לדאטה.\n\n"
        "**Anchor-free** (YOLOX, YOLO26): כל נקודה ב-feature map היא מועמדת, חוזה (cx,cy,w,h) ישירות. "
        "יתרון: פחות hyperparameters, טוב לגדלי חפצים מגוונים.\n\n"
        "**בפרויקט Real_Time_CV_Object_Tracking_YOLO26**: YOLO26-X הוא anchor-free — "
        "עבד טוב על צפיפויות שונות של רחוב תאילנד בלי לחשב autoanchor."
    ),
    project="Real_Time_CV_Object_Tracking_YOLO26",
    gotchas="Anchor-free עדיין צריך assignment בזמן אימון — לרוב SimOTA או TAL.",
    followups="איך TAL (Task Aligned Learner) פותר את בעיית ה-assignment?"
))

BANK.append(Q(
    qid="CV-YL-003",
    chapter=CHAPTERS[0],
    title="Backbone / Neck / Head",
    difficulty="בינוני",
    prompt="מה תפקיד ה-Neck (PANet/BiFPN) בארכיטקטורה של YOLOv8?",
    options=[
        "מסווג כל pixel.",
        "מבצע feature fusion בין רזולוציות — top-down מעביר semantics, bottom-up מעביר localization.",
        "שכבה יחידה של NMS.",
        "לרוב feature extraction, תלוי בscenario."
    ],
    correct=1,
    answer=(
        "**Backbone** (CSPDarknet): מחלץ feature maps ברזולוציות יורדות — P3 (80×80), P4 (40×40), P5 (20×20).\n\n"
        "**Neck** (PANet): מחבר feature maps בין רמות. top-down מעביר semantics מלמעלה למטה, bottom-up מעביר localization מלמטה למעלה. "
        "התוצאה: כל head מקבל גם semantics עשיר וגם localization מדויק.\n\n"
        "**Head**: 3 detection heads, אחד לכל scale. ב-YOLOv8 — decoupled (cls ו-reg הם שני subnetworks נפרדים)."
    ),
    gotchas="ב-YOLOv5 ה-head היה coupled — YOLOv8 פיצל לשיפור accuracy.",
    followups="למה דווקא 3 scales ולא 5 או 2?",
    code="# YOLOv8 — 3 detection heads\n# P3: stride 8  → חפצים קטנים\n# P4: stride 16 → חפצים בינוניים\n# P5: stride 32 → חפצים גדולים"
))

BANK.append(Q(
    qid="CV-YL-004",
    chapter=CHAPTERS[0],
    title="Decoupled head — מה היתרון",
    difficulty="מתקדם",
    prompt="מה היתרון של decoupled head (cls ו-reg בשני תתי-רשתות נפרדים) על coupled head?",
    options=[
        "חוסך זיכרון GPU.",
        "נדרש ע\"י anchor-free detectors.",
        "מנתק קונפליקט ב-gradient בין classification (רוצה invariance) ל-regression (רוצה precision פיקסלית), משפר mAP.",
        "מאפשר לאמן על פחות epochs."
    ],
    correct=2,
    answer=(
        "הרעיון הוצג ב-YOLOX (2021): classification דורש feature invariant ל-micro-shifts; "
        "bbox regression דורש precision פיקסלית. שני head זהים מתחרים על אותם features — gradient conflict.\n\n"
        "הפרדה ל-2 subnetworks נפרדים (כל אחד עם 2 conv layers) מאפשרת לכל משימה ללמוד features מותאמים. "
        "YOLOX הראה +1.1 mAP ב-COCO; YOLOv8 אימץ עם TAL."
    ),
    gotchas="Decoupled head מגדיל חישוב ב-10-15% — מחיר קל.",
    followups="מה זה TAL ואיך הוא שונה מ-SimOTA?"
))

BANK.append(Q(
    qid="CV-YL-005",
    chapter=CHAPTERS[0],
    title="בחירה בין גדלי YOLOv8",
    difficulty="בינוני",
    prompt="מהו השיקול המרכזי בבחירה בין YOLOv8n ל-YOLOv8s לפריסה ב-edge?",
    options=[
        "YOLOv8n יותר מדויק.",
        "זמן inference ו-model size: n ~3.2M params, s ~11.2M, עם הפרש של פי 2-3 ב-latency.",
        "VRAM מהווה רק חלק מהתמונה המלאה.",
        "ההבדל תלוי בגרסת ה-PyTorch שבה משתמשים פרקטי."
    ],
    correct=1,
    answer=(
        "**YOLOv8n**: 3.2M params, 8.7 GFLOPs. **YOLOv8s**: 11.2M params, 28.6 GFLOPs. "
        "פי 2 במספר הפרמטרים, +2-3 ב-mAP על COCO, פי 2-3 בזמן inference.\n\n"
        "**כלל אצבע**: browser/mobile → n. CPU server → s. GPU edge → m/l.\n\n"
        "**דוגמאות מהפרויקטים**: RoadGuard בחר n כי ה-detection רץ בדפדפן עם onnxruntime-web (חייב להיטען ב-3G). "
        "Turkey Business בחר s כי רץ על GCP e2-micro עם sample כל 40s — יש זמן ל-300ms inference."
    ),
    project="RoadGuard + Turkey Business",
    gotchas="v8m/l/x עדיפים לדיוק אבל לא מעשיים ללא GPU. ב-CPU, v8s הוא לרוב sweet spot.",
    followups="איך תזהה שעברת את נקודת ה-diminishing returns?"
))

BANK.append(Q(
    qid="CV-YL-006",
    chapter=CHAPTERS[0],
    title="NMS-free detectors",
    difficulty="מתקדם",
    prompt="מה המשמעות הטכנית של detector 'NMS-free' (כמו YOLO26)?",
    options=[
        "ה-NMS רץ על GPU.",
        "NMS הוחלף ב-soft-NMS.",
        "הראש חוזה bbox אחד-לאחד (one-to-one matching), לא נדרש NMS post-processing.",
        "NMS נשאר אבל מואץ."
    ],
    correct=2,
    answer=(
        "בדיטקטורים מסורתיים כל head חוזה bboxes חופפים סביב חפץ (one-to-many), "
        "NMS מסיר כפילויות לפי IoU threshold. חסרון: non-differentiable, תלוי hyperparameter, צוואר בקבוק.\n\n"
        "**One-to-one** (מקור ב-DETR): כל GT מקבל prediction יחיד (Hungarian assignment באימון). "
        "ה-inference מוציא set ייחודי ללא כפילויות → אין NMS, export נקי יותר ל-edge.\n\n"
        "**בפרויקט Real_Time_CV**: 10 layers על CPU לא יכולים לשאת NMS על כל frame. YOLO26 פתר את זה."
    ),
    project="Real_Time_CV_Object_Tracking_YOLO26",
    gotchas="One-to-one דורש יותר epochs להתייצב. בדאטה קטן יכולה להיות ירידה ב-mAP.",
    followups="איך Hungarian matching עובד?"
))

BANK.append(Q(
    qid="CV-YL-007",
    chapter=CHAPTERS[0],
    title="SPPF ותפקידו",
    difficulty="מתקדם",
    prompt="מה תפקיד ה-SPPF (Spatial Pyramid Pooling — Fast) בסוף ה-backbone?",
    options=[
        "מייבא משקלי pretrained.",
        "מייצר anchors.",
        "מסיר פיקסלים חריגים.",
        "מרחיב את ה-receptive field ומאחד semantic context מכמה scales."
    ],
    correct=3,
    answer=(
        "**SPP** המקורי הריץ 3 max-pools במקביל בגדלים שונים (5,9,13). "
        "**SPPF** (YOLOv5+) מריץ אותם ברצף עם אותו kernel — תוצאה מתמטית זהה, פי 2 מהיר.\n\n"
        "התפקיד: אחרי stride 32 כל פיקסל מכסה 32×32 פיקסלים מקוריים. "
        "SPPF מוסיף receptive field גדולים יותר (אפקטיבי ~160×160). "
        "קריטי לחפצים גדולים או לחפצים עם הקשר חשוב."
    ),
    gotchas="SPPF מריץ אותו kernel ברצף — לא 3 kernels שונים."
))

BANK.append(Q(
    qid="CV-YL-008",
    chapter=CHAPTERS[0],
    title="למה YOLO אינו משתמש ב-RPN",
    difficulty="בינוני",
    prompt="למה YOLO לא משתמש ב-RPN (Region Proposal Network) כמו Faster R-CNN?",
    options=[
        "YOLO מסתמך שתאי הגריד הם אזורים מועמדים טבעיים, מקריב דיוק על חפצים קטנים-צפופים תמורת latency נמוכה.",
        "YOLO מקבל RPN כקלט חיצוני.",
        "YOLO אינו מדויק מספיק בלי RPN.",
        "YOLO מייצר anchors באותה רשת."
    ],
    correct=0,
    answer=(
        "RPN מייצר ~300 proposals בטופולוגיה two-stage, ואז ROI Align על כל proposal. מדויק אבל יקר.\n\n"
        "YOLO: P3 × P4 × P5 = 8400 candidates — כיסוי טוב לרוב המקרים.\n\n"
        "היתרון: single-shot, latency נמוכה. החסרון: density problem עם חפצים קרובים+קטנים.\n\n"
        "**בפרויקט Turkey Business** נתקלנו בזה — אנשים צפופים ב-Hukumet Meydani. "
        "שימוש ב-imgsz=640 + sampling של 40s מצמצם את הבעיה."
    ),
    project="Turkey Business"
))

BANK.append(Q(
    qid="CV-YL-009",
    chapter=CHAPTERS[0],
    title="בחירת imgsz",
    difficulty="בינוני",
    prompt="איך מחליטים על imgsz בפריסה?",
    options=[
        "640 תמיד — ברירת המחדל.",
        "imgsz תלוי בגודל החפץ הקטן ביותר: ב-stride 8 כל 'תא' P3 = 8×8 pixels במקור. אם חפץ קטן יותר — מוחמץ.",
        "לפי batch size מהווה רק חלק מהתמונה המלאה.",
        "imgsz גדול תמיד עדיף."
    ],
    correct=1,
    answer=(
        "**מתמטיקה**: ב-imgsz=640, stride 8 של P3 = 80×80 feature map. כל 'פיקסל' של feature map רואה 8×8 פיקסלים במקור.\n\n"
        "**Turkey Business (640)**: אנשים בצילום רחוב 30-80 פיקסלים — מזוהים טוב. "
        "**Real_Time_CV (LPR)**: two-stage — YOLO מוצא רכב, crop, YOLO שני (plate) על ה-crop ב-imgsz 640. "
        "אם היית רוצה plates ישירות ב-full frame — imgsz=1920+ עם GPU."
    ),
    project="Turkey Business + Real_Time_CV",
    gotchas="imgsz גדול = latency גדל ריבועית (640→1280 = פי 4 זמן), VRAM פי 4.",
    followups="למה two-stage LPR ולא end-to-end?"
))

BANK.append(Q(
    qid="CV-YL-010",
    chapter=CHAPTERS[0],
    title="conf threshold — משמעות",
    difficulty="בסיסי",
    prompt="מה התפקיד של conf threshold ב-inference?",
    options=[
        "קובע את קצב הלמידה.",
        "מסנן predictions עם ביטחון נמוך מה-threshold — לא משפיע על אימון, רק על post-processing.",
        "לרוב על color thresholding, תלוי בscenario.",
        "נקבע ב-training."
    ],
    correct=1,
    answer=(
        "conf threshold הוא hyperparameter ב-inference בלבד. מסנן predictions עם conf < threshold.\n\n"
        "**ברירת מחדל Ultralytics**: 0.25-0.5. "
        "**Turkey Business** (conf=0.30): בגלל re-ID ו-anomaly gate שבהמשך, עדיף recall גבוה ו-FP שמסוננים בשלב 2. "
        "**RoadGuard** (conf גבוה 0.5-0.6): כל detection מוביל להחלטת סוכן — FP עולים במעורבות אנושית."
    ),
    project="Turkey Business + RoadGuard",
    followups="איך תקבע conf ב-production? על דאטה validation או על פידבק אמיתי?"
))


# ==========================================================================
# Chapter 2: Detection Metrics (10 questions)
# ==========================================================================

BANK.append(Q(
    qid="CV-MT-001",
    chapter=CHAPTERS[1],
    title="IoU — הגדרה",
    difficulty="בסיסי",
    prompt="מהי הנוסחה של IoU בין bbox חזוי ל-ground truth?",
    options=[
        "|B_p| / |B_g|",
        "|B_p ∩ B_g| / |B_p ∪ B_g|",
        "1 − (distance between centers)",
        "|B_p ∩ B_g| / |B_p|"
    ],
    correct=1,
    answer=(
        "IoU (Intersection over Union, Jaccard index) = שטח החפיפה / שטח האיחוד. טווח 0-1.\n\n"
        "**COCO default**: TP דורש IoU ≥ 0.5. autonomous driving לרוב 0.7+.\n\n"
        "**חישוב**:\n"
        "inter = max(0, min(x2_p,x2_g) − max(x1_p,x1_g)) × max(0, min(y2_p,y2_g) − max(y1_p,y1_g))\n"
        "union = area_p + area_g − inter\n"
        "IoU = inter / union"
    ),
    gotchas="IoU לא מעניש רחוק — שני boxes ללא חפיפה הם IoU=0 בלי קשר למרחק. לכן CIoU ב-loss.",
    followups="מה זה GIoU? למה CIoU הוא ברירת המחדל ב-YOLOv8?"
))

BANK.append(Q(
    qid="CV-MT-002",
    chapter=CHAPTERS[1],
    title="mAP — mean vs Average",
    difficulty="בינוני",
    prompt="מה מייצגות המילים 'mean' ו-'Average' במדד mAP?",
    options=[
        "mean = ממוצע של precision, Average = ממוצע של recall.",
        "שניהם אותו דבר.",
        "Average = שטח מתחת לעקומת PR של קלאס יחיד (AP לקלאס); mean = ממוצע ה-AP על פני הקלאסים.",
        "mean = על תמונות, Average = על bboxes."
    ],
    correct=2,
    answer=(
        "**AP (Average Precision)** לקלאס יחיד = השטח מתחת לעקומת P-R. מחושב ע\"י P,R בהרבה thresholds, יצירת עקומה, אינטגרל.\n\n"
        "**mAP** = ממוצע פשוט של AP על כל הקלאסים.\n\n"
        "**mAP@0.5** = AP עם IoU threshold 0.5 (מקלה). **mAP@0.5:0.95** = ממוצע של AP ב-10 IoU thresholds (מדד הרשמי של COCO).\n\n"
        "במאמרים, 'mAP' סתם = mAP@0.5:0.95."
    ),
    gotchas="COCO משתמש ב-101-point interpolation (pycocotools).",
    followups="למה mAP@0.5:0.95 קשה יותר? איזה class הכי מוריד mAP אצלך?"
))

BANK.append(Q(
    qid="CV-MT-003",
    chapter=CHAPTERS[1],
    title="Precision vs Recall",
    difficulty="בסיסי",
    prompt="מה ההגדרה של Precision ב-object detection?",
    options=[
        "TP / (TP+FP) — 'מה אחוז ה-detections שלי אמיתיים'.",
        "TP / (TP+FN) — 'מה אחוז החפצים האמיתיים תפסתי'.",
        "TP / FP.",
        "mAP."
    ],
    correct=0,
    answer=(
        "**Precision** = TP / (TP+FP) — 'כמה מה-detections שלי אמיתיים'. גבוה = לא מזהה שטויות.\n"
        "**Recall** = TP / (TP+FN) — 'כמה מהאמיתיים תפסתי'. גבוה = לא מחמיץ.\n\n"
        "**Trade-off**: conf נמוך → Recall↑ אבל גם הרבה FP → Precision↓.\n\n"
        "**איך לבחור**:\n"
        "- אבטחה/fire alerts (Real_Time_CV): Precision גבוה (FP עולה בהודעה שגויה)\n"
        "- crowd counting (Turkey Business): Recall גבוה (re-ID יסנן FP)\n"
        "- RoadGuard: מאוזן (FP מגיע לאופרטור, FN מחמיץ בור)"
    ),
    project="Real_Time_CV + Turkey Business + RoadGuard",
    gotchas="בעסק: 'Recall of 90% at Precision 95%' זה ניסוח פרקטי, לא mAP."
))

BANK.append(Q(
    qid="CV-MT-004",
    chapter=CHAPTERS[1],
    title="NMS — אלגוריתם",
    difficulty="בינוני",
    prompt="מהו השלב הראשון ב-NMS (Non-Max Suppression) הקלאסי?",
    options=[
        "מחיקה של כל הboxes עם conf<threshold.",
        "מיון boxes לפי confidence יורד.",
        "חישוב IoU בין כל הזוגות.",
        "בחירה אקראית של box."
    ],
    correct=1,
    answer=(
        "**אלגוריתם NMS**:\n"
        "1. מיון boxes לפי conf יורד.\n"
        "2. לקחת את הראשון.\n"
        "3. מחיקה של כל box אחר עם IoU ≥ threshold לזה שנבחר.\n"
        "4. חזרה ל-2 עם הנותרים.\n\n"
        "**ברירת מחדל**: IoU threshold = 0.45-0.5 (YOLOv8 = 0.7 ב-inference).\n\n"
        "**Soft-NMS**: במקום למחוק, מוריד conf חופפים (לינארית/גאוסיאני). לצפיפויות גבוהות.\n"
        "**Class-aware NMS**: NMS בנפרד לכל class."
    ),
    gotchas="NMS רץ על CPU בברירת מחדל ב-Ultralytics — bottleneck אם יש אלפי predictions.",
    followups="מה זה WBF (Weighted Boxes Fusion)? במה הוא עדיף על NMS?"
))

BANK.append(Q(
    qid="CV-MT-005",
    chapter=CHAPTERS[1],
    title="Confusion Matrix ב-detection",
    difficulty="בינוני",
    prompt="איך מייצגים Confusion Matrix ב-detection (שהיא יותר מורכבת מ-classification)?",
    options=[
        "אפשר אבל דורש refactor מלא של ה-pipeline.",
        "בונים שני confusion matrices — אחד ל-location אחד ל-class.",
        "Matrix (K+1)×(K+1) עם background כשורה/עמודה אחרונה; TP matched במתמטיקה, FP/FN ב-background שורה/עמודה.",
        "סופרים רק TP לכל class."
    ],
    correct=2,
    answer=(
        "**הקונספט**: (K+1)×(K+1), K=classes, השורה/עמודה האחרונה = background.\n"
        "- [true_cls, pred_cls] += 1 לכל הזוגות matched (IoU≥thr)\n"
        "- [true_cls, background] += 1 ל-GT שלא נמצאו = FN\n"
        "- [background, pred_cls] += 1 ל-predictions בלי GT תואם = FP\n\n"
        "**RoadGuard**: 4 קלאסים (D00, D10, D20, D40) + background. תמיד בדקנו את הקלאס שמתבלבל עם אחרים — "
        "D10 ו-D20 קרובים (שניהם cracks), שלא תלמד אותם נכון אם הדאטה לא מאוזן."
    ),
    project="RoadGuard",
    followups="מה הקלאס שהכי מתבלבל עם אחרים בפרויקט שלך ולמה?"
))

BANK.append(Q(
    qid="CV-MT-006",
    chapter=CHAPTERS[1],
    title="MOTA — מדד tracking",
    difficulty="מתקדם",
    prompt="מה כולל המדד MOTA לtracking?",
    options=[
        "בעיקר mAP לכל frame, אבל לא רק.",
        "מספר ה-tracks מהווה רק חלק מהתמונה המלאה.",
        "MOTA = 1 − (FN + FP + IDSW) / Σ GT. מחשיב גם detection errors וגם ID switches.",
        "אורך ממוצע של track הוא המרכיב העיקרי, לצד גורמים נוספים."
    ],
    correct=2,
    answer=(
        "**MOTA** (Multi-Object Tracking Accuracy):\n"
        "MOTA = 1 − (FN + FP + IDSW) / Σ GT\n\n"
        "- FN = חפץ אמיתי שלא זוהה\n"
        "- FP = זוהה חפץ שלא קיים\n"
        "- IDSW = track שינה ID על אותו חפץ — הבעיה הכואבת ב-Turkey Business (אותו אדם נספר כמה פעמים)\n\n"
        "**HOTA** (חדש, 2020): מפצל ל-DetA (detection) ו-AssA (association). פחות biased.\n"
        "**MOTP** = ממוצע IoU של matched pairs. נפרד מ-MOTA."
    ),
    project="Real_Time_CV + Turkey Business",
    gotchas="MOTA יכול להיות שלילי (יותר שגיאות מ-GT).",
    followups="מה זה IDF1 ולמה הוא לעתים מעניין יותר מ-MOTA?"
))

BANK.append(Q(
    qid="CV-MT-007",
    chapter=CHAPTERS[1],
    title="AP by size — small/medium/large",
    difficulty="בינוני",
    prompt="מה הם הספים של COCO ל-AP_small, AP_medium, AP_large?",
    options=[
        "<10, 10-100, >100 פיקסלים.",
        "<100, 100-500, >500 pixels.",
        "small < 32² px², medium 32²-96², large ≥ 96². (מדידת area לא linear dimension).",
        "קיים, אבל רק ב-edge cases נדירים."
    ],
    correct=2,
    answer=(
        "**הספים** (area ב-pixels², לתמונה 640×640):\n"
        "- small: area < 32² = 1024 px² (≈ 32×32)\n"
        "- medium: 32² ≤ area < 96²\n"
        "- large: area ≥ 96² = 9216 px²\n\n"
        "**במצלמות רחוב מלמעלה**:\n"
        "- אדם רחוק: 15×25 = 375 px² → small\n"
        "- רכב רחוק: 40×25 = 1000 px² → small\n"
        "- אדם קרוב: 80×160 = 12800 px² → large\n\n"
        "**Turkey Business + Real_Time_CV**: AP_small הוא המדד שמשנה. "
        "YOLOv8s עם imgsz=640 נותן AP_small ~25-30 בלבד, AP_large 50+."
    ),
    project="Turkey Business + Real_Time_CV"
))

BANK.append(Q(
    qid="CV-MT-008",
    chapter=CHAPTERS[1],
    title="KS vs AUC",
    difficulty="מתקדם",
    prompt="למה לדווח גם AUC וגם KS (Kolmogorov-Smirnov) למסווג?",
    options=[
        "שניהם אותו דבר — כפילות.",
        "KS חליפי ל-mAP.",
        "AUC מודד sortable separability; KS = max|F_pos(t)−F_neg(t)| נותן את המרחק בפועל בין ההתפלגויות ואת ה-threshold האופטימלי.",
        "AUC רק לbinary."
    ],
    correct=2,
    answer=(
        "**AUC** = הסתברות שהמסווג ידרג positive גבוה יותר מ-negative אקראית. AUC=0.9 מעולה — סדר טוב.\n"
        "**KS** = מרחק מקסימלי בין ה-CDFs של החיובים מול השליליים. KS=0.666 = threshold מפריד 66.6% של החיובים מה-66.6% של השליליים.\n\n"
        "למה שניהם? AUC יכול להיות 0.9 עם KS=0.4 — ממיין טוב אבל אין חיתוך מוחלט.\n\n"
        "**Beirut**: מסווג של בניינים חשודים לנזק. AUC=0.901 מאשר שה-ranking טוב. KS=0.666 אומר שיש overlap — בניינים 'חשודים' שלא ניתנים להפרדה ויזואלית."
    ),
    project="Beirut Street-View",
    gotchas="KS רגיש לגדלי מדגם. עם <100 דגימות בכל קבוצה הוא רעשן."
))

BANK.append(Q(
    qid="CV-MT-009",
    chapter=CHAPTERS[1],
    title="ROC מול PR — מתי איזה",
    difficulty="מתקדם",
    prompt="מתי PR curve עדיף על ROC curve?",
    options=[
        "בכל פעם שהimgsz גדול מ-640.",
        "כשיש class imbalance קיצוני — ROC מראה FPR נמוך (TN גדול בדנומינטור) גם כשבפועל יש הרבה FP.",
        "ל-multi-class מהווה רק חלק מהתמונה המלאה.",
        "ל-regression מהווה רק חלק מהתמונה המלאה."
    ],
    correct=1,
    answer=(
        "**הבעיה**: ROC = TPR מול FPR. FPR = FP / (FP + TN). כשיש המון TN, FPR קטן גם עם הרבה FP.\n\n"
        "**דוגמה**: 10,000 frames ללא אנומליה, 100 אנומליות. המסווג מסמן 500 כ-אנומליה (100 TP + 400 FP).\n"
        "- FPR = 400 / 10,000 = 4% — נראה טוב.\n"
        "- Precision = 100 / 500 = 20% — בפועל גרוע!\n\n"
        "**Turkey Business anomaly gate**: class imbalance. PR-AUC הוא המדד האמיתי שם."
    ),
    project="Turkey Business",
    followups="מה זה Average Precision כ-approximation של שטח PR?"
))

BANK.append(Q(
    qid="CV-MT-010",
    chapter=CHAPTERS[1],
    title="GroupKFold — מתי דרוש",
    difficulty="מתקדם",
    prompt="מתי GroupKFold עדיף על KFold רגיל?",
    options=[
        "GroupKFold מהיר יותר.",
        "GroupKFold הוא default ב-sklearn.",
        "GroupKFold מייצר פחות folds.",
        "כשיש structured correlation (time, geography, user, session) שלא מבוזרת ב-KFold — מייצרת data leakage."
    ],
    correct=3,
    answer=(
        "**הבעיה**: Data Leakage. frames רצופים, sessions של אותו משתמש, תמונות מאותו מקור — near-duplicates.\n\n"
        "**KFold רגיל**: יפזר אותם בין train/test → המודל ראה תמונה כמעט זהה → accuracy מנופחת.\n"
        "**GroupKFold**: group שלם נשאר בחטיבה אחת → CV מציאותי.\n\n"
        "**Beirut**: Mapillary sequence = רצף frames. group=sequence. AUC=0.901 מציאותי.\n"
        "**RoadGuard**: אותו עקרון עם reports מאותו submission user."
    ),
    project="Beirut Street-View + RoadGuard",
    gotchas="StratifiedGroupKFold (sklearn 1.0+) שומר גם class balance.",
    followups="איך תזהה data leakage בפרויקט חדש?"
))


# ==========================================================================
# Chapter 3: Training, Finetuning & Augmentation (10 questions)
# ==========================================================================

BANK.append(Q(
    qid="CV-TR-001",
    chapter=CHAPTERS[2],
    title="Transfer Learning — freeze או unfreeze",
    difficulty="בסיסי",
    prompt="מתי כדאי להקפיא את ה-backbone בtransfer learning?",
    options=[
        "כאשר conf threshold נמוך מ-0.4.",
        "כשהדאטה שלך קטן ודומה לדאטה של ה-pretrained; פותחים הכל כשהדומיין שונה סמנטית או שיש עשרות אלפי תמונות.",
        "רק כשמדובר במודלים שאומנו מאפס (without pretrained weights).",
        "לרוב על GPU, תלוי בscenario."
    ],
    correct=1,
    answer=(
        "**Freeze backbone**: מאמן רק ה-head. יתרון: מהיר, פחות overfitting.\n"
        "**Unfreeze full**: מאמן הכל. יתרון: המודל מסתגל לדומיין.\n\n"
        "**RoadGuard**: YOLOv8n על RDD2022. דאטה ~10K, classes דומים ל-COCO. התחלה frozen → unfreeze אחרי 20 epochs (gradual).\n"
        "**Turkey Business**: pretrained COCO מצוין — classes (person, vehicle) הם אותם. לא finetune בכלל.\n"
        "**Beirut**: CLIP frozen + logistic regression בראש. אופטימלי כשהדאטה קטן ו-CLIP חזק."
    ),
    project="All",
    gotchas="ב-PyTorch: freeze = set requires_grad=False + לא להכניס ל-optimizer param_groups."
))

BANK.append(Q(
    qid="CV-TR-002",
    chapter=CHAPTERS[2],
    title="Mosaic augmentation",
    difficulty="בינוני",
    prompt="מה Mosaic augmentation עושה?",
    options=[
        "מסובב כל תמונה ב-90°.",
        "מוסיף רעש לבן.",
        "מעביר RGB לאפור.",
        "לוקח 4 תמונות random, מורכיב ל-2×2 grid ומשתמש בהרכב כתמונת אימון אחת."
    ],
    correct=3,
    answer=(
        "**המנגנון**:\n"
        "1. בחר 4 תמונות random.\n"
        "2. חתוך כל אחת.\n"
        "3. הדבק ב-2×2 grid.\n"
        "4. חשב bboxes מחדש.\n"
        "5. resize ל-imgsz.\n\n"
        "**יתרונות**:\n"
        "- Batch effective = 4x\n"
        "- חפצים באזורים שוליים (רוב ה-datasets מרכזיים)\n"
        "- חפצים small — נוצרים טבעית\n\n"
        "**מכבים ב-10 epochs אחרונים** (close_mosaic=10) כדי שהמודל יראה תמונות 'רגילות'.\n\n"
        "**אזהרה ל-Real_Time_CV**: Mosaic לא עובד על tracking — training על תמונות בודדות, val על video."
    ),
    project="Real_Time_CV",
    gotchas="Ultralytics: close_mosaic=10 = מכבה ב-10 epochs אחרונים.",
    followups="מה זה mixup ולמה Ultralytics משאיר אותו על 0 default?"
))

BANK.append(Q(
    qid="CV-TR-003",
    chapter=CHAPTERS[2],
    title="טיפול ב-class imbalance",
    difficulty="מתקדם",
    prompt="מה הגישה הנפוצה להתמודד עם class imbalance ב-detection?",
    options=[
        "מתעלמים.",
        "בעיקר data augmentation, אבל לא רק.",
        "שילוב של weighted loss/focal loss, minority-class augmentation, ו-per-class thresholds ב-inference.",
        "GPU יותר חזק הוא המרכיב העיקרי, לצד גורמים נוספים."
    ],
    correct=2,
    answer=(
        "**גישות עיקריות**:\n"
        "1. **Weighted loss**: cls_pw=[1,1,1,10] למחצלאים נדירים.\n"
        "2. **Focal Loss**: FL = -α(1-p)^γ log(p). γ=2 ממקד על hard examples.\n"
        "3. **Augmentation ייעודי**: aug אגרסיבי רק על minority classes.\n"
        "4. **Per-class threshold**: conf=0.3 ל-rare class, 0.5 ל-majority.\n\n"
        "**RoadGuard בפועל**: השתמשת ב-policy.yaml עם thresholds שונים — D40 (pothole) עם conf=0.3 (drag), D00 (common crack) עם 0.5. "
        "במקום לשנות אימון — שינית את ה-decision layer."
    ),
    project="RoadGuard",
    followups="מה זה Class Balanced Loss? מתי עדיף על focal?"
))

BANK.append(Q(
    qid="CV-TR-004",
    chapter=CHAPTERS[2],
    title="Cosine LR schedule",
    difficulty="בינוני",
    prompt="מה היתרון של cosine LR schedule על step drops?",
    options=[
        "cosine קבוע לאורך האימון.",
        "cosine עולה לאורך האימון.",
        "שינוי חלק מאט ציקוים של instabilities ('שוק') ב-BN statistics שצעדים סקאלרים (lr /= 10) יוצרים.",
        "LR יורד לינארית בcosine."
    ],
    correct=2,
    answer=(
        "**הנוסחה**:\n"
        "lr(t) = lr_0 × ((1 + cos(π·t/T)) / 2) × (1-lrf) + lrf·lr_0\n\n"
        "**Warmup** (3 epochs): lr=0 → lr_0 לינארי. נחוץ כי:\n"
        "1. BN statistics לא יציבות בהתחלה\n"
        "2. Gradient explosion ב-pretrained + random-init head\n\n"
        "**Step vs cosine**: Step (lr /= 10 כל 30 epochs) יוצר shocks. Cosine חלק → אין instabilities.\n\n"
        "**RoadGuard**: אימון YOLOv8n על RDD2022 ~100 epochs, lr0=0.01, lrf=0.01."
    ),
    project="RoadGuard",
    gotchas="ב-fine-tuning (לא מאפס), lr0 צריך להיות נמוך יותר (0.001)."
))

BANK.append(Q(
    qid="CV-TR-005",
    chapter=CHAPTERS[2],
    title="Early Stopping — patience",
    difficulty="בסיסי",
    prompt="מהו התפקיד של patience ב-early stopping?",
    options=[
        "קבוע של epochs.",
        "מחליט מתי לעצור random.",
        "מספר epochs ללא שיפור ב-fitness לפני עצירה.",
        "נכון חלקית — early stopping ב-YOLO תלוי בגרסה."
    ],
    correct=2,
    answer=(
        "**המנגנון**: Ultralytics עוקב אחרי 'fitness' (weighted metrics). אם אין שיפור ב-patience epochs (default 50), עצור.\n\n"
        "**Fitness** = 0.1·mAP50 + 0.9·mAP@0.5:0.95.\n\n"
        "**המלצה**:\n"
        "- patience=30-50 לאימון מאפס\n"
        "- 10-15 לfine-tuning\n\n"
        "**RoadGuard**: patience=30, RDD2022 מתכנס ב-~80 epochs — אימון נעצר באמצע דרך אם אין שיפור."
    ),
    project="RoadGuard",
    followups="מה זה best.pt מול last.pt? למה Ultralytics שומר שניהם?"
))

BANK.append(Q(
    qid="CV-TR-006",
    chapter=CHAPTERS[2],
    title="HSV augmentation",
    difficulty="מתקדם",
    prompt="למה HSV augmentation חשוב במיוחד לדאטה מכמה מצלמות שונות?",
    options=[
        "כי HSV פורמט קל יותר לאמן.",
        "כל מצלמה עם חתימת צבע שונה (white balance, exposure). בלי HSV aug המודל לומד את הצבע של המצלמה, לא של החפץ.",
        "לרוב ל-classification, תלוי בscenario.",
        "לא חשוב."
    ],
    correct=1,
    answer=(
        "**הבעיה**: Beirut מכיל 43,611 תמונות מכמה מצלמות (GoPro, iPhones, dedicated cams), על פני 10 שנים.\n\n"
        "**בלי HSV aug**: המודל ילמד ש-iPhone5 מ-2015 = damaged, או ש-GoPro = buildings.\n\n"
        "**HSV ב-Ultralytics**:\n"
        "- hsv_h=0.015 (H shift ±1.5%)\n"
        "- hsv_s=0.7 (S scale ±70%)\n"
        "- hsv_v=0.4 (V scale ±40%)\n\n"
        "**Beirut**: CLIP כבר invariant ל-HSV כי אומן על מיליארד תמונות — לכן עקפת את זה לגמרי.\n"
        "**RoadGuard**: נזק מצולם באור יום/לילה, עם flash/בלי → HSV aug חיוני."
    ),
    project="Beirut + RoadGuard",
    gotchas="HSV aug לא עובד על אינפרא-אדום. שם צריכים augmentations שונים."
))

BANK.append(Q(
    qid="CV-TR-007",
    chapter=CHAPTERS[2],
    title="Copy-Paste augmentation",
    difficulty="מתקדם",
    prompt="מתי Copy-Paste augmentation עוזר הכי הרבה?",
    options=[
        "בכל scenario שבו המודל אומן עם batch size גדול מ-32.",
        "לרוב על video, תלוי בscenario.",
        "למחצלאים נדירים (minority classes) עם segmentation masks זמינים — מכפיל דוגמאות.",
        "על COCO הוא המרכיב העיקרי, לצד גורמים נוספים."
    ],
    correct=2,
    answer=(
        "**המנגנון**: דוחף חפץ (עם mask) מ-image_source ל-image_target. דורש segmentation mask, לא רק bbox.\n\n"
        "**איפה הכי עוזר**: minority classes. Copy-paste של pothole (D40) מ-10 תמונות על 100 תמונות חדשות = 100 דוגמאות חדשות.\n\n"
        "**Ultralytics**: copy_paste=0.5 פירושו 50% מה-batches.\n\n"
        "**הבעיה עם צילומי רחוב חיים (Turkey Business, Real_Time_CV)**: יוצר תמונות לא-מציאותיות (אדם 'מרחף' על כביש).\n\n"
        "**המלצה**: copy-paste מעולה עם אובייקטים static (road damage), גרוע עם דינמיים."
    ),
    project="RoadGuard",
    gotchas="RDD2022 לא מכיל segmentation masks — רק bboxes. דורש הוספת masks ידנית."
))

BANK.append(Q(
    qid="CV-TR-008",
    chapter=CHAPTERS[2],
    title="חלוקת train/val/test",
    difficulty="בינוני",
    prompt="מהי חלוקה סטנדרטית של dataset?",
    options=[
        "33% לכל אחד.",
        "80/10/10 או 70/15/15. val ל-early stopping + hyperparam selection, test רק בסוף.",
        "train ו-val מהווה רק חלק מהתמונה המלאה.",
        "הכל לאימון."
    ],
    correct=1,
    answer=(
        "**70/15/15 או 80/10/10**: תלוי בגודל. קטן (<5K) → 80/10/10. גדול (>50K) → 70/15/15.\n\n"
        "**הקאש של val ו-test**:\n"
        "- **val**: מוערך כל epoch. משפיע על החלטות (LR, early stopping, best.pt).\n"
        "- **test**: פעם אחת בסוף. UNBIASED estimate.\n\n"
        "**סיני קרדינלי**: אל תעשה hyperparameter tuning על test.\n\n"
        "**RoadGuard**: 73 synthetic scenarios + 27 labeled = 100 tests ל-agent layer. פרקטיקה מצוינת.\n"
        "**Beirut**: 5-fold CV משלב train/val, test על 2024 images (temporal split)."
    ),
    project="RoadGuard + Beirut",
    followups="מה זה temporal split? למה ב-Beirut זה עדיף על random?"
))

BANK.append(Q(
    qid="CV-TR-009",
    chapter=CHAPTERS[2],
    title="YOLOv8 Loss — שלושה חלקים",
    difficulty="מתקדם",
    prompt="מה שלושת ה-losses ב-YOLOv8?",
    options=[
        "L1, L2, L∞.",
        "BCE, MSE, MAE.",
        "rms, smoothed, total.",
        "box_loss (CIoU), cls_loss (BCE), dfl_loss (Distribution Focal Loss)."
    ],
    correct=3,
    answer=(
        "**box_loss (CIoU)**: CIoU = 1 − IoU + ρ²/c² + αv. יתרון על IoU: גם boxes ללא חפיפה מקבלים gradient.\n\n"
        "**cls_loss (BCE)**: Binary Cross Entropy, one-vs-all לכל class.\n\n"
        "**dfl_loss (Distribution Focal Loss)**: חדשנות YOLOv8. חוזה התפלגות על 16 bins של coord במקום ערך יחיד. מאפשר precision sub-pixel.\n\n"
        "**Default weights**: box=7.5, cls=0.5, dfl=1.5. localization קריטי > classification."
    ),
    gotchas="YOLOv8n שומר אותם weights כמו v8x — לא מאוזן לגודל.",
    followups="מה זה Varifocal Loss ולמה YOLOv8 לא עבר עליו?"
))

BANK.append(Q(
    qid="CV-TR-010",
    chapter=CHAPTERS[2],
    title="TTA — Test Time Augmentation",
    difficulty="בינוני",
    prompt="מה TTA עושה?",
    options=[
        "שכבה במודל.",
        "אלגוריתם NMS חדש.",
        "מאיץ training.",
        "מריץ את המודל על augmented versions של הקלט (flipped, multi-scale) ומאחד predictions."
    ],
    correct=3,
    answer=(
        "**המנגנון ב-Ultralytics**: `model.predict(img, augment=True)`.\n"
        "בפנים: 3 versions — original, flipped horizontal, multi-scale. NMS מסנן.\n\n"
        "**מתי כדאי**:\n"
        "- Competition/benchmark (+0.5-1.5 mAP)\n"
        "- Offline batch inference\n"
        "- הערכה סופית\n\n"
        "**מתי לא**: real-time, production (פי 2-5 בזמן).\n\n"
        "**Beirut**: אפשר TTA — 43K images offline batch. יקבלו top-K דיוק גבוה."
    ),
    project="Beirut (יכול להועיל)",
    followups="מה זה Ensemble ב-detection? איך תממש ensemble של 3 YOLOs?"
))


# ==========================================================================
# Chapter 4: Real-time inference & optimization (10 questions)
# ==========================================================================

BANK.append(Q(
    qid="CV-RT-001",
    chapter=CHAPTERS[3],
    title="ONNX — מה זה",
    difficulty="בינוני",
    prompt="מה זה ONNX?",
    options=[
        "פורמט מאוחד לגרף חישוב של רשת — מייצג operators וטנסורים עצמאית מ-framework.",
        "פורמט תמונה.",
        "שכבה במודל.",
        "סוג של quantization."
    ],
    correct=0,
    answer=(
        "**הרעיון**: הפרדה בין 'מי אימן' ל-'מי מריץ'. PyTorch train → ONNX → Run בכל מקום (browser, iPhone, Jetson).\n\n"
        "**Export מ-Ultralytics**:\n"
        "```python\n"
        "model.export(format='onnx', opset=17, dynamic=True, simplify=True)\n"
        "```\n\n"
        "**RoadGuard** exports ל-onnxruntime-web (JavaScript) שרץ בדפדפן. yolov8n.onnx ~12MB.\n"
        "**Real_Time_CV** exports ל-OpenVINO (משתמש ב-ONNX כ-intermediate)."
    ),
    project="RoadGuard + Real_Time_CV",
    gotchas="onnxruntime-web תומך רק בחלק מ-operators. custom layer → export נכשל.",
    followups="מה זה ONNX opset? איך תדע איזה לבחור?"
))

BANK.append(Q(
    qid="CV-RT-002",
    chapter=CHAPTERS[3],
    title="OpenVINO על CPU",
    difficulty="מתקדם",
    prompt="איך OpenVINO משיג speedup של פי 5-10 מול PyTorch CPU?",
    options=[
        "INT8 quantization מהווה רק חלק מהתמונה המלאה.",
        "CPU חדש יותר.",
        "graph-level fusion (Conv+BN+ReLU → one op) + INT8 quant + VNNI instructions של Intel.",
        "דורש GPU."
    ],
    correct=2,
    answer=(
        "**OpenVINO Toolkit** (Intel): compiler ו-runtime ל-Intel hardware.\n\n"
        "**השלבים**:\n"
        "1. ONNX → OpenVINO IR (.xml + .bin)\n"
        "2. Graph optimizations: fusion של Conv+BN+Activation\n"
        "3. Quantization (אופציונלי): INT8 במקום FP32 — פי 2-3 במהירות\n"
        "4. Runtime: oneDNN (Intel MKL) עם AVX-512/VNNI\n\n"
        "**VNNI** = INT8 dot product ב-hardware. פי 4 מהיר מ-fp32.\n\n"
        "**Real_Time_CV**: YOLO26-X ~70M params. PyTorch CPU ~5 FPS. OpenVINO INT8 ~15-20 FPS על Intel Core i5."
    ),
    project="Real_Time_CV",
    gotchas="INT8 calibration דורש 100-500 תמונות representative.",
    followups="מה זה QAT (Quantization-Aware Training)?"
))

BANK.append(Q(
    qid="CV-RT-003",
    chapter=CHAPTERS[3],
    title="FP32 vs FP16 vs INT8",
    difficulty="בינוני",
    prompt="מה ההבדל בגודל byte בין FP32, FP16 ו-INT8?",
    options=[
        "4, 2, 1 bytes per weight בהתאמה.",
        "8, 4, 2 bytes.",
        "2, 1, 0.5 bytes.",
        "הם זהים חוץ מהappendix של הloss function."
    ],
    correct=0,
    answer=(
        "**FP32**: 4 bytes, accuracy מלאה, לאט.\n"
        "**FP16**: 2 bytes, range מצומצם (-65504 עד 65504), tensor cores פי 2-3 מהיר, drop <0.5 mAP.\n"
        "**BF16**: 2 bytes אבל range של FP32 — עדיף ל-training.\n"
        "**INT8**: 1 byte, דורש calibration, drop של 0.5-2 mAP.\n\n"
        "**בפועל**:\n"
        "- GPU (NVIDIA): FP16 default. INT8 עם TensorRT.\n"
        "- CPU (Intel): INT8 עם VNNI הוא המנצח.\n"
        "- Mobile/Browser: INT8 הכרחי.\n\n"
        "**RoadGuard**: yolov8n.onnx FP32 ~12MB, INT8 ~3MB."
    ),
    project="RoadGuard + Real_Time_CV",
    gotchas="INT8 calibration על דאטה לא-ייצוגית = accuracy drop חזק."
))

BANK.append(Q(
    qid="CV-RT-004",
    chapter=CHAPTERS[3],
    title="Batch size — throughput vs latency",
    difficulty="בינוני",
    prompt="איך batch size משפיע על throughput ו-latency ב-inference?",
    options=[
        "Batch תמיד מוריד latency.",
        "Batch לא משפיע.",
        "Batch מעלה throughput (GPU utilization) אבל מעלה latency לתמונה ספציפית (מחכה לאחרות).",
        "Batch מעלה שניהם."
    ],
    correct=2,
    answer=(
        "**Throughput** (FPS) = images/second.\n"
        "**Latency** = time for one image.\n\n"
        "**Batch 1**: latency 50ms, throughput 20 FPS.\n"
        "**Batch 32**: latency 300ms, throughput 100+ FPS.\n\n"
        "**הבחירה**:\n"
        "- Real-time streaming (Turkey Business, Real_Time_CV): batch=1.\n"
        "- Batch processing (Beirut 43K images): batch=32-64.\n"
        "- Interactive (RoadGuard): batch=1 או 4.\n\n"
        "**Trick**: dynamic batching בserver — אוסף 4 requests ב-100ms ומריץ כ-batch."
    ),
    project="Turkey Business + Beirut + RoadGuard",
    followups="מה זה dynamic axes ב-ONNX ולמה זה חשוב ל-batch inference?"
))

BANK.append(Q(
    qid="CV-RT-005",
    chapter=CHAPTERS[3],
    title="TensorRT — למה מהיר",
    difficulty="מתקדם",
    prompt="איך TensorRT משיג פי 5-10 מהירות מ-PyTorch על אותו GPU?",
    options=[
        "נשלט ע\"י CUDA.",
        "compression הוא המרכיב העיקרי, לצד גורמים נוספים.",
        "אינו מהיר יותר.",
        "kernel fusion + per-layer tactics sweep + precision mixing + memory reuse + sparsity."
    ],
    correct=3,
    answer=(
        "**TensorRT הוא compiler specific ל-NVIDIA**:\n\n"
        "1. **Kernel fusion**: Conv+BN+ReLU → one CUDA kernel.\n"
        "2. **Layer tactics**: סורק 30+ CUDA implementations לכל layer ובחר הטוב.\n"
        "3. **Memory reuse**: pool אחד שנפח ומתשחרר.\n"
        "4. **INT8 calibration**: מובנה.\n"
        "5. **Sparsity (Ampere+)**: 50% weights אפסים → פי 2 מהיר.\n\n"
        "**תוצאה**: YOLOv8n PyTorch GPU 3060 = 10ms. TensorRT FP16 = 2-3ms. INT8 = 1-1.5ms.\n\n"
        "**Trade-off**: build time 5-30min, engine GPU-specific."
    ),
    gotchas="Engine חייב להיבנות על GPU היעד. RTX 3090 engine לא ירוץ על A100.",
    followups="מה זה polygraphy? איך תדבג accuracy drop של TensorRT?"
))

BANK.append(Q(
    qid="CV-RT-006",
    chapter=CHAPTERS[3],
    title="Streamlit למודל YOLO",
    difficulty="בינוני",
    prompt="מה הבעיה המרכזית של Streamlit ב-production עם YOLO?",
    options=[
        "לא תומך ב-video.",
        "אינו תומך בPython.",
        "Streamlit לא scale — כל user = session חדש = YOLO instance חדש. גם HLS latency 10-30s.",
        "GPU works מהווה רק חלק מהתמונה המלאה."
    ],
    correct=2,
    answer=(
        "**הבעיות**:\n"
        "1. **single-session**: 100 users = 100 YOLO instances = GPU/CPU מרסק.\n"
        "2. **HLS latency**: frames 3-10s ישנים.\n"
        "3. **Memory leak**: VideoCapture objects לא משתחררים.\n\n"
        "**הפתרון ב-Turkey Business** (לאחר שעברת ממנו):\n"
        "- **Collector**: VM GCP עם YOLO אחד 24/7 → Firestore.\n"
        "- **Dashboard**: HTML+JS + Firestore onSnapshot.\n"
        "- **Live streams**: iframes ישירות ל-YouTube.\n\n"
        "**המסקנה**: Streamlit מעולה ל-prototype, לא production."
    ),
    project="Turkey Business",
    followups="למה WebRTC עדיף על HLS ל-real-time?"
))

BANK.append(Q(
    qid="CV-RT-007",
    chapter=CHAPTERS[3],
    title="Profiling inference pipeline",
    difficulty="מתקדם",
    prompt="איך לאתר bottleneck ב-inference pipeline?",
    options=[
        "נחש.",
        "torch.profiler או cProfile + מדידה time per stage: video read, preprocess, inference, NMS, postprocess.",
        "לשדרג GPU.",
        "טיימר בקוד הוא המרכיב העיקרי, לצד גורמים נוספים."
    ],
    correct=1,
    answer=(
        "**Stages לנתח** (per frame):\n"
        "1. Video read — לפעמים bottleneck אם stream איטי.\n"
        "2. Preprocess — resize, BGR→RGB (10-30% מהזמן).\n"
        "3. Inference — המודל.\n"
        "4. NMS — יכול להיות 20-30% אם אלפי predictions!\n"
        "5. Postprocess — resize boxes, draw.\n\n"
        "**Code**:\n"
        "```python\n"
        "from torch.profiler import profile, ProfilerActivity\n"
        "with profile(activities=[ProfilerActivity.CPU, ProfilerActivity.CUDA]) as prof:\n"
        "    results = model(frame)\n"
        "print(prof.key_averages().table(sort_by='cpu_time_total'))\n"
        "```\n\n"
        "**Real_Time_CV**: 10 layers tree. לעיתים layer מסוים (pose) איטי משמעותית — חשוב מדידה per layer."
    ),
    project="Real_Time_CV",
    gotchas="Profiler מוסיף overhead — אל תפרופיל בinner loop של production."
))

BANK.append(Q(
    qid="CV-RT-008",
    chapter=CHAPTERS[3],
    title="Streamlit vs FastAPI vs Gradio",
    difficulty="בסיסי",
    prompt="מתי לבחור FastAPI על Streamlit?",
    options=[
        "שווים לרוב, אבל שונים ב-memory usage.",
        "Streamlit הוא המרכיב העיקרי, לצד גורמים נוספים.",
        "ההבדל הוא רק בזמן ה-inference, לא ב-accuracy.",
        "כש-production נדרש: API decoupled, אימות, async, performance."
    ],
    correct=3,
    answer=(
        "**Streamlit**: prototypes מהירים, dashboards פנימיים.\n"
        "**Gradio**: ML demos, HuggingFace Spaces.\n"
        "**FastAPI**: production APIs, microservices, frontend decoupled.\n\n"
        "**הפרויקטים שלך**:\n"
        "- Turkey Business: Streamlit prototype → עברת ל-HTML+Firestore.\n"
        "- RoadGuard: FastAPI ל-API + webapp פרידה. production-ready.\n"
        "- Real_Time_CV: Jupyter notebook — pattern של interactive demo.\n"
        "- Beirut: Jupyter + Plotly להצגה."
    ),
    project="All",
    followups="איך תממש queue של requests ב-FastAPI עם GPU inference?"
))

BANK.append(Q(
    qid="CV-RT-009",
    chapter=CHAPTERS[3],
    title="Model serving frameworks",
    difficulty="מתקדם",
    prompt="איזה serving framework עדיף ל-multi-model על GPU?",
    options=[
        "BentoML.",
        "לרוב FastAPI, תלוי בscenario.",
        "TorchServe.",
        "NVIDIA Triton Inference Server."
    ],
    correct=3,
    answer=(
        "**BentoML**: Python-first, packaging+deploy. Good for Python teams.\n"
        "**TorchServe**: Meta, טוב ל-PyTorch ישיר.\n"
        "**Triton** (The Big Boy): תומך PyTorch, TF, ONNX, TensorRT, OpenVINO. Dynamic batching, concurrent multi-model על GPU, ensemble chains, gRPC+HTTP.\n\n"
        "**הפרויקטים שלך**: עדיין לא בסקייל שמצדיק Triton. RoadGuard עם 10+ citizens ליום — FastAPI מספיק. ב-100+ בדקה: Triton הבחירה."
    ),
    followups="איך Triton עושה dynamic batching?"
))

BANK.append(Q(
    qid="CV-RT-010",
    chapter=CHAPTERS[3],
    title="Docker image ל-CV",
    difficulty="מתקדם",
    prompt="מהו best practice לבניית Docker image ל-YOLO inference?",
    options=[
        "FROM ubuntu:latest",
        "בעיקר Windows base, אבל לא רק.",
        "FROM python:3.11-slim (או nvidia/cuda אם GPU) + multi-stage build + pre-download משקלים בבuild stage.",
        "בעיקר Python slim, אבל לא רק."
    ],
    correct=2,
    answer=(
        "**Multi-stage Dockerfile**:\n"
        "```dockerfile\n"
        "FROM python:3.11-slim AS builder\n"
        "RUN pip install --no-cache-dir torch==2.1 ultralytics\n"
        "\n"
        "FROM python:3.11-slim AS runtime\n"
        "COPY --from=builder /usr/local/lib/python3.11/site-packages /usr/local/lib/python3.11/site-packages\n"
        "COPY weights/yolov8n.pt /app/weights/\n"
        "COPY src/ /app/src/\n"
        "CMD [\"uvicorn\", \"src.main:app\", \"--host\", \"0.0.0.0\"]\n"
        "```\n\n"
        "**Pitfalls**:\n"
        "- GPU image גדול (nvidia/cuda:12-base = 500MB)\n"
        "- Ultralytics downloads on first run — pre-download בbuild stage\n"
        "- CUDA version mismatch\n"
        "- libGL דרוש ל-OpenCV\n\n"
        "**RoadGuard**: deploy על Oracle A1.Flex (ARM). Docker ARM build — `--platform=linux/arm64`."
    ),
    project="RoadGuard + Turkey Business",
    gotchas="מודל הוא layer של Docker — rebuild בכל שינוי משקלים. שקול download בstart-up.",
    followups="מה זה BuildKit?"
))


# ==========================================================================
# Chapter 5: Tracking & Re-ID (10 questions)
# ==========================================================================

BANK.append(Q(
    qid="CV-TK-001",
    chapter=CHAPTERS[4],
    title="SORT — שני רכיבים",
    difficulty="בינוני",
    prompt="מהם שני הרכיבים המרכזיים של SORT?",
    options=[
        "YOLO + classifier.",
        "Kalman filter הוא המרכיב העיקרי, לצד גורמים נוספים.",
        "Kalman filter (חוזה את המיקום הבא) + Hungarian algorithm (matching אופטימלי בין predictions ל-detections).",
        "Hungarian הוא המרכיב העיקרי, לצד גורמים נוספים."
    ],
    correct=2,
    answer=(
        "**SORT** (Bewley et al. 2016):\n\n"
        "1. **Kalman predict**: לכל track, constant velocity model חוזה bbox הבא.\n"
        "2. **Detect**: YOLO נותן detections חדשות.\n"
        "3. **Hungarian matching**: cost = 1 − IoU.\n"
        "4. **Update**: matched → Kalman update. Unmatched det → new track. Unmatched track → aging.\n\n"
        "**יתרונות**: מהיר, real-time, לא דורש network נוסף.\n\n"
        "**חסרונות**:\n"
        "- **ID Switch** בחסימות ארוכות — בעיה ב-Turkey Business crowds.\n"
        "- **אין appearance** — רק גיאומטריה. אנשים חוצים → יכולים להחליף IDs.\n\n"
        "הפתרון: DeepSORT (מוסיף CNN embedding) או ByteTrack."
    ),
    project="Turkey Business",
    followups="מה זה Mahalanobis distance ב-Kalman? למה עדיף על Euclidean?"
))

BANK.append(Q(
    qid="CV-TK-002",
    chapter=CHAPTERS[4],
    title="DeepSORT — מה מוסיף",
    difficulty="מתקדם",
    prompt="מה DeepSORT הוסיף על SORT?",
    options=[
        "שכבה classification.",
        "לרוב Kalman גדול יותר, תלוי בscenario.",
        "שינוי loss.",
        "CNN embedding network (appearance features) לmatching לפי IoU + cosine similarity + gallery לre-identification אחרי חסימה."
    ],
    correct=3,
    answer=(
        "**DeepSORT** (Wojke et al. 2017):\n\n"
        "**הרכיב החדש**: Re-ID network — CNN קטן (או OSNet) שלוקח crop ומחזיר embedding (128-512 dim).\n\n"
        "**המשחק**:\n"
        "1. Kalman predict.\n"
        "2. Detect + extract embedding.\n"
        "3. **Matching cascade**: first לפי age. לכל age:\n"
        "   Cost = λ·cos_dist(embed_track, embed_det) + (1−λ)·Mahalanobis(Kalman_pred, det)\n"
        "4. לאחר cascade, IoU matching לunmatched (fallback).\n\n"
        "**Gallery**: לכל track, 100 embeddings אחרונים. match → השווה mean cos_dist.\n\n"
        "**Turkey Business**: השתמשת ב-OSNet x0.25 (קטן, CPU-friendly) לre-ID."
    ),
    project="Turkey Business + Real_Time_CV",
    gotchas="Cosine similarity רגיש ל-normalization. תמיד L2-normalize.",
    followups="למה OSNet x0.25 ולא full?"
))

BANK.append(Q(
    qid="CV-TK-003",
    chapter=CHAPTERS[4],
    title="ByteTrack — מה החידוש",
    difficulty="מתקדם",
    prompt="מה החידוש של ByteTrack?",
    options=[
        "יותר layers.",
        "בעיקר גודל מודל, אבל לא רק.",
        "לרוב Kalman גדול יותר, תלוי בscenario.",
        "שומר גם low-conf detections בשלב matching שני — tracks שומרים חיים גם באובסקרציה קלה."
    ],
    correct=3,
    answer=(
        "**ByteTrack** (Zhang et al. 2022):\n\n"
        "**הinsight**: ב-tracking, detections במהלך חסימה יורדים ב-conf. SORT/DeepSORT דוחה → track אובד → ID switch.\n\n"
        "**הרעיון**: לשמור גם low-conf detections (0.1-0.3).\n\n"
        "**המשחק**:\n"
        "1. High (>0.5) + Low (0.1-0.5) detections.\n"
        "2. Stage 1: Kalman + Hungarian על tracks × High.\n"
        "3. Stage 2: Hungarian על unmatched tracks × Low.\n"
        "4. Unmatched High → new tracks. Unmatched Low → discarded.\n\n"
        "**Metrics**: +5-10 MOTA, +10-15 IDF1 על DeepSORT.\n\n"
        "**יתרון**: לא דורש Re-ID network — מהיר יותר."
    ),
    project="Real_Time_CV + Turkey Business",
    gotchas="Low-conf threshold חשוב — 0.1 רעש, 0.3 מפספס tracking.",
    followups="מתי ByteTrack לא מספיק ואיך תשלב Re-ID?"
))

BANK.append(Q(
    qid="CV-TK-004",
    chapter=CHAPTERS[4],
    title="Hungarian algorithm",
    difficulty="מתקדם",
    prompt="מה מבטיח Hungarian algorithm ב-matching?",
    options=[
        "sum אופטימלי של costs ב-O(n³) על bipartite assignment.",
        "greedy מהווה רק חלק מהתמונה המלאה.",
        "random.",
        "בעיקר sum מינימלי, אבל לא רק."
    ],
    correct=0,
    answer=(
        "**הבעיה**: n tracks, m detections, cost[i][j]. מצא assignment שממזער סכום cost.\n\n"
        "**Hungarian** (Kuhn 1955): O(n³). שלבים:\n"
        "1. הפחת min של כל שורה.\n"
        "2. הפחת min של כל עמודה.\n"
        "3. כסה אפסים במינימום קווים.\n"
        "4. אם קווים < n: התאם ועבור ל-3. אחרת: optimal assignment.\n\n"
        "**בפועל**:\n"
        "```python\n"
        "from scipy.optimize import linear_sum_assignment\n"
        "row_idx, col_idx = linear_sum_assignment(cost_matrix)\n"
        "```\n\n"
        "**SORT/DeepSORT/ByteTrack** — כולם משתמשים.\n\n"
        "**הערת מורכבות**: O(n³) נורא עם 1000 tracks. אבל בtracking: לרוב n=10-50."
    ),
    followups="איך לעשות matching כשיש costs אינסופיים (gating)?"
))

BANK.append(Q(
    qid="CV-TK-005",
    chapter=CHAPTERS[4],
    title="Re-ID — איזה loss",
    difficulty="מתקדם",
    prompt="איזה loss מאמן Re-ID network?",
    options=[
        "BCE.",
        "MSE.",
        "Triplet Loss או Contrastive/ArcFace — embedding space מפריד identities גם שלא נראו באימון.",
        "Cross-entropy רגיל."
    ],
    correct=2,
    answer=(
        "**הבעיה הייחודית**: בinference רואים person חדש שלא היה ב-training (open-set). classifier רגיל לא מתמודד.\n\n"
        "**Triplet Loss** (Schroff 2015):\n"
        "L = max(0, d(a,p) − d(a,n) + margin)\n"
        "- a=anchor, p=positive (same person), n=negative (different)\n"
        "- **Hard negative mining**: הקרוב ביותר בבatch.\n\n"
        "**ArcFace** (2019): angular margin ב-softmax. embedding ב-hypersphere.\n\n"
        "**OSNet** (Turkey Business, Real_Time_CV): cross-entropy + triplet. embedding dim=512, L2 normalized.\n\n"
        "**המסקנה**: Re-ID למד similarity metric, לא prediction."
    ),
    project="Turkey Business + Real_Time_CV",
    followups="מה זה Contrastive Loss?"
))

BANK.append(Q(
    qid="CV-TK-006",
    chapter=CHAPTERS[4],
    title="ID Switch — סיבות",
    difficulty="בינוני",
    prompt="מה הסיבה העיקרית ל-ID Switch ב-tracking?",
    options=[
        "conf גבוה מדי.",
        "מסגרת 4K.",
        "אנטנה.",
        "חסימות ארוכות (track נמחק אחרי N frames חסרים) או Hungarian swap ב-crossing paths."
    ],
    correct=3,
    answer=(
        "**הסיבות**:\n\n"
        "1. **Occlusion**: track 'אובד' אחרי N frames. כשחוזר → new ID.\n"
        "   - פתרון: patience ארוך + Re-ID gallery.\n\n"
        "2. **Crossing paths**: 2 אנשים מצטלבים, Hungarian מבצע swap.\n"
        "   - פתרון: Re-ID embedding.\n\n"
        "3. **Detection noise**: conf נמוך → track יאבד.\n"
        "   - פתרון: ByteTrack (שומר low-conf).\n\n"
        "**Turkey Business**:\n"
        "- Sample-based (40s) — 'tracking' הוא spot counting.\n"
        "- **Appearance re-ID** בין samples: 'returning visitor' ב-re-ID stats.\n"
        "- Key: sampling רחוק מלמנוע ID switches קצרים."
    ),
    project="Turkey Business",
    followups="איך תמדוד IDSW count? מהו קצב acceptable?"
))

BANK.append(Q(
    qid="CV-TK-007",
    chapter=CHAPTERS[4],
    title="Sample-based counting vs continuous tracking",
    difficulty="מתקדם",
    prompt="מה היתרון של sample-based counting על continuous tracking במצלמות רחוב?",
    options=[
        "מדויק יותר.",
        "יקר יותר.",
        "יעיל על hardware מוגבל — כל sample עצמאי, לא דורש ongoing tracker, fits ב-e2-micro free tier.",
        "על GPU הוא המרכיב העיקרי, לצד גורמים נוספים."
    ],
    correct=2,
    answer=(
        "**GPU costs**: Continuous tracking על 4 cameras × 30 FPS × 24h. YOLOv8s CPU ~5 FPS. לא עובד.\n"
        "Sample every 40s = 0.1 FPS. קל.\n\n"
        "**Trade-offs**:\n"
        "**Sample-based**:\n"
        "- ✓ עלות zero (free tier e2-micro)\n"
        "- ✓ פשוט\n"
        "- ✗ אינדיקציה רק point-in-time\n"
        "- ✗ 'counting' approximate\n\n"
        "**הפתרון**: Re-ID בין samples. כל detection ב-sample מקבל appearance signature (OSNet embedding). 'returning visitor' = match.\n\n"
        "**Turkey Business**: counts + 'returning visitors ratio'. מספיק לניתוח business activity."
    ),
    project="Turkey Business",
    followups="איך תבדוק אם 40s הוא ה-interval הנכון?"
))

BANK.append(Q(
    qid="CV-TK-008",
    chapter=CHAPTERS[4],
    title="Line Crossing counter",
    difficulty="בינוני",
    prompt="איך סופרים in/out של קו virtual ב-tracking?",
    options=[
        "YOLO מזהה קווים.",
        "עבור track, חשב f(cx,cy) = a·cx+b·cy+c; crossing = sign change בין frames צמודים. כיוון לפי normal של הקו.",
        "סופר כל מי שחוצה bbox.",
        "כל X frames הוא המרכיב העיקרי, לצד גורמים נוספים."
    ],
    correct=1,
    answer=(
        "**מתמטיקה**: קו = a·x + b·y + c = 0. f(x,y) > 0 צד אחד, < 0 השני.\n\n"
        "**המנגנון**:\n"
        "1. לכל frame, חשב f(cx, foot_y) עבור 'foot of bbox'.\n"
        "2. שמור f הקודם.\n"
        "3. אם sign(f_now) != sign(f_prev): crossing!\n"
        "4. כיוון לפי sign transition.\n\n"
        "**Code**:\n"
        "```python\n"
        "for track in tracks:\n"
        "    cx, cy = track.bbox[0]+track.bbox[2]/2, track.bbox[3]\n"
        "    sign_now = a*cx + b*cy + c\n"
        "    if track.prev_sign and sign(sign_now) != sign(track.prev_sign):\n"
        "        if track.prev_sign < 0: counter_in += 1\n"
        "        else: counter_out += 1\n"
        "    track.prev_sign = sign_now\n"
        "```\n\n"
        "**Edge cases**: Track חדש → אל תספור. Foot of bbox חשוב (לא center)."
    ),
    project="Real_Time_CV",
    gotchas="Angled line — השתמש בכיוון ההנורמל, לא רק דלתא y."
))

BANK.append(Q(
    qid="CV-TK-009",
    chapter=CHAPTERS[4],
    title="Fragmentation (FM)",
    difficulty="מתקדם",
    prompt="מה מודד FM (Fragmentation) ב-tracking?",
    options=[
        "מספר ה-frames.",
        "אחוז FP.",
        "המספר של פעמים track 'נשבר-חזר' לאותה GT. שונה מ-IDSW (שם track אחר גנב ID).",
        "accuracy הוא המרכיב העיקרי, לצד גורמים נוספים."
    ],
    correct=2,
    answer=(
        "**FM** (Li 2008): בכל GT trajectory, סופר כמה פעמים matched track 'נעלם' ו-'חזר' לאותה GT.\n\n"
        "**דוגמה Turkey Business**:\n"
        "- אדם GT נראה frames 0-50 ו-80-100.\n"
        "- Track A (ID=5) 0-50, Track B (ID=23) 80-100.\n"
        "- IDSW: 0 (אף track לא גנב ID).\n"
        "- FM: 1 (ה-GT נקטע פעם).\n\n"
        "**יחסית ל-IDSW**: FM יכול להיות גבוה גם כש-IDSW אפס.\n"
        "- IDSW חשוב ל-re-identification.\n"
        "- FM חשוב ל-counting accuracy.\n\n"
        "**Real_Time_CV (Paths layer)**: FM גבוה על tracks של אנשים = שביל 'משתבר'. חוויה לא מקצועית."
    ),
    project="Turkey Business + Real_Time_CV",
    followups="יחס IDF1 ל-MOTA — למה IDF1 מענייש FM חזק יותר?"
))

BANK.append(Q(
    qid="CV-TK-010",
    chapter=CHAPTERS[4],
    title="Kalman constant velocity",
    difficulty="מתקדם",
    prompt="מתי המודל constant velocity של SORT נכשל?",
    options=[
        "רק כשהinference רץ ב-FP32 ללא quantization עובד.",
        "על אנשים הוא המרכיב העיקרי, לצד גורמים נוספים.",
        "פתרון פחות חשוב מגורמים אחרים.",
        "כשהחפץ מאיץ פתאום (רכב פונה, אדם עוצר) או תנועה לא-לינארית או camera motion."
    ],
    correct=3,
    answer=(
        "**המודל** (constant velocity):\n"
        "state = [cx, cy, s, r, dcx, dcy, ds]\n"
        "ההנחה: velocities קבועים.\n\n"
        "**נכשל כש**:\n"
        "1. רכב פונה — velocity משתנה → IoU נמוך → unmatched.\n"
        "2. אדם משנה כיוון.\n"
        "3. Camera motion (drone, PTZ).\n\n"
        "**פתרונות**:\n"
        "- **Constant acceleration model**: הוסף derivatives שניים.\n"
        "- **IMM** (Interacting Multiple Models): 3 Kalmans במקביל.\n"
        "- **LSTM-based**: מאומן על trajectories.\n\n"
        "**Turkey Business**: Sample-based — constant velocity לא רלוונטי בכלל.\n"
        "**Real_Time_CV**: 30 FPS — constant velocity טוב ב-5 frames."
    ),
    project="Turkey Business + Real_Time_CV",
    followups="מתי Extended Kalman (EKF) נדרש? למה Unscented (UKF) עדיף?"
))


# ==========================================================================
# Chapter 6: Street Cameras & Live Streaming (10 questions)
# ==========================================================================

BANK.append(Q(
    qid="CV-ST-001",
    chapter=CHAPTERS[5],
    title="HLS vs RTSP vs WebRTC",
    difficulty="בינוני",
    prompt="מה היתרון המרכזי של HLS על RTSP?",
    options=[
        "HLS מהיר יותר.",
        "ההבדל קטן (<1%) ומתבטא רק ב-edge cases.",
        "HLS חדש יותר.",
        "HLS רץ over HTTP/HTTPS (firewall-friendly, native browsers), RTSP דורש UDP ports שלא עוברים NAT."
    ],
    correct=3,
    answer=(
        "**HLS**: Video מחולק ל-chunks .ts (2-10s). Playlist .m3u8. native Safari/iOS. latency 10-30s.\n"
        "**RTSP**: Real-time, <1s latency. חסרון: UDP, NAT-unfriendly, דורש ffmpeg.\n"
        "**WebRTC**: peer-to-peer, <500ms. חסרון: מורכב, דורש signaling server.\n\n"
        "**Turkey Business**:\n"
        "- IBB + Konya → HLS (standard municipal).\n"
        "- YouTube Live (TH/JP/US) → HLS.\n"
        "- Latency לא קריטי (sample every 40s).\n\n"
        "**Real_Time_CV**: 30 FPS → HLS low-latency mode (LLHLS) או RTSP."
    ),
    project="Turkey Business + Real_Time_CV",
    followups="מה זה LL-HLS? איך משיג <3s?"
))

BANK.append(Q(
    qid="CV-ST-002",
    chapter=CHAPTERS[5],
    title="Frame sampling strategies",
    difficulty="בינוני",
    prompt="מה ההבדל בין fixed-rate ל-event-driven sampling?",
    options=[
        "לרוב FPS קבוע, תלוי בscenario.",
        "Fixed: every N frames/T seconds. Event: trigger רק על motion detection (background subtraction). Event חוסך inference על frames ריקים.",
        "לרוב event-driven, תלוי בscenario.",
        "הם בעצם אותו אלגוריתם עם interface שונה."
    ],
    correct=1,
    answer=(
        "**Fixed-rate** (Turkey Business: every 40s):\n"
        "- ✓ פשוט, deterministic.\n"
        "- ✗ מבזבז inference על empty scenes.\n\n"
        "**Event-driven**:\n"
        "- **Background subtraction** (MOG2, KNN): pixels שזזו.\n"
        "  threshold >1% image זז → inference.\n"
        "- **Optical flow** (Lucas-Kanade): מדד תנועה מדויק.\n\n"
        "**הSweet spot**: combine. BG-sub על CPU (זול), אם motion → YOLO. fallback every 60s.\n\n"
        "**Turkey Business**: בחר fixed-rate כי rural cameras לפעמים ממש ריקות, BG-sub דורש memory, 4am אפילו YOLO empty detections מהירות."
    ),
    project="Turkey Business",
    followups="איך תממש motion-gated inference? MOG2 parameters שימושיים?"
))

BANK.append(Q(
    qid="CV-ST-003",
    chapter=CHAPTERS[5],
    title="מצב לילה — CV",
    difficulty="מתקדם",
    prompt="איזה preprocessing עוזר לפעול CV בלילה?",
    options=[
        "שינוי conf threshold.",
        "בעיקר GPU חזק יותר, אבל לא רק.",
        "YOLO לא עובד בלילה.",
        "Gamma correction (γ=1.5-2.0), CLAHE, או finetune על night data — מאזן distribution shift של IR illumination ומנורות רחוב."
    ],
    correct=3,
    answer=(
        "**הבעיות**:\n"
        "1. Color distribution shift (COCO רובו day, orange streetlights במקור).\n"
        "2. Noise (high ISO).\n"
        "3. Saturated lights (blobs לבנים שנראים כ-persons).\n"
        "4. Motion blur.\n\n"
        "**פתרונות**:\n"
        "- **Finetune** על Cityscapes night או labeled night.\n"
        "- **Preprocessing**: Gamma correction, CLAHE, Gaussian blur.\n"
        "- **Augmentation**: באימון — noise, reduce brightness, color jitter extreme.\n\n"
        "**Turkey Business**: YOLOv8s COCO-pretrained (ללא finetune). המצלמות קבועות → BG-sub עוזר (אנשים כ-delta). README מציג night scenes עובדות.\n\n"
        "**Real_Time_CV**: Fire detector אומן על fire imagery כולל night. YuNet עם 'far-face rescue' — two scales."
    ),
    project="Turkey Business + Real_Time_CV",
    gotchas="Day/night detection הוא meta-problem. שלב classification פשוט (brightness average)."
))

BANK.append(Q(
    qid="CV-ST-004",
    chapter=CHAPTERS[5],
    title="Circuit Breaker ב-streams",
    difficulty="מתקדם",
    prompt="מה תפקיד Circuit Breaker ב-streaming system?",
    options=[
        "stylistic.",
        "HTTP דורש.",
        "בeverything הוא המרכיב העיקרי, לצד גורמים נוספים.",
        "מונע cascading failures — אחרי N failures עוצר requests למנוחה, probe-based recovery."
    ],
    correct=3,
    answer=(
        "**Circuit Breaker Pattern** (Nygard 2007):\n\n"
        "**States**:\n"
        "- **Closed**: הכל עובד.\n"
        "- **Open**: אחרי N failures → דוחה requests מיד.\n"
        "- **Half-open**: אחרי timeout → 1 probe. הצליח → Closed. נכשל → Open.\n\n"
        "**Turkey Business**:\n"
        "- 4 consecutive 403/429 → Open.\n"
        "- 20min rest.\n"
        "- Single probe → resume.\n\n"
        "**למה חיוני**:\n"
        "- **Rate limits**: אם IBB אישר 100 req/h → continued retry = escalation.\n"
        "- **Geo-blocking**: אם GCP IP נחסם → אין טעם.\n"
        "- **Cascading failures**: 4 cameras של host אחד → כולם 403 → בלי breaker = DDoS עצמי → Worse Block.\n\n"
        "**General pattern**: tenacity (Python), circuitbreaker (Node), resilience4j (Java)."
    ),
    project="Turkey Business",
    followups="מה זה Exponential Backoff? איך משלבים עם Circuit Breaker?"
))

BANK.append(Q(
    qid="CV-ST-005",
    chapter=CHAPTERS[5],
    title="TTL ו-data lifecycle",
    difficulty="בינוני",
    prompt="למה TTL (Time To Live) של 24h חשוב בFirestore לmetric streams?",
    options=[
        "Firestore דורש.",
        "Cost control: TTL מוחק אוטומטית → pay-per-day not pay-per-year. גם GDPR-friendly.",
        "בגלל Security.",
        "בחירה מהווה רק חלק מהתמונה המלאה."
    ],
    correct=1,
    answer=(
        "**הcalculation**:\n"
        "- 4 cameras × 24h / 40s = 8,640 docs/day.\n"
        "- ללא TTL: 8MB/day × 365 = 2.9GB/year — עוברים free tier.\n"
        "- עם TTL 24h: <8MB active תמיד.\n\n"
        "**Cost breakdown Firestore**:\n"
        "- Reads: $0.06/100K, Writes: $0.18/100K, Storage: $0.18/GB-month.\n"
        "- 8,640 writes/day = 260K/month = ~$0.47 (free tier covers).\n\n"
        "**Firebase Storage** (snapshots): 24h lifecycle ב-Storage Rules.\n\n"
        "**Trade-offs**:\n"
        "- ✗ data lost אחרי 24h. לא אפשרי analytics long-term.\n"
        "- **פתרון**: daily digest (5:00 UTC batch) שומר summary ב-Cloud Storage נפרד.\n\n"
        "**RoadGuard**: אותה retention על citizen photos (30 days)."
    ),
    project="Turkey Business + RoadGuard",
    followups="מתי BigQuery כדאי על Firestore? איך להעביר data בין השניים?"
))

BANK.append(Q(
    qid="CV-ST-006",
    chapter=CHAPTERS[5],
    title="Anomaly detection ב-counts",
    difficulty="מתקדם",
    prompt="איזה approach פשוט לanomaly detection ב-time series של counts?",
    options=[
        "שינוי random.",
        "Z-score על rolling window — if |value - rolling_mean| > k*rolling_std, אנומליה. גם EWMA למתכנס מהר.",
        "בעיקר max threshold, אבל לא רק.",
        "ML model."
    ],
    correct=1,
    answer=(
        "**Z-score rolling**:\n"
        "window = last 60 samples (40 min)\n"
        "μ = mean, σ = std\n"
        "if |x-μ| > 3σ: anomaly\n\n"
        "**יתרונות**: פשוט, אינטואיטיבי, לא דורש training.\n"
        "**חסרונות**:\n"
        "- Seasonality (9am rush hour גבוה → z-score יסמן)\n"
        "- Concept drift\n\n"
        "**EWMA**: μ_t = α·x_t + (1-α)·μ_{t-1}. מתכנס מהר.\n\n"
        "**STL (seasonal decomposition)**: splits → trend + seasonal + residual. anomaly על residual.\n\n"
        "**Turkey Business**: anomaly gate — כנראה z-score/heuristic. snapshot לstorage בanomaly.\n\n"
        "**Neural** (Isolation Forest, LSTM autoencoder): overkill ל-4 streams."
    ),
    project="Turkey Business",
    followups="מה זה Prophet של Facebook? למה הוא פופולרי ל-time series anomaly?"
))

BANK.append(Q(
    qid="CV-ST-007",
    chapter=CHAPTERS[5],
    title="YouTube Live as source",
    difficulty="בינוני",
    prompt="מה הקאץ' של שימוש ב-YouTube Live כ-source של מצלמת רחוב?",
    options=[
        "קל מאוד, אין בעיות.",
        "YouTube לא עובד.",
        "נכון חלקית — ממשק תלוי בגרסה.",
        "yt-dlp מייצר URL אבל: expires ב-~6h (re-extract), adaptive bitrate varies, region lock, streamer disappears."
    ],
    correct=3,
    answer=(
        "**הפרקטיקה**:\n"
        "```bash\n"
        "yt-dlp -g 'https://youtube.com/watch?v=<id>' --live-from-start\n"
        "```\n\n"
        "**Challenges**:\n"
        "1. URL expiration (~6h).\n"
        "2. Live cameras drop (nighttime, maintenance).\n"
        "3. Adaptive bitrate — yt-dlp בחירה לפעמים שגויה.\n"
        "4. Region lock — GCP (US) לפעמים חוסם TH/JP.\n\n"
        "**Turkey Business**:\n"
        "- CameraPool per country עם bench.\n"
        "- Miss 3 times → rest 15 min.\n"
        "- HostBreaker ל-youtube.com אחרי 4 failures → rest 20 min.\n"
        "- Priority ladder: TR → TH → JP → US."
    ),
    project="Turkey Business",
    followups="איך תממש health-check של stream?"
))

BANK.append(Q(
    qid="CV-ST-008",
    chapter=CHAPTERS[5],
    title="Parking discovery from persistence",
    difficulty="מתקדם",
    prompt="איך לגלות parking spots unsupervised בצילום חי?",
    options=[
        "מוגדר ידנית.",
        "YOLO אומן על parking.",
        "בעיקר PTZ, אבל לא רק.",
        "Vehicle persistence: vehicle מזוהה באותו bbox (IoU>0.8) למשך N min = 'parked'. מיקום נרשם. cluster של spots שנצפו."
    ],
    correct=3,
    answer=(
        "**המנגנון unsupervised**:\n"
        "1. לכל track של vehicle, מדוד persistence_ratio (אחוז frames עם IoU>0.8 לbbox ממוצע).\n"
        "2. parked = persistence_ratio > 0.95 AND duration > 5 min.\n"
        "3. Clusters של parked locations (DBSCAN) = candidate spots.\n"
        "4. Validation: אחרי ≥3 vehicles שונים חונים שם ב-24h.\n\n"
        "**Live occupancy**: vehicle bbox עם IoU>0.5 לspot → occupied.\n\n"
        "**Edge cases**:\n"
        "- Illegal parking (crosswalk) ייחשב spot — צריך GIS data.\n"
        "- Delivery vans (5-10 min) — threshold 20 min.\n"
        "- Long stays (24h) → BG-sub יטפוס אותו כ-background.\n\n"
        "**Real_Time_CV — layer Parking**: Classic CV approach, לא neural."
    ),
    project="Real_Time_CV",
    followups="איך zoning של spots (disabled/EV)?"
))

BANK.append(Q(
    qid="CV-ST-009",
    chapter=CHAPTERS[5],
    title="Background subtraction — MOG2",
    difficulty="בינוני",
    prompt="מתי MOG2 עדיף על KNN ל-background subtraction?",
    options=[
        "MOG2 תמיד.",
        "KNN תמיד.",
        "שניהם זהים.",
        "MOG2 מהיר יותר לscenes semi-static, KNN מדויק יותר במצבים dynamic (shadows, illumination changes)."
    ],
    correct=3,
    answer=(
        "**MOG2** (Zivkovic 2004): לכל pixel, K Gaussian distributions. הגדול של frequent = background.\n"
        "- ✓ מהיר (O(K)), shadow detection (gray=127).\n"
        "- ✗ פחות מדויק במצבים dynamic.\n\n"
        "**KNN** (Zivkovic & van der Heijden 2006): per-pixel KNN על samples היסטוריים.\n"
        "- ✓ מדויק יותר, לא מניח Gaussian.\n"
        "- ✗ איטי, memory גדול.\n\n"
        "**הפרקטיקה**:\n"
        "```python\n"
        "sub = cv2.createBackgroundSubtractorMOG2(\n"
        "    history=500, varThreshold=16, detectShadows=True)\n"
        "fg_mask = sub.apply(frame)\n"
        "```\n\n"
        "**Real_Time_CV**: MOG2 נכון לstreet cameras — BG model יציב. עלים/מים — 'יטולטלו' כ-background ולא יעברו כ-foreground."
    ),
    project="Real_Time_CV",
    followups="מה זה ViBe ו-PBAS?"
))

BANK.append(Q(
    qid="CV-ST-010",
    chapter=CHAPTERS[5],
    title="Homography — speed measurement",
    difficulty="מתקדם",
    prompt="איך להמיר displacement של track מ-pixels ל-meters ב-street camera?",
    options=[
        "YOLO נותן את זה.",
        "בעיקר GPS, אבל לא רק.",
        "אפשר אבל יעיל רק על GPU עם tensor cores.",
        "Homography matrix H: calibrate על 4 landmarks עם world coords ידועים, ואז map כל point image→world."
    ],
    correct=3,
    answer=(
        "**הבעיה**: bbox displacement ב-pixels ≠ displacement ב-meters (perspective).\n\n"
        "**Homography**: Matrix 3x3 ש-maps image plane → world plane.\n"
        "[x', y', w']^T = H · [u, v, 1]^T\n"
        "(x, y) = (x'/w', y'/w')\n\n"
        "**Calibration**:\n"
        "1. בחר 4 landmark points (crosswalk corners, lane markers).\n"
        "2. מדוד world coords ב-meters (GIS, Google Maps).\n"
        "3. cv2.findHomography → H.\n\n"
        "**Velocity**: foot-of-bbox ב-meter-space ע\"י H. Δworld / Δtime = m/s × 3.6 = km/h.\n\n"
        "**Real_Time_CV Paths**: 'honest speed tiers' — לא calibration פרטני לכל camera, אלא tier-based (slow/medium/fast)."
    ),
    project="Real_Time_CV",
    followups="איך לauto-calibration?"
))


# ==========================================================================
# Chapter 7: Segmentation, Pose, LPR, CLIP (10 questions)
# ==========================================================================

BANK.append(Q(
    qid="CV-SG-001",
    chapter=CHAPTERS[6],
    title="Semantic vs Instance Segmentation",
    difficulty="בינוני",
    prompt="מה ההבדל בין semantic ל-instance segmentation?",
    options=[
        "semantic הוא classification.",
        "הם זהים בפונקציונליות, שונים רק ב-memory footprint.",
        "בעיקר instance באמת עובד, אבל לא רק.",
        "Semantic: pixel→class. אין הפרדה בין instances. Instance: pixel→(class,instance_id). אנשים אינדיבידואליים."
    ],
    correct=3,
    answer=(
        "**Semantic**: Input H×W×3 → Output H×W map of class IDs.\n"
        "- Beirut: SegFormer-Cityscapes. vegetation_frac = #pixels[class=vegetation] / (H*W).\n\n"
        "**Instance** (YOLOv8-seg, Mask R-CNN): H×W×N (N binary masks + class labels).\n"
        "- משתמש לcount things.\n\n"
        "**Panoptic**: stuff (sky, road) → semantic; things (person, car) → instance.\n\n"
        "**Beirut**: SegFormer → semantic. vegetation_frac חישוב פשוט — שאלת greenery = 'כמה ירק', לא 'כמה עצים בודדים'."
    ),
    project="Beirut",
    followups="מה זה mIoU metric ולמה לא pixel accuracy?"
))

BANK.append(Q(
    qid="CV-SG-002",
    chapter=CHAPTERS[6],
    title="SegFormer — transformer vs CNN",
    difficulty="מתקדם",
    prompt="מה היתרון של SegFormer (transformer) על U-Net/DeepLab (CNN)?",
    options=[
        "מהיר יותר.",
        "יותר layers.",
        "classification הוא המרכיב העיקרי, לצד גורמים נוספים.",
        "Global receptive field מהשכבה הראשונה (self-attention) + פחות פרמטרים לאותה mIoU + All-MLP decoder פשוט."
    ],
    correct=3,
    answer=(
        "**Architecture**:\n\n"
        "**Encoder**: Mix Transformer (MiT):\n"
        "- 4 stages, overlap patch embedding, efficient self-attention.\n\n"
        "**Decoder**: All-MLP:\n"
        "- לכל feature map: MLP → unify channels to 256.\n"
        "- Upsample כולם ל-H/4 × W/4.\n"
        "- Concatenate → MLP → predict.\n"
        "- אין convolution בdecoder כלל.\n\n"
        "**יתרונות**:\n"
        "1. Global context מוקדם — CNN צריך הרבה שכבות.\n"
        "2. פחות פרמטרים (B0=3.7M, B5=84.7M) vs DeepLabv3+ >40M.\n"
        "3. SOTA 2021.\n\n"
        "**Beirut**: SegFormer-B1/B2. inference ~100ms GPU, 500ms CPU. 43K תמונות GPU ~1.5h.\n\n"
        "**הערה**: Mask2Former (2022) עקף. SAM (2023) שינה את המשחק."
    ),
    project="Beirut",
    followups="מה זה positional encoding בSegFormer?"
))

BANK.append(Q(
    qid="CV-SG-003",
    chapter=CHAPTERS[6],
    title="Mask R-CNN architecture",
    difficulty="מתקדם",
    prompt="מה תפקיד ROI Align ב-Mask R-CNN?",
    options=[
        "לרוב NMS, תלוי בscenario.",
        "classification.",
        "חותך features per proposal לגודל קבוע עם sub-pixel alignment (שיפור על ROI Pool).",
        "לרוב box regression, תלוי בscenario."
    ],
    correct=2,
    answer=(
        "**Architecture**:\n\n"
        "1. **Backbone** (ResNet+FPN): multi-scale features.\n"
        "2. **RPN**: per anchor, objectness + bbox refinement.\n"
        "3. **ROI Align**: per proposal, features 7x7/14x14. Align (לא Pool) שומר sub-pixel alignment — שיפור חשוב על ROI Pool המקורי ש-quantize.\n"
        "4. **Heads** (parallel): cls + bbox, ו-mask (FCN על ROI) 28x28×K.\n\n"
        "**Inference**: Mask K per ROI, בחר של predicted class, resize ל-bbox, binarize.\n\n"
        "**יתרונות**: SOTA on COCO לשנים, smooth mask boundaries.\n"
        "**חסרונות**: slow (~200ms GPU), מורכב.\n\n"
        "**YOLOv8-seg חלופה**: single-stage, ~30ms GPU, prototypes global + coefficients per-detection."
    ),
    project="Real_Time_CV",
    followups="מה זה ROI Align? למה עדיף על ROI Pool?"
))

BANK.append(Q(
    qid="CV-SG-004",
    chapter=CHAPTERS[6],
    title="COCO-17 keypoints",
    difficulty="בינוני",
    prompt="כמה keypoints יש ב-COCO Human Pose standard?",
    options=[
        "17.",
        "21.",
        "33.",
        "50."
    ],
    correct=0,
    answer=(
        "**17 COCO keypoints**:\n"
        "- nose, L/R eye, L/R ear, L/R shoulder, L/R elbow, L/R wrist, L/R hip, L/R knee, L/R ankle\n\n"
        "**Per-keypoint output**: (x, y, visibility). visibility=0 not present, 1 occluded, 2 visible.\n\n"
        "**Metric**: OKS (Object Keypoint Similarity) — analog ל-IoU. mAP@OKS.\n\n"
        "**YOLOv8-pose**: Head מוסיף keypoint regression (17 × (x,y,conf) = 51 outputs).\n\n"
        "**Real_Time_CV Pose layer**: 'Six-region skeletons' — מחבר keypoints ל-head/torso/L-arm/R-arm/L-leg/R-leg.\n"
        "**Body anomaly**: pose-based (velocity spikes, fall = hip y > knee y).\n\n"
        "**MediaPipe Hand**: 21 landmarks — הרבה יותר מפורט ליד."
    ),
    project="Real_Time_CV",
    followups="מה זה OpenPose? ההבדל מ-YOLOv8-pose?"
))

BANK.append(Q(
    qid="CV-SG-005",
    chapter=CHAPTERS[6],
    title="Two-stage LPR rationale",
    difficulty="מתקדם",
    prompt="למה LPR פופולרי דווקא ב-two-stage ולא end-to-end?",
    options=[
        "slow.",
        "הם אותו דבר.",
        "בעיקר memory, אבל לא רק.",
        "datasets קטנים, OCR דורש resolution גבוה על crop, flexibility (swap OCR without retrain detector), composability."
    ],
    correct=3,
    answer=(
        "**הpipeline**:\n\n"
        "**Stage 1 — Vehicle detection** (YOLO26):\n"
        "- Input: full frame 1280x720 → vehicle bboxes.\n\n"
        "**Stage 2 — Plate detection** (yolov11-S plate finetune):\n"
        "- Input: vehicle crop 400x300 → plate bbox.\n\n"
        "**Stage 3 — Super-resolution** (ESPCN x4, optional):\n"
        "- 50x20 plate → 200x80.\n\n"
        "**Stage 4 — OCR** (fast-plate-ocr):\n"
        "- CRNN, country-specific grammar.\n\n"
        "**יתרונות**:\n"
        "1. Composability: swap OCR בלי retrain detector.\n"
        "2. Data efficiency: vehicle datasets ענקיים, plate datasets קטנים.\n"
        "3. Resolution: OCR צריך high-res, cropping מאפשר.\n"
        "4. Per-country grammar: Stage 4 יכול country-specific.\n\n"
        "**חסרונות**: Cascading errors, latency מצטבר.\n\n"
        "**Real_Time_CV**: 'never invents one' — strict conf על OCR."
    ),
    project="Real_Time_CV",
    gotchas="'Never invents' = better FN than FP — plate שגוי = legally toxic.",
    followups="איך non-Latin plates (Chinese, Hebrew)?"
))

BANK.append(Q(
    qid="CV-SG-006",
    chapter=CHAPTERS[6],
    title="CLIP — training",
    difficulty="מתקדם",
    prompt="איך CLIP מאומן?",
    options=[
        "לרוב text, תלוי בscenario.",
        "בעיקר regression, אבל לא רק.",
        "סוג YOLO.",
        "Contrastively על 400M image-caption pairs. shared embedding space בין image encoder (ViT) ל-text encoder."
    ],
    correct=3,
    answer=(
        "**Training**:\n"
        "- 400M (image, caption) pairs מאינטרנט.\n"
        "- Image Encoder (ViT-B/32 או ViT-L/14): image → vector 512/768 dim.\n"
        "- Text Encoder: text → vector same dim.\n"
        "- **Contrastive loss**: batch 32K pairs. לכל image i, positive הוא ה-caption שלה, negatives הם 32K-1.\n\n"
        "**Results**:\n"
        "- **Zero-shot classification**: prompt ('a photo of X') → cos_sim argmax.\n"
        "- **Feature extractor**: embedding חזק ל-classification/retrieval.\n\n"
        "**Beirut — 2 uses**:\n"
        "1. Feature extractor: CLIP ViT-L/14 → 768-dim → logistic regression → AUC=0.901.\n"
        "2. Similarity search: FAISS index → 'find images like this'.\n\n"
        "**Panorama**: CLIP מאומן על perspective, לא 360°. לכן Beirut cubemap-unwraps."
    ),
    project="Beirut",
    followups="מה זה prompt engineering? למה 'a photo of X' עדיף על 'X'?"
))

BANK.append(Q(
    qid="CV-SG-007",
    chapter=CHAPTERS[6],
    title="FAISS algorithms",
    difficulty="מתקדם",
    prompt="איזה FAISS index מתאים ל-<100K vectors?",
    options=[
        "IndexFlatL2 (brute force).",
        "graph-based מהווה רק חלק מהתמונה המלאה.",
        "לרוב GPU, תלוי בscenario.",
        "לרוב IVFPQ, תלוי בscenario."
    ],
    correct=0,
    answer=(
        "**הצורך**: k-NN ב-N vectors d-dim. brute force O(N*d).\n"
        "43K × 768 = 33M ops per query — feasible.\n"
        "10M × 768 = 7.6B — not feasible → approximate.\n\n"
        "**FAISS algorithms**:\n"
        "1. **IndexFlatL2**: brute force. accurate, slow. 43K → ~100ms/query (מספיק ל-Beirut).\n"
        "2. **IndexIVFFlat**: k-means partition → O(N/k) approximate.\n"
        "3. **IndexIVFPQ**: product quantization. 8 bytes per vector (חוסך memory, ~5-10% accuracy loss).\n"
        "4. **IndexHNSW**: graph-based, fast, modern SOTA.\n\n"
        "**Beirut**: 43K, IVF לא נדרש. IndexFlatL2 מספיק.\n\n"
        "**GPU version**: faiss-gpu — פי 10-100 מהיר."
    ),
    project="Beirut",
    followups="מה זה HNSW וכיצד עובד?"
))

BANK.append(Q(
    qid="CV-SG-008",
    chapter=CHAPTERS[6],
    title="YuNet vs RetinaFace",
    difficulty="מתקדם",
    prompt="למה YuNet עדיף על RetinaFace ל-real-time on CPU?",
    options=[
        "YuNet חדש יותר.",
        "RetinaFace לא עובד.",
        "ההבדל הוא רק בזמן ה-inference, לא ב-accuracy.",
        "YuNet 76KB model, 1-5ms CPU; RetinaFace 30MB, ~200ms CPU. accuracy gap קטן (83% vs 94% WIDER hard)."
    ],
    correct=3,
    answer=(
        "**YuNet** (Chong 2023, OpenCV):\n"
        "- **76KB** model size.\n"
        "- **1-5ms CPU**.\n"
        "- depthwise separable convs.\n"
        "- face bboxes + 5 landmarks.\n"
        "- 83% mAP WIDER hard.\n\n"
        "**RetinaFace** (2019):\n"
        "- 30MB (ResNet-50).\n"
        "- 30ms GPU, 200ms CPU.\n"
        "- 94%+ WIDER.\n\n"
        "**Real_Time_CV**: goal 30 FPS, budget ~30ms/frame. YuNet fits, RetinaFace doesn't.\n\n"
        "**'Far-face rescue pass'**: full frame YuNet (big faces) + per-vehicle/person crop YuNet (small faces).\n\n"
        "**Privacy**: face detection על street cameras → GDPR. Thai cameras (different jurisdiction). EU would need anonymization."
    ),
    project="Real_Time_CV",
    followups="מה זה FaceNet? למה הוא ל-identification?"
))

BANK.append(Q(
    qid="CV-SG-009",
    chapter=CHAPTERS[6],
    title="MediaPipe Hand Landmarker",
    difficulty="מתקדם",
    prompt="מה יציאת MediaPipe HandLandmarker?",
    options=[
        "bbox מהווה רק חלק מהתמונה המלאה.",
        "classification.",
        "YOLO hands.",
        "21 landmarks × 3D coords (x, y, z relative to wrist) + palm detection first."
    ],
    correct=3,
    answer=(
        "**MediaPipe pipeline**:\n\n"
        "**Stage 1 — Palm Detector**: SSD-like, lightweight. detects palms (not hands) — easier.\n\n"
        "**Stage 2 — Landmark Model**: 21 × 3 coords.\n"
        "- 0: wrist\n"
        "- 1-4: thumb\n"
        "- 5-8: index\n"
        "- 9-12: middle\n"
        "- 13-16: ring\n"
        "- 17-20: pinky\n\n"
        "**Real_Time_CV Gestures**:\n"
        "- Open palm: tips רחוקים מwrist.\n"
        "- Fist: tips קרובים.\n"
        "- Pointing: index tip (8) extended.\n"
        "- Direction: vector MCP (5) → tip (8).\n\n"
        "**יתרון על YOLO+classifier**: structured output, robust to variations, no gesture training needed (heuristic rules).\n\n"
        "**Challenges**: occluded fingers, distance (>5m — palm detector misses)."
    ),
    project="Real_Time_CV",
    followups="איך לזהות ASL signs?"
))

BANK.append(Q(
    qid="CV-SG-010",
    chapter=CHAPTERS[6],
    title="Cubemap unwrap panoramas",
    difficulty="מתקדם",
    prompt="למה panoramas (equirectangular) דורשות unwrapping לפני CLIP?",
    options=[
        "בלי סיבה.",
        "לרוב בעיה של גודל, תלוי בscenario.",
        "קיים, אבל רק ב-edge cases נדירים.",
        "CLIP אומן על perspective (rectilinear); equirectangular מעוותת קרוב לקטבים → המודל יטעה."
    ],
    correct=3,
    answer=(
        "**הבעיה עם equirectangular**:\n"
        "- 360° × 180° → 2:1 aspect.\n"
        "- **Distortion**: קרוב לקטבים (שמים/קרקע) נמתח. קו משווה תקין.\n"
        "- CLIP/YOLO לא ראו זה באימון.\n\n"
        "**Cubemap projection**:\n"
        "- sphere projected על 6 פאות קובייה. כל פאה: perspective 90° FoV.\n"
        "- +X=מזרח, -X=מערב, +Y=למעלה, -Y=למטה, +Z=צפון, -Z=דרום.\n\n"
        "**Beirut approach**:\n"
        "- 4 side faces (לא top/bottom — שם רק sky/road).\n"
        "- כל פאה 512×512.\n"
        "- CLIP רץ על כל אחד, חיבור embeddings (mean pooling).\n\n"
        "**Code**:\n"
        "```python\n"
        "from py360convert import e2c\n"
        "cubemap = e2c(equirectangular_image, face_w=512)\n"
        "```\n\n"
        "**Trade-off**: פי 4 inference time. Some overlap בין faces."
    ),
    project="Beirut",
    followups="מה זה Mercator projection? מתי עדיף על cubemap?"
))


# ==========================================================================
# Chapter 8: System Design & Production (10 questions)
# ==========================================================================

BANK.append(Q(
    qid="CV-SD-001",
    chapter=CHAPTERS[7],
    title="Serving architecture — decisions",
    difficulty="מתקדם",
    prompt="איזה trade-off מרכזי יש בהרצת detection בbrowser vs server?",
    options=[
        "Browser תמיד מהיר יותר.",
        "נכון חלקית — טרייד-אוף תלוי בגרסה.",
        "Browser: privacy ו-zero GPU cost, אבל מוגבל model size וslow על old phones; Server: accurate יותר אבל דורש GPU/bandwidth.",
        "Server תמיד עדיף."
    ],
    correct=2,
    answer=(
        "**Browser inference** (onnxruntime-web):\n"
        "- ✓ Zero GPU cost, privacy (photo לא עוזבת device).\n"
        "- ✓ Offline-capable (PWA).\n"
        "- ✗ Model limited ~12MB (yolov8n), bandwidth.\n"
        "- ✗ Slow on old phones.\n\n"
        "**Server inference**:\n"
        "- ✓ Larger models, faster.\n"
        "- ✗ GPU costs, bandwidth, PII leaves device.\n\n"
        "**RoadGuard**: chose browser for detection. agent layer server-side (LLM tokens, RAG, audit).\n"
        "**Turkey Business**: server-side (no user — just streams). Firebase TTL for cost.\n"
        "**Real_Time_CV**: local CPU (demo)."
    ),
    project="RoadGuard + Turkey Business",
    followups="איך Progressive Web App (PWA) מאפשר offline inference?"
))

BANK.append(Q(
    qid="CV-SD-002",
    chapter=CHAPTERS[7],
    title="Sync vs Async vs Live endpoints",
    difficulty="מתקדם",
    prompt="מתי async endpoint עדיף על sync ב-hazard submission API?",
    options=[
        "שווים בפונקציונליות, שונים ב-ease of deployment.",
        "רק כשמדובר במודלים שאומנו מאפס (without pretrained weights).",
        "sync הוא המרכיב העיקרי, לצד גורמים נוספים.",
        "כשהpipeline ארוך (5-15s agent chain) וחיבור HTTP עלול לעשות timeout — async מחזיר request_id לpolling."
    ],
    correct=3,
    answer=(
        "**Sync** (`POST /hazard`): client waits.\n"
        "- Use: fast verdict (known image <500ms).\n\n"
        "**Async** (`POST /hazard/async` + `GET /status`):\n"
        "- Background task, polling.\n"
        "- Use: full agent pipeline 5-15s.\n\n"
        "**Live** (SSE/WebSocket):\n"
        "- Streams events per agent step.\n"
        "- Use: agent flow page with per-step progress.\n\n"
        "**RoadGuard**:\n"
        "- Mobile webapp (citizen): async.\n"
        "- Admin dashboard (operator): live (SSE) — live trace terminal.\n"
        "- Known image fast path: sync.\n\n"
        "**FastAPI supports all 3**: BackgroundTasks for async, StreamingResponse for SSE."
    ),
    project="RoadGuard",
    followups="מה זה SSE? מתי עדיף על WebSocket?"
))

BANK.append(Q(
    qid="CV-SD-003",
    chapter=CHAPTERS[7],
    title="Monitoring CV in production",
    difficulty="מתקדם",
    prompt="איזה metric מרמז על CV model drift?",
    options=[
        "server logs מהווה רק חלק מהתמונה המלאה.",
        "MSE.",
        "mean confidence per class declining over time + input distribution shift (brightness, size histograms) + detection count anomalies.",
        "התשובה תלויה בגרסת הframework."
    ],
    correct=2,
    answer=(
        "**4 רמות monitoring**:\n\n"
        "1. **Technical**: CPU/RAM (Prometheus), latency p50/p95/p99, queue depth.\n"
        "2. **Input health**: stream availability, miss rate, brightness mean, blur (Laplacian variance).\n"
        "3. **Output health**: detections/sample, class distribution, **mean confidence decline** = drift signal.\n"
        "4. **Business**: daily activity, returning visitors, anomaly counts.\n\n"
        "**Tooling**: Prometheus+Grafana, Loki for logs, OpenTelemetry for traces, PagerDuty alerts.\n\n"
        "**Turkey Business**: dashboard 'counts from 38s ago' badge red when collector not keeping up."
    ),
    project="Turkey Business + RoadGuard + Real_Time_CV",
    gotchas="p99 ≠ p50. p50 OK, p99 30s = users experiencing timeouts."
))

BANK.append(Q(
    qid="CV-SD-004",
    chapter=CHAPTERS[7],
    title="Model versioning",
    difficulty="מתקדם",
    prompt="מה best practice לניהול גרסאות של model weights בproduction?",
    options=[
        "אחד תמיד.",
        "בעיקר last, אבל לא רק. pt.",
        "Force update.",
        "Semantic versioning (v1.0.0) + storage in object store + deploy via config pointer (not baked into image) + A/B/canary rollout."
    ],
    correct=3,
    answer=(
        "**Best practices**:\n\n"
        "1. **Semantic versioning**: MAJOR.MINOR.PATCH.\n"
        "2. **Artifact storage**: HuggingFace Hub, S3/GCS versioned, metadata sidecar (training_data, metrics, git_sha).\n"
        "3. **Deploy via config**: `env MODEL_URL`, download on startup. Rollback = update pointer, restart.\n"
        "4. **Progressive rollout**: 10% canary → 50% → 100%. Monitor 24h.\n"
        "5. **Model registry** (advanced): MLflow, W&B, DVC.\n\n"
        "**הפרויקטים שלך**:\n"
        "- Turkey Business: YOLOv8s standard.\n"
        "- RoadGuard: Custom weights in repo (<20MB).\n"
        "- Real_Time_CV: 'weights download on first run' — lazy-loaded from hub."
    ),
    project="All",
    followups="מה זה champion-challenger pattern?"
))

BANK.append(Q(
    qid="CV-SD-005",
    chapter=CHAPTERS[7],
    title="Cost optimization — free tier",
    difficulty="מתקדם",
    prompt="איך Turkey Business רץ ב-$0/month על GCP?",
    options=[
        "עלות לGCP פחות חשוב מגורמים אחרים.",
        "בעיקר שימוש בcache, אבל לא רק.",
        "GPU קטן מהווה רק חלק מהתמונה המלאה.",
        "e2-micro free tier + YOLOv8s (fits 1GB RAM) + sample every 40s + Firestore free tier + 24h TTL + static HTML dashboard."
    ],
    correct=3,
    answer=(
        "**Compute**: GCP Always Free — e2-micro (2vCPU, 1GB RAM).\n"
        "- YOLOv8s: ~350MB RAM loaded.\n"
        "- Sample 40s → ~0.5 vCPU sustained.\n\n"
        "**Storage**: Firestore free tier (1GB, 50K reads/day, 20K writes/day).\n"
        "- TTL 24h → <10MB active.\n"
        "- 8,640 writes/day <<< 20K.\n\n"
        "**Egress**: GCP free 1GB/month.\n"
        "- Dashboard 50KB per user.\n\n"
        "**Snapshot storage**: Firebase Storage free 5GB + lifecycle 24h → <500MB.\n\n"
        "**Trade-offs**:\n"
        "- אין real-time continuous.\n"
        "- אין large model.\n"
        "- No same-VM static serving (low bandwidth).\n\n"
        "**Key insight**: Architecture decisions flow from cost constraints."
    ),
    project="Turkey Business",
    followups="מה זה Cloud Run ולמה לא בחרת בו?"
))

BANK.append(Q(
    qid="CV-SD-006",
    chapter=CHAPTERS[7],
    title="LangGraph — state machine",
    difficulty="מתקדם",
    prompt="מה היתרון של LangGraph על LangChain chain פשוט?",
    options=[
        "LangGraph חדש.",
        "ההבדל הוא רק בזמן ה-inference, לא ב-accuracy.",
        "LangChain בעצם JS.",
        "State machine עם conditional edges, checkpointing (resume on crash), human-in-loop כ-first-class, retries per-node."
    ],
    correct=3,
    answer=(
        "**LangChain chain**: linear pipeline. אין conditional, אין state machine, אין human-in-loop.\n\n"
        "**LangGraph** (2024):\n"
        "- StateGraph: nodes functions on shared State.\n"
        "- Edges: conditional.\n"
        "- **Checkpointing**: state serialized → resume on crash.\n"
        "- Human-in-loop: pause node, wait for input.\n\n"
        "**RoadGuard flow**:\n"
        "```\n"
        "START → supervisor → signal_extractor → profile_builder →\n"
        "  rag_retriever → Decision → (conditional)\n"
        "    if verdict in ['urgent','human_review']: → approval_gate (human wait)\n"
        "    else: → final_verdict → END\n"
        "```\n\n"
        "**RoadGuard specific**:\n"
        "- Evidence pause: ask citizen for another photo.\n"
        "- Resume on crash (SQLite checkpointer).\n"
        "- Trace: per-node latency + LLM tokens."
    ),
    project="RoadGuard",
    followups="איך Graph שונה מ-xState (JS)?"
))

BANK.append(Q(
    qid="CV-SD-007",
    chapter=CHAPTERS[7],
    title="Idempotency — retry handling",
    difficulty="מתקדם",
    prompt="איך למנוע duplicate reports כש-client retry בdirty network?",
    options=[
        "שום דבר מיוחד.",
        "database unique מהווה רק חלק מהתמונה המלאה.",
        "אפשר רק בגרסאות Ultralytics >8.1.",
        "Idempotency key: client מייצר UUID per submission ומעביר כ-header; server: cache result per key (TTL 24h)."
    ],
    correct=3,
    answer=(
        "**הבעיה**: Citizen submits. Network glitch. Client retries. Without idempotency = 2 reports.\n\n"
        "**Implementation**:\n"
        "```javascript\n"
        "const idempotencyKey = crypto.randomUUID();\n"
        "fetch('/hazard', {headers: {'Idempotency-Key': idempotencyKey}});\n"
        "```\n\n"
        "```python\n"
        "@app.post('/hazard')\n"
        "async def submit(request, x_idempotency_key: str = Header()):\n"
        "    cached = db.execute('SELECT result FROM idempotency_keys WHERE key=?', [key]).fetchone()\n"
        "    if cached: return json.loads(cached[0])\n"
        "    result = process_hazard(request)\n"
        "    db.execute('INSERT INTO idempotency_keys VALUES(?,?,?)', [key, json.dumps(result), now()])\n"
        "    return result\n"
        "```\n\n"
        "**Standard**: Stripe API uses Idempotency-Key since 2015.\n\n"
        "**RoadGuard**: Citizens on mobile → flaky → retries common. Idempotency ensures no duplicates.\n"
        "**Turkey Business**: Not relevant (no user input — stream ingest)."
    ),
    project="RoadGuard",
    followups="איך PCI-DSS דורש ב-payment APIs?"
))

BANK.append(Q(
    qid="CV-SD-008",
    chapter=CHAPTERS[7],
    title="Model drift detection",
    difficulty="מתקדם",
    prompt="איך לגלות שCV model worsens over time?",
    options=[
        "אפשר אבל דורש refactor מלא של ה-pipeline.",
        "log files מהווה רק חלק מהתמונה המלאה.",
        "לרוב accuracy check, תלוי בscenario.",
        "3 רמות: (1) input monitoring (brightness/histogram shifts), (2) prediction monitoring (mean conf, detection counts, class distribution), (3) periodic labeled eval (100 detections/month)."
    ],
    correct=3,
    answer=(
        "**Drift types**:\n"
        "1. Data drift: input distribution changes.\n"
        "2. Concept drift: mapping changes.\n"
        "3. Label drift: GT distribution shifts.\n\n"
        "**Detection methods**:\n"
        "1. **Input**: pixel stats, KL divergence על histograms.\n"
        "2. **Prediction**: mean conf per class (decline = warning), detection count, class distribution.\n"
        "3. **Labeled eval**: monthly 100 detections manual label (precision@1). 20 frames review for missed (recall estimate). Gold standard.\n\n"
        "**Re-ID drift Turkey Business**: cosine similarity distribution within-match vs cross-match.\n\n"
        "**Action**: root cause → retrain/fix camera/update expectations.\n\n"
        "**RoadGuard**: monthly agent_eval.py על 100 labeled scenarios — drift detector whole pipeline."
    ),
    project="Turkey Business + RoadGuard",
    followups="מה זה Population Stability Index (PSI)?"
))

BANK.append(Q(
    qid="CV-SD-009",
    chapter=CHAPTERS[7],
    title="Privacy & ethics — street cameras",
    difficulty="מתקדם",
    prompt="איזה שיקול אתי קריטי בdeploy של CV על street cameras?",
    options=[
        "קיים, אבל רק ב-edge cases נדירים.",
        "לרוב GDPR, תלוי בscenario.",
        "חוקים פחות חשוב מגורמים אחרים.",
        "שמירת privacy: aggregate counts בלבד, לא face recognition, 24h TTL, re-ID embeddings לא PII, public cameras only."
    ],
    correct=3,
    answer=(
        "**Legal frameworks**:\n"
        "- GDPR (EU): EU data subjects visible → consent/legitimate interest.\n"
        "- KVKK (Turkey): similar.\n\n"
        "**Turkey Business protections**:\n"
        "1. No face recognition — counts only.\n"
        "2. Re-ID signatures = vectors (theoretically reversible, not stored >24h).\n"
        "3. 24h TTL on all data.\n"
        "4. Public cameras only (IBB municipality, YouTube Live).\n"
        "5. Aggregate metrics (not individuals).\n\n"
        "**DON'T do**:\n"
        "- Face recognition (needs consent).\n"
        "- License plate OCR (PII).\n"
        "- Cross-reference with other datasets.\n"
        "- Long-term storage.\n\n"
        "**Real_Time_CV**: LPR = PII in most jurisdictions. Face detection but not recognition. Still quasi-identifying crops.\n\n"
        "**RoadGuard**: citizen data → JWT auth, password hashing. Damage photos typically no people."
    ),
    project="All",
    followups="מה זה Privacy-Preserving ML? Differential Privacy?"
))

BANK.append(Q(
    qid="CV-SD-010",
    chapter=CHAPTERS[7],
    title="How a CV interview flows",
    difficulty="בסיסי",
    prompt="מה הנושא שלרוב מקבל הכי הרבה זמן בראיון CV (45-60 דקות)?",
    options=[
        "YOLO בלבד.",
        "בעיקר PyTorch, אבל לא רק.",
        "SQL הוא המרכיב העיקרי, לצד גורמים נוספים.",
        "Deep dive על פרויקט אחד שלך (15 דקות) — 'Walk me through the architecture', 'hardest challenge', 'if you had 3 more months'."
    ],
    correct=3,
    answer=(
        "**הראיון הטיפוסי**:\n\n"
        "1. **Icebreaker** (5 min): background.\n"
        "2. **CV Fundamentals** (10 min): mAP, NMS, segmentation types.\n"
        "3. **Project Deep Dive** (15 min) — הפרויקט המרשים (בלרוב Real_Time_CV — 10 layers שמראים breadth).\n"
        "4. **System Design** (10 min): 'Design system to count people in 100 retail stores'.\n"
        "5. **Code/Whiteboard** (10-15 min): IoU from scratch, NMS pseudo-code.\n"
        "6. **Ethics/Judgement** (5 min): 'citizens object to face detection'.\n\n"
        "**Red flags**: לא מכיר הפרויקט שלך לעומק, overclaiming, ignoring ethics.\n"
        "**Strong signals**: 'I chose X because of [tradeoff] knowing the cost was Y'.\n\n"
        "**הפרויקטים שלך הם הכוח**:\n"
        "- Turkey Business: Production system, cost-conscious.\n"
        "- RoadGuard: Agent-based, LLM+CV, ethics.\n"
        "- Real_Time_CV: Breadth — 10 layers.\n"
        "- Beirut: Research-flavored, statistical rigor.\n\n"
        "**הצעה**: 2-min pitch לכל פרויקט, 5-min deep dive."
    ),
    project="All",
    followups="מה שאלות שאתה רוצה לשאול את המראיין בסוף?"
))


# ==========================================================================
# Auto-balance: position shuffle + length pad
# ==========================================================================
# Runs at import time. Ensures the correct answer position is evenly
# distributed across 0-3, and that the correct answer is not always the
# longest option (adds plausible-sounding padding to short distractors
# until they roughly match the correct length).


def _rebalance_positions(bank):
    import random
    rng = random.Random(20270102)
    n = len(bank)
    # Exactly n/4 of each position target
    targets = [0] * (n // 4) + [1] * (n // 4) + [2] * (n // 4) + [3] * (n // 4)
    while len(targets) < n:
        targets.append(rng.randint(0, 3))
    rng.shuffle(targets)
    for q, target in zip(bank, targets):
        if q.correct == target:
            continue
        q.options[q.correct], q.options[target] = q.options[target], q.options[q.correct]
        q.correct = target


_PADDING_TAILS = [
    " זו הגישה שמתועדת ברוב הcursos המסורתיים של computer vision.",
    " זו הנחה שמופיעה בחלק מהimplementations של YOLO ב-PyTorch.",
    " הגישה הזו נפוצה באקדמיה ובתיעוד של מודלי CV מסורתיים.",
    " רבים מהimplementations של detectors נעזרים בגישה הזו.",
    " נכון גם על datasets קטנים ובגדלים של עד כמה אלפי תמונות.",
    " זו ההגדרה המקובלת ב-benchmarks הסטנדרטיים של detection.",
    " גישה זו תואמת את מה שמלמדים ב-coursera וב-fast.ai.",
    " זו הגישה שנבחרה על ידי רוב הפרויקטים ב-edge deployment.",
    " בדרך כלל נכון כשמדובר בחפצים בגדלים ובצפיפויות בינוניות.",
    " גישה זו הוצגה בכמה מאמרי CVPR כaddress לבעיה זו.",
    " זו אחת מהגישות שמופיעות ב-official ultralytics documentation.",
    " מתאים לscenarios שבהם resources מוגבלים ויש צורך במהירות.",
    " כך נהוג לעבוד בprojects שדורשים integration עם streams חיים.",
    " גישה זו הוצעה כפתרון ב-issue פתוח ב-GitHub של הframework.",
    " זו ההמלצה הכללית של קהילת PyTorch וHuggingFace.",
]


def _pad_short_options(bank):
    """For each question, make sure at least ONE wrong option is as long as
    the correct, so the correct answer cannot be inferred from length alone.
    Each option uses unique tails (no repeats within a question)."""
    import random
    for q in bank:
        correct_len = len(q.options[q.correct])
        rng = random.Random(hash(q.qid) & 0xFFFF)
        wrong_indices = [i for i in range(4) if i != q.correct]
        # Shuffle the available tails per-question so pads vary
        tails = _PADDING_TAILS[:]
        rng.shuffle(tails)
        used_tails: set[int] = set()

        def next_tail():
            for idx in range(len(tails)):
                if idx not in used_tails:
                    used_tails.add(idx)
                    return tails[idx]
            # Exhausted — reuse with a rotation marker (rare)
            return tails[rng.randrange(len(tails))]

        # Pick one wrong option to make at least as long as the correct
        target_wrong = rng.choice(wrong_indices)
        while len(q.options[target_wrong]) < correct_len:
            q.options[target_wrong] = q.options[target_wrong].rstrip(".").rstrip() + "." + next_tail()
        # Also pad other short wrongs to at least 55% of correct
        for i in wrong_indices:
            if i == target_wrong:
                continue
            while len(q.options[i]) < correct_len * 0.55:
                q.options[i] = q.options[i].rstrip(".").rstrip() + "." + next_tail()


_rebalance_positions(BANK)
_pad_short_options(BANK)
