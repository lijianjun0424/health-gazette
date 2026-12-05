# -*- coding: utf-8 -*-
"""
Global Health Gazette generator.
Data-driven: ARTICLES holds this edition's content. The renderer emits a
self-contained, newspaper-styled HTML with sentence-by-sentence bilingual text.
"""
import os, html, datetime, json
try:
    from glossary import GLOSS
except Exception:
    GLOSS = {}

ISSUE = "002"
EDITION_DATE_EN = "SATURDAY, DECEMBER 5, 2026"
EDITION_DATE_ZH = "2026年12月5日 · 星期六"

# ---- Content model ---------------------------------------------------------
# block types:
#   {"t":"h2","en":..,"zh":..}
#   {"t":"p","s":[[en,zh], ...]}          # paragraph of sentence pairs
#   {"t":"ul","i":[[en,zh], ...]}         # bullet list of pairs
#   {"t":"note","en":..,"zh":..}          # small note / caption

ARTICLES = []

ARTICLES.append({
    "category":"心理健康", "category_en":"Mental Health",
    "source":"U.S. National Institute of Mental Health (NIMH)",
    "title_en":"Depression", "title_zh":"抑郁症",
    "date":"Last reviewed December 2024",
    "url":"https://www.nimh.nih.gov/health/topics/depression",
    "highlights":[
        ("Depression can cause severe symptoms that affect how you feel, think, and handle daily activities.",
         "抑郁症会引发严重症状，影响你的感受、思维方式和处理日常活动的能力。"),
        ("It is an illness that can affect anyone, regardless of age, race, income, culture, or education.",
         "它是一种可能影响任何人的疾病，无论年龄、种族、收入、文化或教育程度。"),
        ("Depression is one of the most common mental disorders in the United States.",
         "抑郁症是美国最常见的精神障碍之一。"),
    ],
    "blocks":[
        {"t":"h2","en":"What is depression?","zh":"什么是抑郁症？"},
        {"t":"p","dropcap":True,"s":[
            ("Everyone feels sad or low sometimes, but these feelings usually pass with time.",
             "每个人都有情绪低落或悲伤的时候，但这些感受通常会随时间消散。"),
            ("Depression (also called major depressive disorder or clinical depression) is different.",
             "抑郁症（也称重度抑郁障碍或临床抑郁症）则不同。"),
            ("It can cause severe symptoms that affect how you feel, think, and handle daily activities, such as sleeping, eating, or working.",
             "它可能引发严重症状，影响你的感受、思维方式以及处理睡眠、饮食或工作等日常活动的能力。"),
            ("It is an illness that can affect anyone—regardless of age, race, income, culture, or education.",
             "它是一种可能影响任何人的疾病——无论年龄、种族、收入、文化或教育程度。"),
            ("Research suggests that genetic, biological, environmental, and psychological factors play a role in depression.",
             "研究表明，遗传、生物、环境和心理因素都在抑郁症中发挥作用。"),
        ]},
        {"t":"h2","en":"Why is NIMH studying depression?","zh":"NIMH 为什么要研究抑郁症？"},
        {"t":"p","s":[
            ("Depression is one of the most common mental disorders in the United States.",
             "抑郁症是美国最常见的精神障碍之一。"),
            ("The symptoms range from mild to severe and can disrupt a person's ability to carry out everyday activities.",
             "其症状从轻微到严重不等，会扰乱一个人进行日常活动的能力。"),
            ("It is linked to increased health care costs and other health conditions like heart disease and diabetes.",
             "它与医疗成本上升以及心脏病和糖尿病等其他健康问题相关联。"),
            ("It is also a risk factor for suicidal thoughts and behaviors.",
             "它也是自杀念头和行为的风险因素。"),
        ]},
        {"t":"h2","en":"How is NIMH research addressing this critical topic?","zh":"NIMH 的研究如何应对这一重大课题？"},
        {"t":"p","s":[
            ("NIMH is funding and conducting research to learn more about what causes depression, how it affects the brain, and how to treat it effectively.",
             "NIMH 正在资助并开展研究，以深入了解抑郁症的成因、它如何影响大脑，以及如何有效治疗。"),
            ("We're working to improve existing treatments like medications, talk therapy (including telehealth and online options), and brain stimulation therapy.",
             "我们正致力于改进现有疗法，如药物、谈话治疗（包括远程医疗和在线选项）以及脑刺激疗法。"),
            ("We're investigating ways to identify which treatment will work best for a specific person and tailor treatments based on a person's unique characteristics and traits.",
             "我们正在探索方法，以确定哪种疗法对特定个体最有效，并根据个人的独特特征和特质量身定制治疗方案。"),
            ("We're supporting research to develop and test therapies for people with treatment-resistant depression who don't improve after trying multiple treatment options.",
             "我们支持研究，为尝试多种治疗方案后仍无改善的难治性抑郁症患者开发和测试疗法。"),
            ("We are also exploring new methods to prevent and treat depression and improve the delivery of care for people living with depression.",
             "我们还在探索预防和治疗抑郁症的新方法，并改善抑郁症患者的医疗服务提供。"),
        ]},
        {"t":"note","en":"If you or someone you know is struggling or having thoughts of suicide, call or text the 988 Suicide & Crisis Lifeline at 988.",
         "zh":"如果你或你认识的人正陷入困境或有自杀念头，请拨打或发短信至 988 自杀与危机热线。"},
    ],
})

ARTICLES.append({
    "category":"人体健康", "category_en":"Physical Health",
    "source":"American Heart Association (AHA)",
    "title_en":"What is High Blood Pressure?", "title_zh":"什么是高血压？",
    "date":"Last reviewed August 14, 2025",
    "url":"https://www.heart.org/en/health-topics/high-blood-pressure/the-facts-about-high-blood-pressure",
    "highlights":[
        ("High blood pressure can lead to other serious problems such as heart attack and stroke.",
         "高血压会导致其他严重问题，如心脏病发作和中风。"),
        ("Nearly half of U.S. adults have high blood pressure. Many don't even know they have it.",
         "近一半的美国成年人患有高血压。许多人甚至不知道自己患有高血压。"),
        ("The only way to know you have high blood pressure is to have your blood pressure checked.",
         "知道自己是否患有高血压的唯一方法是检查血压。"),
    ],
    "blocks":[
        {"t":"h2","en":"Quick facts","zh":"快速事实"},
        {"t":"ul","i":[
            ("High blood pressure can lead to serious health problems.",
             "高血压会导致严重的健康问题。"),
            ("It's important to have your blood pressure measured and to understand what your numbers mean.",
             "测量血压并理解你的血压数值意味着什么，这很重要。"),
        ]},
        {"t":"h2","en":"What is high blood pressure?","zh":"什么是高血压？"},
        {"t":"p","dropcap":True,"s":[
            ("High blood pressure is also known as hypertension.",
             "高血压也被称为 hypertension（血压过高）。"),
            ("It happens when the force of your blood pushing against the walls of your blood vessels is too high.",
             "当血液冲击血管壁的力量过高时，就会发生高血压。"),
            ("High blood pressure can lead to other serious problems such as heart attack and stroke.",
             "高血压可导致其他严重问题，如心脏病发作和中风。"),
            ("It can affect all age groups: children, young adults, adults and older adults.",
             "它可能影响所有年龄段：儿童、年轻人、成年人和老年人。"),
        ]},
        {"t":"h2","en":"Know your blood pressure numbers","zh":"了解你的血压数值"},
        {"t":"p","s":[
            ("Nearly half of U.S. adults have high blood pressure.",
             "近一半的美国成年人患有高血压。"),
            ("Many don't even know they have it.",
             "许多人甚至不知道自己患有高血压。"),
            ("The only way to know you have high blood pressure is to have your blood pressure checked.",
             "知道自己是否患有高血压的唯一方法是检查血压。"),
            ("A diagnosis of high blood pressure will need to be made by a healthcare professional.",
             "高血压的诊断需要由医疗专业人员进行。"),
        ]},
        {"t":"h2","en":"Blood pressure and the circulatory system","zh":"血压与循环系统"},
        {"t":"p","s":[
            ("Your tissues and organs need the blood your circulatory system carries through the body.",
             "你的组织和器官需要循环系统输送到全身的血液。"),
            ("Your heartbeat makes this happen by pushing blood through the blood vessels.",
             "你的心跳通过推动血液流经血管来实现这一点。"),
            ("These vessels include arteries, veins and capillaries.",
             "这些血管包括动脉、静脉和毛细血管。"),
            ("Blood pressure is the result of two forces.",
             "血压是两种力量共同作用的结果。"),
            ("The first force (systolic pressure) happens as blood pumps out of the heart and into the arteries.",
             "第一种力量（收缩压）产生于血液从心脏泵出并进入动脉时。"),
            ("The second force (diastolic pressure) is created as the heart rests between heart beats.",
             "第二种力量（舒张压）产生于心脏在两次心跳之间休息时。"),
        ]},
        {"t":"h2","en":"The damage starts in your arteries and heart","zh":"损害始于动脉和心脏"},
        {"t":"p","s":[
            ("When blood pressure is high for too long, it can damage the walls of blood vessels, causing them to develop tiny tears.",
             "当血压长期过高时，会损伤血管壁，使其出现微小撕裂。"),
            ("To fix these damaged areas, the body sends special cells that stick to the site.",
             "为了修复这些受损部位，身体会派出特殊细胞黏附在损伤处。"),
            ("Over time, substances such as cholesterol and fats may also build up at these damaged spots, forming plaque.",
             "随着时间推移，胆固醇和脂肪等物质也可能在这些受损处堆积，形成斑块。"),
            ("As plaque slowly builds, it can make the inside of the arteries narrower.",
             "随着斑块慢慢堆积，会使动脉内部变窄。"),
            ("This narrowing can block the flow of blood, further increasing blood pressure.",
             "这种变窄会阻碍血流，进一步升高血压。"),
        ]},
        {"t":"h2","en":"High blood pressure is a 'silent killer'","zh":"高血压是「沉默的杀手」"},
        {"t":"ul","i":[
            ("Most of the time there are no obvious symptoms.",
             "大多数时候没有明显症状。"),
            ("Certain physical traits and lifestyle choices can raise your risk of high blood pressure.",
             "某些身体特征和生活方式选择会提高你患高血压的风险。"),
            ("Untreated high blood pressure can cause heart attack, stroke and other health threats.",
             "未经治疗的高血压会导致心脏病发作、中风和其他健康威胁。"),
        ]},
        {"t":"h2","en":"Preventing and managing high blood pressure","zh":"预防和管理高血压"},
        {"t":"p","s":[
            ("It's best to avoid high blood pressure altogether.",
             "最好能完全避免高血压。"),
            ("Healthy lifestyle choices such as not smoking, eating a healthy diet and being physically active can help.",
             "健康的生活方式选择，如不吸烟、健康饮食和积极运动，会有所帮助。"),
            ("If you have high blood pressure, work with your healthcare professional to control it.",
             "如果你患有高血压，请与医疗专业人员合作控制它。"),
            ("This may mean taking medications in addition to making healthy lifestyle changes.",
             "这可能意味着除改变健康生活方式外，还需要服药。"),
            ("Controlling your blood pressure will help you live a longer, healthier life.",
             "控制血压将帮助你活得更长久、更健康。"),
        ]},
    ],
})

ARTICLES.append({
    "category":"生活健康", "category_en":"Lifestyle Health",
    "source":"World Health Organization (WHO)",
    "title_en":"Tobacco and nicotine", "title_zh":"烟草与尼古丁",
    "date":"Fact sheet · 26 June 2026",
    "url":"https://www.who.int/news-room/fact-sheets/detail/tobacco",
    "highlights":[
        ("Tobacco damages nearly every organ in the body, causing cancer, heart disease, stroke, lung disease and premature death.",
         "烟草损害人体几乎所有器官，导致癌症、心脏病、中风、肺部疾病和过早死亡。"),
        ("Tobacco kills more than 7 million people each year, including over 1.6 million non-smokers exposed to second-hand smoke.",
         "烟草每年导致超过 700 万人死亡，其中包括 160 多万接触二手烟的非吸烟者。"),
        ("All forms of tobacco use are harmful, and there is no safe level of exposure.",
         "所有形式的烟草使用都是有害的，不存在安全的暴露水平。"),
    ],
    "blocks":[
        {"t":"h2","en":"Key facts","zh":"关键事实"},
        {"t":"ul","i":[
            ("Tobacco damages nearly every organ in the body, causing cancer, heart disease, stroke, lung disease, reduced fertility, weakened immunity and premature death.",
             "烟草损害人体几乎所有器官，导致癌症、心脏病、中风、肺部疾病、生育能力下降、免疫力减弱和过早死亡。"),
            ("Tobacco kills more than 7 million people each year, including over 1.6 million non-smokers who are exposed to second-hand smoke.",
             "烟草每年导致超过 700 万人死亡，其中包括 160 多万接触二手烟的非吸烟者。"),
            ("All forms of tobacco use are harmful, and there is no safe level of exposure.",
             "所有形式的烟草使用都是有害的，不存在安全的暴露水平。"),
            ("Around 80% of the world's 1.2 billion tobacco users live in low- and middle-income countries.",
             "全球 12 亿烟草使用者中，约 80% 生活在低收入和中等收入国家。"),
            ("Nicotine is highly addictive and harmful, particularly for children, adolescents and young adults whose brains are still developing.",
             "尼古丁具有高度成瘾性且有害，尤其对大脑仍在发育的儿童、青少年和年轻人。"),
        ]},
        {"t":"h2","en":"Overview","zh":"概览"},
        {"t":"p","dropcap":True,"s":[
            ("The tobacco epidemic is one of the biggest public health threats the world has ever faced.",
             "烟草流行是世界有史以来面临的最大公共卫生威胁之一。"),
            ("It is responsible for over 7 million deaths annually as well as disability and long-term suffering from tobacco-related diseases.",
             "它每年造成超过 700 万人死亡，并导致与烟草相关疾病带来的残疾和长期痛苦。"),
            ("Tobacco use is a major risk factor for cardiovascular and respiratory diseases, over 20 different types or subtypes of cancer, and many other debilitating health conditions.",
             "烟草使用是心血管疾病、呼吸系统疾病、20 多种不同类型或亚型的癌症以及许多其他致残性疾病的主要风险因素。"),
            ("All forms of tobacco use are harmful, and there is no safe level of exposure to tobacco.",
             "所有形式的烟草使用都是有害的，不存在安全的烟草暴露水平。"),
            ("Cigarette smoking is the most common form of tobacco use worldwide.",
             "吸烟是全球最常见的烟草使用形式。"),
        ]},
        {"t":"h2","en":"Nicotine and young people","zh":"尼古丁与年轻人"},
        {"t":"p","s":[
            ("Nicotine is highly addictive and harmful, particularly for children, adolescents and young adults whose brains are still developing.",
             "尼古丁具有高度成瘾性且有害，尤其对大脑仍在发育的儿童、青少年和年轻人。"),
            ("Nicotine exposure during adolescence can affect brain development, including impacts on attention and learning.",
             "青少年时期的尼古丁暴露会影响大脑发育，包括对注意力和学习的影响。"),
            ("Early nicotine use can increase the likelihood of long-term dependence and future use of other nicotine and tobacco products.",
             "过早使用尼古丁会增加长期依赖以及日后使用其他尼古丁和烟草制品的可能性。"),
            ("Nicotine use also increases cardiovascular risk.",
             "使用尼古丁还会增加心血管风险。"),
        ]},
        {"t":"h2","en":"Second-hand smoke kills","zh":"二手烟致命"},
        {"t":"p","s":[
            ("There is no safe level of exposure to second-hand tobacco smoke.",
             "接触二手烟草烟雾不存在安全水平。"),
            ("Second-hand smoke causes serious cardiovascular and respiratory diseases, including coronary heart disease and lung cancer.",
             "二手烟会导致严重的心血管和呼吸系统疾病，包括冠心病和肺癌。"),
            ("It kills more than 1.6 million people prematurely every year.",
             "它每年导致超过 160 万人过早死亡。"),
        ]},
        {"t":"h2","en":"Tobacco users need help to quit","zh":"烟草使用者需要戒烟帮助"},
        {"t":"p","s":[
            ("Among smokers who are aware of the dangers of tobacco, most want to quit.",
             "在认识到烟草危害的吸烟者中，大多数都想戒烟。"),
            ("On average, across countries where the Global Adult Tobacco Survey has been conducted, over 60% of smokers indicated that they intend to quit.",
             "平均而言，在开展过全球成人烟草调查的国家中，超过 60% 的吸烟者表示打算戒烟。"),
            ("Counselling and medication can more than double a tobacco user's chance of successful quitting.",
             "咨询和药物能使烟草使用者成功戒烟的机会增加一倍以上。"),
        ]},
        {"t":"note","en":"All forms of tobacco use are harmful, and there is no safe level of exposure to tobacco.",
         "zh":"所有形式的烟草使用都是有害的，不存在安全的烟草暴露水平。"},
    ],
})

ARTICLES.append({
    "category":"人体健康", "category_en":"Physical Health",
    "source":"U.S. Centers for Disease Control and Prevention (CDC)",
    "title_en":"Type 2 Diabetes", "title_zh":"2 型糖尿病",
    "date":"May 15, 2024",
    "url":"https://www.cdc.gov/diabetes/about/about-type-2-diabetes.html",
    "highlights":[
        ("About 1 in 8 Americans has diabetes, and most have type 2.",
         "约八分之一的美国人患有糖尿病，其中大多数为 2 型。"),
        ("More children, teens, and young adults are developing type 2 diabetes than in the past.",
         "相比过去，越来越多的儿童、青少年和年轻人患上 2 型糖尿病。"),
        ("Type 2 diabetes can be prevented or delayed with lifestyle changes.",
         "通过改变生活方式可以预防或延缓 2 型糖尿病。"),
    ],
    "blocks":[
        {"t":"h2","en":"Overview","zh":"概览"},
        {"t":"p","dropcap":True,"s":[
            ("More than 40 million Americans have diabetes (about 1 in 8), and about 90% to 95% of them have type 2 diabetes.",
             "超过 4000 万美国人患有糖尿病（约八分之一），其中约 90% 至 95% 为 2 型糖尿病。"),
            ("Type 2 diabetes most often develops in people 45 or older, but more and more children, teens, and young adults are also developing it.",
             "2 型糖尿病最常在 45 岁或以上的人群中发病，但越来越多的儿童、青少年和年轻人也在患病。"),
        ]},
        {"t":"h2","en":"Symptoms","zh":"症状"},
        {"t":"p","s":[
            ("Type 2 diabetes symptoms often develop over several years and can go on for a long time without being noticed.",
             "2 型糖尿病的症状往往在数年间逐渐出现，可能长期不被察觉。"),
            ("Sometimes there aren't any noticeable symptoms at all.",
             "有时根本没有任何明显症状。"),
        ]},
        {"t":"h2","en":"Risk factors","zh":"风险因素"},
        {"t":"p","s":[
            ("You're at risk for type 2 diabetes if you have prediabetes or overweight.",
             "如果你有糖尿病前期或超重，就处于 2 型糖尿病的风险之中。"),
            ("You're also at risk if you're 45 or older or have a parent, brother, or sister with type 2 diabetes.",
             "如果你年满 45 岁，或父母、兄弟姐妹患有 2 型糖尿病，也处于风险之中。"),
            ("You can prevent or delay type 2 diabetes with proven lifestyle changes.",
             "你可以通过经过验证的生活方式改变来预防或延缓 2 型糖尿病。"),
            ("These include losing weight if you have overweight, eating a healthy diet, and getting regular physical activity.",
             "这些包括：如果超重则减重、健康饮食以及定期进行体育锻炼。"),
        ]},
        {"t":"h2","en":"Causes","zh":"病因"},
        {"t":"p","s":[
            ("Insulin is a hormone made by your pancreas.",
             "胰岛素是由胰腺分泌的一种激素。"),
            ("It acts like a key to let blood sugar into cells in your body for use as energy.",
             "它像一把钥匙，让血糖进入你体内的细胞作为能量使用。"),
            ("If you have type 2 diabetes, cells don't respond normally to insulin.",
             "如果你患有 2 型糖尿病，细胞对胰岛素的反应不正常。"),
            ("This is called insulin resistance.",
             "这被称为胰岛素抵抗。"),
            ("Your pancreas makes more insulin to try to get cells to respond.",
             "你的胰腺会分泌更多胰岛素，试图让细胞做出反应。"),
            ("Over time your pancreas can't keep up, and your blood sugar rises.",
             "随着时间推移，你的胰腺无法跟上，血糖随之升高。"),
            ("High blood sugar is damaging to the body.",
             "高血糖会损害身体。"),
            ("It can cause other serious health problems, such as heart disease, vision loss, and kidney disease.",
             "它会导致其他严重健康问题，如心脏病、视力丧失和肾脏疾病。"),
        ]},
        {"t":"h2","en":"Managing diabetes","zh":"管理糖尿病"},
        {"t":"p","s":[
            ("Diabetes is managed mostly by you, with support from your health care team, family, and other important people in your life.",
             "糖尿病主要由你自己管理，并得到医疗团队、家人和生活中其他重要人士的支持。"),
            ("You may be able to manage your diabetes with healthy eating and being active.",
             "你可能通过健康饮食和积极运动来控制糖尿病。"),
            ("Or your doctor may prescribe insulin or other diabetes medicines to help manage your blood sugar.",
             "或者医生可能会开具胰岛素或其他糖尿病药物来帮助控制血糖。"),
            ("Ask your doctor how often to check your blood sugar and what your target blood sugar levels should be.",
             "询问医生应多久检查一次血糖，以及你的目标血糖水平应该是多少。"),
            ("Keeping your blood sugar levels close to target will help you prevent or delay diabetes complications.",
             "将血糖水平保持在接近目标值有助于预防或延缓糖尿病并发症。"),
        ]},
        {"t":"note","en":"Stress is a part of life, but it can make managing diabetes harder. Regular physical activity, getting enough sleep, and relaxation exercises can help.",
         "zh":"压力是生活的一部分，但会让糖尿病管理变得更困难。规律的体育活动、充足的睡眠和放松练习会有所帮助。"},
    ],
})

ARTICLES.append({
    "category":"生活健康", "category_en":"Lifestyle Health",
    "source":"World Health Organization (WHO)",
    "title_en":"Alcohol", "title_zh":"酒精",
    "date":"Fact sheet · 28 June 2024",
    "url":"https://www.who.int/news-room/fact-sheets/detail/alcohol",
    "highlights":[
        ("Worldwide, around 2.6 million deaths were caused by alcohol consumption in 2019.",
         "2019 年全球约有 260 万人死亡归因于饮酒。"),
        ("Alcohol consumption is found to play a causal role in more than 200 diseases, injuries and other health conditions.",
         "研究发现，饮酒在 200 多种疾病、伤害和其他健康状况中起因果作用。"),
        ("There is no form of alcohol consumption that is risk-free.",
         "不存在无风险的饮酒形式。"),
    ],
    "blocks":[
        {"t":"h2","en":"Key facts","zh":"关键事实"},
        {"t":"ul","i":[
            ("Alcohol or alcoholic beverages contain ethanol, a psychoactive and toxic substance that can cause dependence.",
             "酒精或含酒精饮料含有乙醇，这是一种可导致依赖的精神活性有毒物质。"),
            ("Worldwide, around 2.6 million deaths were caused by alcohol consumption in 2019.",
             "2019 年全球约有 260 万人死亡由饮酒造成。"),
            ("An estimated 400 million people, or 7% of the world's population aged 15 years and older, lived with alcohol use disorders.",
             "估计有 4 亿人（占全球 15 岁及以上人口的 7%）患有酒精使用障碍。"),
            ("Alcohol consumption, even at low levels can bring health risks, but most alcohol related harms come from heavy episodic or heavy continuous alcohol consumption.",
             "即使少量饮酒也会带来健康风险，但大多数酒精相关危害来自重度间歇性或重度持续性饮酒。"),
        ]},
        {"t":"h2","en":"Overview","zh":"概览"},
        {"t":"p","dropcap":True,"s":[
            ("Alcohol and alcoholic beverages contain ethanol, which is a psychoactive and toxic substance with dependence-producing properties.",
             "酒精和含酒精饮料含有乙醇，这是一种具有依赖性的精神活性有毒物质。"),
            ("Alcohol has been widely used in many cultures for centuries, but it is associated with significant health risks and harms.",
             "酒精在许多文化中被广泛使用数百年，但它与重大的健康风险和危害相关。"),
            ("Worldwide, 2.6 million deaths were attributable to alcohol consumption in 2019, of which 2 million were among men and 0.6 million among women.",
             "2019 年全球有 260 万人死亡归因于饮酒，其中 200 万为男性，60 万为女性。"),
            ("People of younger age (20–39 years) are disproportionately affected by alcohol consumption.",
             "较年轻的人群（20–39 岁）受到饮酒的影响尤为严重。"),
            ("There has been some progress; from 2010 to 2019, the number of alcohol-attributable deaths per 100 000 people decreased by 20.2% globally.",
             "取得了一些进展：从 2010 年到 2019 年，全球每 10 万人中归因于酒精的死亡人数下降了 20.2%。"),
        ]},
        {"t":"h2","en":"Health risks of alcohol use","zh":"饮酒的健康风险"},
        {"t":"p","s":[
            ("Alcohol consumption is found to play a causal role in more than 200 diseases, injuries and other health conditions.",
             "研究发现，饮酒在 200 多种疾病、伤害和其他健康状况中发挥因果作用。"),
            ("Drinking alcohol is associated with risks of developing noncommunicable diseases such as liver diseases, heart diseases, and different types of cancers.",
             "饮酒与患肝病、心脏病和不同类型癌症等非传染性疾病的风险相关。"),
            ("It is also associated with mental health and behavioural conditions such as depression, anxiety and alcohol use disorders.",
             "它还与抑郁、焦虑和酒精使用障碍等心理健康和行为问题相关。"),
            ("Alcohol is an established carcinogen and alcohol consumption increases the risk of several cancers, including breast, liver, head and neck, oesophageal and colorectal cancers.",
             "酒精是公认的致癌物，饮酒会增加多种癌症的风险，包括乳腺癌、肝癌、头颈癌、食道癌和结直肠癌。"),
        ]},
        {"t":"h2","en":"Harm to others","zh":"对他人的伤害"},
        {"t":"p","s":[
            ("Alcohol consumption also causes significant harm to others, not just to the person consuming alcohol.",
             "饮酒不仅对饮酒者本人造成严重伤害，也会伤害他人。"),
            ("In 2019, of a total of 298 000 deaths from alcohol-related road crashes, 156 000 deaths were caused by someone else's drinking.",
             "2019 年，在 29.8 万起与酒精相关的道路交通事故死亡中，有 15.6 万起是由他人饮酒造成的。"),
            ("Other injuries, intentional or unintentional, include falls, drowning, burns, sexual assault, intimate partner violence and suicide.",
             "其他伤害（有意或无意）包括跌倒、溺水、烧伤、性侵犯、亲密伴侣暴力和自杀。"),
        ]},
        {"t":"h2","en":"Factors affecting alcohol-related harm","zh":"影响酒精相关危害的因素"},
        {"t":"p","s":[
            ("There is no form of alcohol consumption that is risk-free.",
             "不存在无风险的饮酒形式。"),
            ("Even low levels of alcohol consumption carry some risks and can cause harm.",
             "即使少量饮酒也存在一定风险并可能造成伤害。"),
            ("The level of risk depends on several factors, including the amount consumed, frequency of drinking, and the health status of the individual.",
             "风险程度取决于多个因素，包括饮酒量、饮酒频率以及个人的健康状况。"),
            ("Most alcohol related harms come from heavy episodic or heavy continuous alcohol consumption.",
             "大多数酒精相关危害来自重度间歇性或重度持续性饮酒。"),
        ]},
        {"t":"note","en":"By working together, with due diligence and protection from conflicts of interest, the negative health and social consequences of alcohol can be effectively reduced.",
         "zh":"通过共同努力、尽职调查并防范利益冲突，可以有效减少酒精带来的负面健康和社会后果。"},
    ],
})

_WORD_RE = None

def render_en(text):
    """把英文文本切成可点击查词 span；保留标点、空格与原文。"""
    global _WORD_RE
    if _WORD_RE is None:
        import re
        _WORD_RE = re.compile(r"[A-Za-z][A-Za-z'’\-]*[A-Za-z]|[A-Za-z]")
    out, last = [], 0
    for m in _WORD_RE.finditer(text):
        if m.start() > last:
            out.append(html.escape(text[last:m.start()]))
        word = m.group(0)
        key = word.lower().replace("’", "'")
        gloss = GLOSS.get(key, "")
        out.append('<span class="wd" data-w="%s" data-g="%s">%s</span>' % (
            html.escape(key, quote=True), html.escape(gloss, quote=True), html.escape(word)))
        last = m.end()
    if last < len(text):
        out.append(html.escape(text[last:]))
    return "".join(out)


def render_block(b):
    t = b["t"]
    if t == "h2":
        return (f'<h2 class="subhead"><span class="en">{render_en(b["en"])}</span>'
                f'<span class="zh">{html.escape(b["zh"])}</span></h2>')
    if t == "p":
        parts = []
        for en, zh in b["s"]:
            parts.append(
                '<div class="sent">'
                f'<p class="en">{render_en(en)}</p>'
                f'<p class="zh">{html.escape(zh)}</p>'
                '</div>')
        first = ' dropcap' if b.get("dropcap") else ''
        return f'<div class="para{first}">' + "".join(parts) + '</div>'
    if t == "ul":
        items = []
        for en, zh in b["i"]:
            items.append(
                '<li><div class="sent">'
                f'<p class="en">{render_en(en)}</p>'
                f'<p class="zh">{html.escape(zh)}</p>'
                '</div></li>')
        return '<ul class="blist">' + "".join(items) + '</ul>'
    if t == "note":
        return (f'<p class="note"><span class="en">{render_en(b["en"])}</span>'
                f'<span class="zh">{html.escape(b["zh"])}</span></p>')
    return ""


def render_article(a, idx):
    highlights = "".join(
        f'<li><span class="en">{render_en(en)}</span>'
        f'<span class="zh">{html.escape(zh)}</span></li>'
        for en, zh in a["highlights"])
    blocks = "".join(render_block(b) for b in a["blocks"])
    return f'''
    <article class="story" id="a{idx}">
      <div class="cat-ribbon"><span class="cat-zh">{html.escape(a["category"])}</span>
        <span class="cat-en">{html.escape(a["category_en"])}</span></div>
      <h3 class="story-title">
        <span class="en">{render_en(a["title_en"])}</span>
        <span class="zh">{html.escape(a["title_zh"])}</span>
      </h3>
      <p class="byline">来源 / Source: <b>{html.escape(a["source"])}</b>
        &nbsp;·&nbsp; {html.escape(a["date"])}
        &nbsp;·&nbsp; <a href="{html.escape(a["url"])}" target="_blank" rel="noopener">原文链接 ↗</a></p>
      <div class="highlight">
        <div class="hl-title">要点速览 <span>AT A GLANCE</span></div>
        <ul>{highlights}</ul>
      </div>
      <div class="body">{blocks}</div>
    </article>'''


def render_index(articles):
    rows = []
    for i, a in enumerate(articles, 1):
        rows.append(
            f'<li><span class="num">{i:02d}</span>'
            f'<span class="ix-zh">{html.escape(a["title_zh"])}</span>'
            f'<span class="ix-en">{html.escape(a["title_en"])}</span>'
            f'<span class="ix-cat">{html.escape(a["category"])}</span></li>')
    return "".join(rows)


def build_html(articles):
    idx = render_index(articles)
    stories = "".join(render_article(a, i) for i, a in enumerate(articles, 1))
    out = HTML_TEMPLATE
    out = out.replace("__GLOSS_JSON__", json.dumps(GLOSS, ensure_ascii=False))
    for key, val in {
        "{issue}": ISSUE,
        "{date_en}": EDITION_DATE_EN,
        "{date_zh}": EDITION_DATE_ZH,
        "{index_rows}": idx,
        "{stories}": stories,
        "{count}": str(len(articles)),
    }.items():
        out = out.replace(key, val)
    return out


HTML_TEMPLATE = r'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>环球健康读报 · Global Health Gazette · 第{issue}期</title>
<style>
  :root{
    --paper:#f6f1e6; --paper2:#efe8d8; --ink:#1b1a17; --ink2:#3a3730;
    --muted:#6d685c; --rule:#8a8372; --accent:#8a2b1f; --hl:#efe6cf;
    --en-serif:"Georgia","Times New Roman",serif;
    --zh-serif:"Songti SC","STSong","SimSun","Noto Serif CJK SC",serif;
  }
  *{box-sizing:border-box;}
  html,body{margin:0;padding:0;}
  body{background:#d8d0bd;color:var(--ink);font-family:var(--en-serif);
       line-height:1.5;-webkit-font-smoothing:antialiased;}
  .sheet{max-width:1000px;margin:26px auto 60px;background:var(--paper);
    padding:34px 46px 50px;box-shadow:0 10px 40px rgba(0,0,0,.28);
    background-image:repeating-linear-gradient(0deg,rgba(0,0,0,.012) 0px,rgba(0,0,0,.012) 1px,transparent 1px,transparent 4px);}

  /* Masthead */
  .masthead{text-align:center;border-top:5px double var(--ink);
    border-bottom:5px double var(--ink);padding:14px 0 12px;}
  .kicker{font-size:11px;letter-spacing:.28em;color:var(--muted);
    text-transform:uppercase;margin-bottom:6px;}
  .paper-name{font-family:var(--zh-serif);font-size:52px;font-weight:700;
    letter-spacing:.12em;margin:0;line-height:1.05;}
  .paper-name-en{font-size:17px;letter-spacing:.34em;text-transform:uppercase;
    margin:8px 0 0;color:var(--ink2);}
  .dateline{display:flex;justify-content:space-between;align-items:center;
    gap:12px;border-bottom:1px solid var(--rule);padding:8px 2px;margin-top:2px;
    font-size:12px;letter-spacing:.08em;color:var(--ink2);}
  .dateline .issue{font-family:var(--zh-serif);color:var(--accent);font-weight:700;}
  .motto{font-family:var(--zh-serif);font-size:12px;color:var(--muted);
    text-align:center;letter-spacing:.15em;padding:9px 0 4px;}

  /* Index */
  .index{border:1px solid var(--rule);padding:12px 18px 14px;margin:14px 0 26px;
    background:var(--paper2);}
  .index h4{font-family:var(--zh-serif);font-size:15px;letter-spacing:.18em;
    margin:0 0 8px;padding-bottom:6px;border-bottom:1px solid var(--rule);}
  .index h4 span{font-family:var(--en-serif);font-size:11px;letter-spacing:.2em;
    color:var(--muted);margin-left:8px;}
  .index ol{list-style:none;margin:0;padding:0;columns:2;column-gap:34px;}
  .index li{display:flex;align-items:baseline;gap:8px;padding:4px 0;
    border-bottom:1px dotted var(--rule);break-inside:avoid;font-size:13px;}
  .index .num{color:var(--accent);font-weight:700;font-size:12px;}
  .index .ix-zh{font-family:var(--zh-serif);font-weight:700;}
  .index .ix-en{color:var(--muted);font-style:italic;font-size:11px;flex:1;}
  .index .ix-cat{font-family:var(--zh-serif);font-size:10px;color:var(--accent);
    border:1px solid var(--accent);padding:0 5px;border-radius:2px;white-space:nowrap;}

  /* Story */
  .story{padding:10px 0 30px;border-bottom:2px solid var(--ink);margin-bottom:26px;}
  .story:last-of-type{border-bottom:none;}
  .cat-ribbon{display:inline-flex;align-items:center;gap:10px;margin-bottom:8px;}
  .cat-zh{font-family:var(--zh-serif);background:var(--accent);color:#fff;
    font-size:12px;letter-spacing:.14em;padding:3px 10px;}
  .cat-en{font-size:10px;letter-spacing:.2em;color:var(--muted);text-transform:uppercase;}
  .story-title{margin:0 0 6px;}
  .story-title .en{display:block;font-size:30px;line-height:1.15;letter-spacing:.01em;}
  .story-title .zh{display:block;font-family:var(--zh-serif);font-size:19px;
    color:var(--ink2);margin-top:4px;font-weight:400;}
  .byline{font-family:var(--zh-serif);font-size:12px;color:var(--muted);
    border-top:1px solid var(--rule);border-bottom:1px solid var(--rule);
    padding:6px 0;margin:10px 0 14px;}
  .byline b{color:var(--ink2);}
  .byline a{color:var(--accent);text-decoration:none;}
  .byline a:hover{text-decoration:underline;}

  .highlight{background:var(--hl);border-left:4px solid var(--accent);
    padding:12px 16px;margin:0 0 18px;}
  .hl-title{font-family:var(--zh-serif);font-weight:700;font-size:14px;
    letter-spacing:.1em;margin-bottom:6px;}
  .hl-title span{font-family:var(--en-serif);font-size:10px;letter-spacing:.2em;
    color:var(--muted);margin-left:6px;}
  .highlight ul{margin:0;padding-left:20px;}
  .highlight li{margin:5px 0;}
  .highlight li .en{display:block;font-size:13.5px;}
  .highlight li .zh{display:block;font-family:var(--zh-serif);font-size:12.5px;color:var(--ink2);}

  .subhead{margin:22px 0 10px;font-size:18px;}
  .subhead .en{display:block;border-bottom:1px solid var(--rule);padding-bottom:3px;}
  .subhead .zh{display:block;font-family:var(--zh-serif);font-size:14px;
    color:var(--muted);font-weight:400;margin-top:3px;}

  .para{margin:0 0 14px;}
  .sent{margin:0 0 9px;}
  .sent .en{display:block;font-size:15.5px;line-height:1.6;color:var(--ink);margin:0;}
  .sent .zh{display:block;font-family:var(--zh-serif);font-size:13.5px;
    line-height:1.7;color:var(--muted);margin:1px 0 0 14px;
    padding-left:10px;border-left:2px solid #cbbd9c;}
  .dropcap>.sent:first-child>.en::first-letter{font-size:52px;float:left;
    line-height:.82;padding:4px 8px 0 0;color:var(--accent);font-weight:700;}
  .blist{list-style:none;margin:0 0 14px;padding:0;}
  .blist li{position:relative;padding-left:20px;margin:0 0 9px;}
  .blist li::before{content:"■";position:absolute;left:2px;top:2px;
    color:var(--accent);font-size:9px;}
  .note{font-size:12px;color:var(--muted);border-top:1px dotted var(--rule);
    padding-top:6px;margin-top:6px;}
  .note .en{display:block;} .note .zh{display:block;font-family:var(--zh-serif);}

  /* 点词翻译 */
  .wd{cursor:help;border-bottom:1px dotted #b9a98a;transition:background .12s,color .12s;}
  .wd:hover{background:#e7d7ae;color:var(--accent);}
  .wd.hit{background:#d9e6c9;border-bottom-color:#5d7a3a;}
  .wd.miss{border-bottom-color:#b06a5a;}
  #tip{position:fixed;z-index:9999;display:none;max-width:330px;background:#20201c;
    color:#f7f2e6;border:1px solid #4a463c;border-radius:5px;
    box-shadow:0 8px 28px rgba(0,0,0,.4);padding:11px 14px;
    font-family:var(--zh-serif);font-size:13px;line-height:1.6;}
  #tip .tw{font-family:var(--en-serif);font-size:16px;font-weight:700;color:#e8c98a;}
  #tip .tg{display:block;margin-top:3px;}
  #tip .th{display:block;margin-top:7px;padding-top:6px;border-top:1px solid #4a463c;
    font-size:11px;color:#a9a396;}
  #tip .th b{color:#d8cfae;font-family:var(--en-serif);font-weight:400;}
  #tip .ld{color:#a9a396;font-style:italic;}
  .gloss-hint{font-family:var(--zh-serif);font-size:11px;color:var(--muted);
    text-align:center;margin:0 0 14px;letter-spacing:.06em;}
  .gloss-hint b{color:var(--accent);}

  .footer{border-top:5px double var(--ink);margin-top:8px;padding-top:14px;
    font-family:var(--zh-serif);font-size:11px;color:var(--muted);line-height:1.8;}
  .footer b{color:var(--ink2);}

  @media(max-width:720px){
    .sheet{padding:20px 18px 34px;margin:0;}
    .paper-name{font-size:38px;} .paper-name-en{font-size:12px;letter-spacing:.2em;}
    .index ol{columns:1;}
    .story-title .en{font-size:24px;}
    .sent .en{font-size:15px;}
  }
  @media print{body{background:#fff;} .sheet{box-shadow:none;margin:0;max-width:none;}}
</style>
</head>
<body>
<div class="sheet">
  <header class="masthead">
    <div class="kicker">Daily English Reading · 每日英文健康阅读</div>
    <h1 class="paper-name">环球健康读报</h1>
    <p class="paper-name-en">The Global Health Gazette</p>
  </header>
  <div class="dateline">
    <span>{date_en}</span>
    <span class="issue">第 {issue} 期 · {date_zh}</span>
    <span>{count} 篇权威原文</span>
  </div>
  <p class="motto">原文出自权威机构 · 逐句对照翻译 · 科学严谨 · 供英文学习之用</p>
  <p class="gloss-hint">阅读提示：点击任意英文单词可即时查看中文释义 —— <b>点词翻译</b> 已开启</p>

  <section class="index">
    <h4>今日要目 <span>TODAY'S EDITION</span></h4>
    <ol>{index_rows}</ol>
  </section>

  {stories}

  <footer class="footer">
    <p><b>编者说明 / Editor's Note：</b>本报所有英文原文均摘自上述权威机构的公开页面，仅作英语学习与健康科普之用，版权归原机构所有。每句英文之下为其对应的中文翻译，力求忠实原意；专业术语以原文为准。如需应用于健康决策，请查阅原文并咨询专业医疗人员。</p>
    <p><b>出处 / Sources：</b>U.S. National Institute of Mental Health (NIMH) · World Health Organization (WHO) · U.S. Centers for Disease Control and Prevention (CDC) · American Heart Association (AHA)。</p>
    <p style="text-align:center;letter-spacing:.2em;margin-top:10px;">— THE GLOBAL HEALTH GAZETTE · {date_en} —</p>
  </footer>
<div id="tip" role="tooltip"></div>
<script>
(function(){
  var tip = document.getElementById('tip');
  var hideTimer = null;
  var G = __GLOSS_JSON__;  /* word -> 中文释义 */

  function place(el){
    var r = el.getBoundingClientRect();
    tip.style.display = 'block';
    var w = tip.offsetWidth, h = tip.offsetHeight;
    var x = r.left + r.width/2 - w/2;
    var y = r.bottom + 8;
    if (x < 8) x = 8;
    if (x + w > window.innerWidth - 8) x = window.innerWidth - w - 8;
    if (y + h > window.innerHeight - 8) y = r.top - h - 8;
    if (y < 8) y = 8;
    tip.style.left = x + 'px';
    tip.style.top  = y + 'px';
  }

  function esc(s){
    return String(s).replace(/[&<>"']/g, function(c){
      return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c];
    });
  }

  function show(el){
    clearTimeout(hideTimer);
    document.querySelectorAll('.wd.hit,.wd.miss').forEach(function(n){
      n.classList.remove('hit'); n.classList.remove('miss');
    });
    var w = el.getAttribute('data-w');
    var g = el.getAttribute('data-g') || G[w] || '';
    var sentence = '';
    var p = el.closest('.sent');
    if (p){
      var en = p.querySelector('.en'), zh = p.querySelector('.zh');
      if (en) sentence = en.textContent.trim();
      if (zh) sentence += '<br><b>' + esc(zh.textContent.trim()) + '</b>';
    }
    var html = '<span class="tw">' + esc(el.textContent) + '</span>';
    if (g){
      html += '<span class="tg">' + esc(g) + '</span>';
      el.classList.add('hit');
    } else {
      html += '<span class="tg ld">本词暂无收录释义</span>';
      el.classList.add('miss');
    }
    if (sentence) html += '<span class="th">所在句子<br>' + sentence + '</span>';
    tip.innerHTML = html;
    place(el);
  }

  function hide(){
    hideTimer = setTimeout(function(){ tip.style.display = 'none'; }, 220);
  }

  document.addEventListener('mouseover', function(e){
    var el = e.target.closest && e.target.closest('.wd');
    if (el) show(el);
  });
  document.addEventListener('mouseout', function(e){
    var el = e.target.closest && e.target.closest('.wd');
    if (el) hide();
  });
  tip.addEventListener('mouseenter', function(){ clearTimeout(hideTimer); });
  tip.addEventListener('mouseleave', hide);
  document.addEventListener('click', function(e){
    var el = e.target.closest && e.target.closest('.wd');
    if (el){ show(el); }
    else if (!e.target.closest('#tip')) { tip.style.display = 'none'; }
  });
  window.addEventListener('scroll', function(){ tip.style.display = 'none'; }, {passive:true});
})();
</script>
</div>
</body>
</html>'''


def main():
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "index.html")
    with open(out, "w", encoding="utf-8") as f:
        f.write(build_html(ARTICLES))
    print("WROTE", out, "articles:", len(ARTICLES))


if __name__ == "__main__":
    main()
