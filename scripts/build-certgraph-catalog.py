#!/usr/bin/env python3
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "data" / "certgraph" / "catalog-certs.json"
rows = []
K, V, P, U, G, L = "k12", "vocational", "professional", "undergrad", "grad", "language"
H = "05-biophysics"
F = "01-mathematics"
E = "01-mathematics 02-physics"


def R(id, kind, stage, level, name, body, url, socs="", br="", levels=None, language=None):
    r = {"id": id, "kind": kind, "stage": stage, "level": level}
    if levels is not None:
        r["levels"] = levels
    if language:
        r["language"] = language
    r.update({"name": name, "body": body, "branches": br.split() if br else [], "socs": socs.split() if socs else [], "sources": [url], "socProvenance": "editorial", "branchProvenance": "editorial"})
    rows.append(r)


def tier(lvl):
    return V if lvl in ("isced-2", "isced-3", "isced-4", "isced-5") else P


def cefr(a, b):
    order = ["a1", "a2", "b1", "b2", "c1", "c2"]
    return ["cefr-" + x for x in order[order.index(a):order.index(b) + 1]]


for id, name, body, url in [
    ("md-kra", "Kindergarten Readiness Assessment, Maryland", "Maryland State Department of Education", "https://earlychildhood.marylandpublicschools.org/"),
    ("oh-kra", "Kindergarten Readiness Assessment, Ohio", "Ohio Department of Education and Workforce", "https://education.ohio.gov/"),
    ("wa-kids", "WaKIDS Kindergarten Inventory", "Washington Office of Superintendent of Public Instruction", "https://ospi.k12.wa.us/"),
    ("fl-kra", "Florida Kindergarten Readiness Screener", "Florida Department of Education", "https://www.fldoe.org/"),
    ("ca-drdp", "Desired Results Developmental Profile", "California Department of Education", "https://www.desiredresults.us/"),
    ("tx-kea", "Texas Kindergarten Entry Assessment", "Texas Education Agency", "https://tea.texas.gov/"),
    ("uk-eyfsp", "Early Years Foundation Stage Profile", "Department for Education, England", "https://www.gov.uk/government/publications/early-years-foundation-stage-profile-handbook"),
    ("ut-keep", "Kindergarten Entry and Exit Profile", "Utah State Board of Education", "https://schools.utah.gov/"),
    ("va-vkrp", "Virginia Kindergarten Readiness Program", "Virginia Department of Education", "https://www.doe.virginia.gov/"),
    ("ga-gkids", "GKIDS Readiness Check", "Georgia Department of Education", "https://www.gadoe.org/"),
    ("il-kids", "Kindergarten Individual Development Survey", "Illinois State Board of Education", "https://www.isbe.net/kids"),
    ("ky-kscreen", "Kentucky Kindergarten Screen", "Kentucky Department of Education", "https://www.education.ky.gov/"),
]:
    R(id, "exam", K, "isced-0", name, body, url, br="00-learning-to-learn")

ML = "01-mathematics lang-en"
for id, name, body, url, lvl, br in [
    ("naep-grade-4", "NAEP Grade 4 Assessments", "National Center for Education Statistics", "https://nces.ed.gov/nationsreportcard/", "isced-1", ML),
    ("naep-grade-8", "NAEP Grade 8 Assessments", "National Center for Education Statistics", "https://nces.ed.gov/nationsreportcard/", "isced-2", ML),
    ("naep-grade-12", "NAEP Grade 12 Assessments", "National Center for Education Statistics", "https://nces.ed.gov/nationsreportcard/", "isced-3", ML),
    ("timss-4", "TIMSS Grade 4", "IEA", "https://www.iea.nl/studies/iea/timss", "isced-1", "01-mathematics 02-physics"),
    ("timss-8", "TIMSS Grade 8", "IEA", "https://www.iea.nl/studies/iea/timss", "isced-2", "01-mathematics 02-physics"),
    ("pirls", "PIRLS Reading Literacy", "IEA", "https://www.iea.nl/studies/iea/pirls", "isced-1", "lang-en"),
    ("pisa", "PISA", "OECD", "https://www.oecd.org/en/about/programmes/pisa.html", "isced-2", "01-mathematics 00-learning-to-learn"),
    ("uk-ks2-sats", "Key Stage 2 National Curriculum Assessments", "Standards and Testing Agency", "https://www.gov.uk/government/organisations/standards-and-testing-agency", "isced-1", ML),
    ("sg-psle", "Primary School Leaving Examination", "Singapore Examinations and Assessment Board", "https://www.seab.gov.sg/", "isced-1", ML),
    ("jp-naaa", "National Assessment of Academic Ability", "National Institute for Educational Policy Research", "https://www.nier.go.jp/", "isced-1", "01-mathematics"),
    ("au-naplan", "NAPLAN", "Australian Curriculum, Assessment and Reporting Authority", "https://www.nap.edu.au/", "isced-1", ML),
    ("on-eqao-3-6", "EQAO Primary and Junior Assessments", "Education Quality and Accountability Office, Ontario", "https://www.eqao.com/", "isced-1", ML),
    ("it-invalsi", "INVALSI National Tests", "INVALSI", "https://www.invalsi.it/", "isced-1", "01-mathematics"),
    ("tx-staar-3-8", "STAAR Grades 3 to 8", "Texas Education Agency", "https://tea.texas.gov/student-assessment", "isced-1", ML),
    ("ny-3-8", "New York State Grades 3 to 8 Tests", "New York State Education Department", "https://www.nysed.gov/state-assessment", "isced-1", ML),
    ("ca-caaspp", "CAASPP Smarter Balanced", "California Department of Education", "https://www.caaspp.org/", "isced-1", ML),
    ("fl-fast", "Florida Assessment of Student Thinking", "Florida Department of Education", "https://www.fldoe.org/accountability/assessments/k-12-student-assessment/", "isced-1", ML),
    ("ma-mcas", "MCAS", "Massachusetts Department of Elementary and Secondary Education", "https://www.doe.mass.edu/mcas/", "isced-2", ML),
    ("abrsm-grades", "ABRSM Music Grades 1 to 8", "ABRSM", "https://www.abrsm.org/", "isced-1", "02-physics"),
    ("trinity-music-grades", "Trinity College London Music Grades", "Trinity College London", "https://www.trinitycollege.com/", "isced-1", "02-physics"),
    ("fr-brevet", "Diplome national du brevet", "Ministere de l'Education nationale", "https://www.education.gouv.fr/", "isced-2", "01-mathematics lang-foreign"),
    ("de-msa", "Mittlerer Schulabschluss", "Kultusministerkonferenz", "https://www.kmk.org/", "isced-2", "01-mathematics lang-foreign"),
    ("ie-junior-cycle", "Junior Cycle Profile of Achievement", "State Examinations Commission, Ireland", "https://www.examinations.ie/", "isced-2", ML),
    ("es-graduado-eso", "Graduado en Educacion Secundaria Obligatoria", "Ministerio de Educacion, Formacion Profesional y Deportes", "https://www.educacionfpydeportes.gob.es/", "isced-2", "01-mathematics lang-foreign"),
    ("it-esame-primo-ciclo", "Esame di Stato conclusivo del primo ciclo", "Ministero dell'Istruzione e del Merito", "https://www.mim.gov.it/", "isced-2", "01-mathematics lang-foreign"),
    ("in-cbse-10", "CBSE Secondary School Examination, Class X", "Central Board of Secondary Education", "https://www.cbse.gov.in/", "isced-2", "01-mathematics 02-physics"),
    ("in-icse-10", "ICSE Class X", "Council for the Indian School Certificate Examinations", "https://cisce.org/", "isced-2", "01-mathematics 02-physics"),
    ("cambridge-checkpoint", "Cambridge Lower Secondary Checkpoint", "Cambridge International Education", "https://www.cambridgeinternational.org/", "isced-2", ML),
    ("ib-myp", "IB Middle Years Programme Certificate", "International Baccalaureate", "https://www.ibo.org/programmes/middle-years-programme/", "isced-2", "00-learning-to-learn"),
    ("ib-pyp", "IB Primary Years Programme", "International Baccalaureate", "https://www.ibo.org/programmes/primary-years-programme/", "isced-1", "00-learning-to-learn"),
    ("gh-bece", "Basic Education Certificate Examination, Ghana", "West African Examinations Council", "https://www.waecgh.org/", "isced-2", ML),
    ("ng-bece", "Basic Education Certificate Examination, Nigeria", "National Examinations Council", "https://neco.gov.ng/", "isced-2", ML),
    ("ke-kjsea", "Kenya Junior School Education Assessment", "Kenya National Examinations Council", "https://www.knec.ac.ke/", "isced-2", ML),
    ("psat-8-9", "PSAT 8/9", "College Board", "https://satsuite.collegeboard.org/psat-8-9", "isced-2", ML),
    ("sg-n-level", "GCE N-Level", "Singapore Examinations and Assessment Board", "https://www.seab.gov.sg/", "isced-2", ML),
    ("on-osslt", "Ontario Secondary School Literacy Test", "Education Quality and Accountability Office, Ontario", "https://www.eqao.com/", "isced-3", "lang-en"),
    ("certiport-ic3", "IC3 Digital Literacy Certification", "Certiport", "https://certiport.pearsonvue.com/", "isced-2", "04-information"),
]:
    R(id, "exam", K, lvl, name, body, url, br=br)

AP = [
    ("english-language-and-composition", "English Language and Composition", "lang-en", None),
    ("english-literature-and-composition", "English Literature and Composition", "lang-en", None),
    ("united-states-history", "United States History", "07-mind", None),
    ("world-history", "World History: Modern", "07-mind", None),
    ("european-history", "European History", "07-mind", None),
    ("united-states-government-and-politics", "United States Government and Politics", "07-mind", None),
    ("comparative-government-and-politics", "Comparative Government and Politics", "07-mind", None),
    ("macroeconomics", "Macroeconomics", F, None),
    ("microeconomics", "Microeconomics", F, None),
    ("environmental-science", "Environmental Science", "05-biophysics 03-chemistry", None),
    ("computer-science-principles", "Computer Science Principles", "04-information", None),
    ("physics-2", "Physics 2: Algebra-Based", "02-physics", None),
    ("physics-c-electricity-and-magnetism", "Physics C: Electricity and Magnetism", "02-physics", None),
    ("precalculus", "Precalculus", F, None),
    ("human-geography", "Human Geography", "07-mind", None),
    ("art-history", "Art History", "07-mind", None),
    ("music-theory", "Music Theory", "02-physics", None),
    ("seminar", "Seminar", "00-learning-to-learn", None),
    ("research", "Research", "00-learning-to-learn", None),
    ("african-american-studies", "African American Studies", "07-mind", None),
    ("spanish-language-and-culture", "Spanish Language and Culture", "lang-foreign", "es"),
    ("spanish-literature-and-culture", "Spanish Literature and Culture", "lang-foreign", "es"),
    ("french-language-and-culture", "French Language and Culture", "lang-foreign", "fr"),
    ("german-language-and-culture", "German Language and Culture", "lang-foreign", "de"),
    ("italian-language-and-culture", "Italian Language and Culture", "lang-foreign", "it"),
    ("chinese-language-and-culture", "Chinese Language and Culture", "lang-foreign", "zh"),
    ("japanese-language-and-culture", "Japanese Language and Culture", "lang-foreign", "ja"),
    ("latin", "Latin", "lang-foreign", "la"),
]
for slug, name, br, lang in AP:
    R("ap-" + slug, "exam", K, "isced-3", "AP " + name, "College Board", "https://apstudents.collegeboard.org/courses/ap-" + slug, br=br, language=lang)

MF = "01-mathematics lang-foreign"
for id, name, body, url, br, lang in [
    ("sat", "SAT", "College Board", "https://satsuite.collegeboard.org/sat", ML, None),
    ("psat-nmsqt", "PSAT/NMSQT", "College Board", "https://satsuite.collegeboard.org/psat-nmsqt", ML, None),
    ("act", "ACT", "ACT, Inc.", "https://www.act.org/", ML, None),
    ("act-workkeys-ncrc", "ACT WorkKeys National Career Readiness Certificate", "ACT, Inc.", "https://www.act.org/content/act/en/products-and-services/workkeys-for-job-seekers/ncrc.html", ML, None),
    ("ib-diploma", "IB Diploma Programme", "International Baccalaureate", "https://www.ibo.org/programmes/diploma-programme/", "00-learning-to-learn", None),
    ("ib-cp", "IB Career-related Programme", "International Baccalaureate", "https://www.ibo.org/programmes/career-related-programme/", "00-learning-to-learn", None),
    ("aqa-a-level", "GCE A level, AQA", "AQA", "https://www.aqa.org.uk/", F, None),
    ("ocr-a-level", "GCE A level, OCR", "OCR", "https://www.ocr.org.uk/", F, None),
    ("edexcel-a-level", "GCE A level, Pearson Edexcel", "Pearson", "https://qualifications.pearson.com/", F, None),
    ("wjec-a-level", "GCE A level, WJEC", "WJEC", "https://www.wjec.co.uk/", F, None),
    ("aqa-gcse", "GCSE, AQA", "AQA", "https://www.aqa.org.uk/", ML, None),
    ("ocr-gcse", "GCSE, OCR", "OCR", "https://www.ocr.org.uk/", ML, None),
    ("edexcel-gcse", "GCSE, Pearson Edexcel", "Pearson", "https://qualifications.pearson.com/", ML, None),
    ("cambridge-a-level", "Cambridge International AS and A Level", "Cambridge International Education", "https://www.cambridgeinternational.org/", F, None),
    ("cambridge-igcse", "Cambridge IGCSE", "Cambridge International Education", "https://www.cambridgeinternational.org/", ML, None),
    ("cambridge-aice", "Cambridge AICE Diploma", "Cambridge International Education", "https://www.cambridgeinternational.org/", "00-learning-to-learn", None),
    ("sqa-highers", "SQA Higher", "Scottish Qualifications Authority", "https://www.sqa.org.uk/", F, None),
    ("sqa-advanced-highers", "SQA Advanced Higher", "Scottish Qualifications Authority", "https://www.sqa.org.uk/", F, None),
    ("ie-leaving-cert", "Leaving Certificate", "State Examinations Commission, Ireland", "https://www.examinations.ie/", ML, None),
    ("de-abitur", "Abitur", "Kultusministerkonferenz", "https://www.kmk.org/", MF, None),
    ("at-matura", "Reifeprufung, Austria", "Austrian Federal Ministry of Education", "https://www.matura.gv.at/", MF, None),
    ("ch-maturitat", "Swiss Maturity Certificate", "State Secretariat for Education, Research and Innovation", "https://www.sbfi.admin.ch/", MF, None),
    ("fr-baccalaureat", "Baccalaureat general", "Ministere de l'Education nationale", "https://www.education.gouv.fr/", MF, None),
    ("fr-bac-pro", "Baccalaureat professionnel", "Ministere de l'Education nationale", "https://www.education.gouv.fr/", "00-learning-to-learn", None),
    ("es-pau", "Prueba de Acceso a la Universidad", "Ministerio de Ciencia, Innovacion y Universidades", "https://www.universidades.gob.es/", MF, None),
    ("it-maturita", "Esame di Stato, secondo ciclo", "Ministero dell'Istruzione e del Merito", "https://www.mim.gov.it/", MF, None),
    ("eu-baccalaureate", "European Baccalaureate", "Schola Europaea", "https://www.eursc.eu/", "lang-foreign", None),
    ("cn-gaokao", "National College Entrance Examination, Gaokao", "National Education Examinations Authority", "https://www.neea.edu.cn/", MF, None),
    ("in-jee-main", "JEE Main", "National Testing Agency, India", "https://jeemain.nta.nic.in/", "01-mathematics 02-physics 03-chemistry", None),
    ("in-jee-advanced", "JEE Advanced", "Indian Institutes of Technology", "https://jeeadv.ac.in/", "01-mathematics 02-physics 03-chemistry", None),
    ("in-neet-ug", "NEET-UG", "National Testing Agency, India", "https://neet.nta.nic.in/", "05-biophysics 03-chemistry", None),
    ("in-cuet-ug", "CUET-UG", "National Testing Agency, India", "https://cuet.nta.nic.in/", F, None),
    ("in-cbse-12", "CBSE Senior School Certificate Examination, Class XII", "Central Board of Secondary Education", "https://www.cbse.gov.in/", "01-mathematics 02-physics", None),
    ("in-isc-12", "ISC Class XII", "Council for the Indian School Certificate Examinations", "https://cisce.org/", "01-mathematics 02-physics", None),
    ("kr-csat", "College Scholastic Ability Test, Suneung", "Korea Institute for Curriculum and Evaluation", "https://www.kice.re.kr/", MF, None),
    ("jp-common-test", "Common Test for University Admissions", "National Center for University Entrance Examinations", "https://www.dnc.ac.jp/", MF, None),
    ("br-enem", "ENEM", "INEP, Brazil", "https://www.gov.br/inep/pt-br/areas-de-atuacao/avaliacao-e-exames-educacionais/enem", MF, None),
    ("cl-paes", "PAES", "DEMRE, Universidad de Chile", "https://demre.cl/", F, None),
    ("mx-exani-ii", "EXANI-II", "CENEVAL", "https://ceneval.edu.mx/", F, None),
    ("co-saber-11", "Saber 11", "ICFES", "https://www.icfes.gov.co/", F, None),
    ("tr-yks", "YKS Higher Education Institutions Exam", "OSYM", "https://www.osym.gov.tr/", F, None),
    ("ru-ege", "Unified State Exam, EGE", "FIPI", "https://fipi.ru/", F, None),
    ("ua-nmt", "National Multi-subject Test", "Ukrainian Center for Educational Quality Assessment", "https://testportal.gov.ua/", F, None),
    ("pl-matura", "Egzamin maturalny", "Centralna Komisja Egzaminacyjna", "https://cke.gov.pl/", F, None),
    ("cz-maturita", "Statni maturita", "CERMAT", "https://www.cermat.cz/", F, None),
    ("hu-erettsegi", "Erettsegi vizsga", "Oktatasi Hivatal", "https://www.oktatas.hu/", F, None),
    ("ro-bacalaureat", "Bacalaureat", "Ministry of Education, Romania", "https://www.edu.ro/", F, None),
    ("nl-eindexamen", "Centraal eindexamen VWO and HAVO", "College voor Toetsen en Examens", "https://www.examenblad.nl/", F, None),
    ("se-hogskoleprovet", "Hogskoleprovet", "Universitets- och hogskoleradet", "https://www.studera.nu/hogskoleprov/", F, None),
    ("fi-ylioppilastutkinto", "Finnish Matriculation Examination", "Matriculation Examination Board", "https://www.ylioppilastutkinto.fi/", F, None),
    ("au-nsw-hsc", "NSW Higher School Certificate", "NSW Education Standards Authority", "https://educationstandards.nsw.edu.au/", ML, None),
    ("au-vce", "Victorian Certificate of Education", "Victorian Curriculum and Assessment Authority", "https://www.vcaa.vic.edu.au/", ML, None),
    ("au-qce", "Queensland Certificate of Education", "Queensland Curriculum and Assessment Authority", "https://www.qcaa.qld.edu.au/", ML, None),
    ("nz-ncea", "NCEA", "New Zealand Qualifications Authority", "https://www2.nzqa.govt.nz/", ML, None),
    ("za-nsc", "National Senior Certificate", "Department of Basic Education, South Africa", "https://www.education.gov.za/", ML, None),
    ("ke-kcse", "Kenya Certificate of Secondary Education", "Kenya National Examinations Council", "https://www.knec.ac.ke/", ML, None),
    ("wassce", "WASSCE", "West African Examinations Council", "https://www.waecnigeria.org/", ML, None),
    ("ng-neco-ssce", "NECO Senior School Certificate Examination", "National Examinations Council", "https://neco.gov.ng/", ML, None),
    ("ng-utme", "UTME", "Joint Admissions and Matriculation Board", "https://www.jamb.gov.ng/", ML, None),
    ("sg-a-level", "Singapore-Cambridge GCE A-Level", "Singapore Examinations and Assessment Board", "https://www.seab.gov.sg/", F, None),
    ("hk-hkdse", "Hong Kong Diploma of Secondary Education", "Hong Kong Examinations and Assessment Authority", "https://www.hkeaa.edu.hk/", ML, None),
    ("my-spm", "Sijil Pelajaran Malaysia", "Lembaga Peperiksaan, Ministry of Education Malaysia", "https://www.moe.gov.my/", F, None),
    ("my-stpm", "Sijil Tinggi Persekolahan Malaysia", "Malaysian Examinations Council", "https://www.mpm.edu.my/", F, None),
    ("vn-thpt", "National High School Graduation Examination", "Ministry of Education and Training, Vietnam", "https://moet.gov.vn/", F, None),
    ("th-tcas", "TGAT and TPAT University Admission Tests", "Council of University Presidents of Thailand", "https://www.mytcas.com/", F, None),
    ("il-bagrut", "Bagrut Matriculation Certificate", "Israel Ministry of Education", "https://www.gov.il/en/departments/ministry_of_education", F, None),
    ("sa-qudrat", "General Aptitude Test, Qudrat", "Education and Training Evaluation Commission", "https://etec.gov.sa/", F, None),
    ("ny-regents", "New York State Regents Examinations", "New York State Education Department", "https://www.nysedregents.org/", ML, None),
    ("tx-staar-eoc", "STAAR End-of-Course", "Texas Education Agency", "https://tea.texas.gov/student-assessment", ML, None),
    ("ffa-american-degree", "American FFA Degree", "National FFA Organization", "https://www.ffa.org/", H, None),
    ("in-clat", "Common Law Admission Test", "Consortium of National Law Universities", "https://consortiumofnlus.ac.in/", "lang-en 07-mind", None),
    ("ocr-gcse-latin", "OCR GCSE Latin", "OCR", "https://www.ocr.org.uk/", "lang-foreign", "la"),
    ("eduqas-gcse-latin", "WJEC Eduqas GCSE Latin", "WJEC Eduqas", "https://www.eduqas.co.uk/", "lang-foreign", "la"),
    ("ocr-a-level-classical-greek", "OCR A level Classical Greek", "OCR", "https://www.ocr.org.uk/", "lang-foreign", "grc"),
    ("ocr-gcse-classical-greek", "OCR GCSE Classical Greek", "OCR", "https://www.ocr.org.uk/", "lang-foreign", "grc"),
    ("national-greek-exam", "National Greek Exam", "American Classical League", "https://www.aclclassics.org/", "lang-foreign", "grc"),
]:
    R(id, "exam", K, "isced-3", name, body, url, br=br, language=lang, levels=[] if lang else None)
R("nle", "exam", K, "isced-2", "National Latin Exam", "American Classical League", "https://www.nle.org/", br="lang-foreign", language="la", levels=[])
R("cambridge-yle-starters", "exam", K, "isced-1", "Cambridge English Pre A1 Starters", "Cambridge English", "https://www.cambridgeenglish.org/exams-and-tests/starters/", br="lang-en", language="en", levels=[])

for slug, name, soc in [("core", "Core Curriculum", ""), ("carpentry", "Carpentry", "47-2031"), ("electrical", "Electrical", "47-2111"), ("plumbing", "Plumbing", "47-2152"), ("hvac", "HVAC", "49-9021"), ("welding", "Welding", "51-4121"), ("pipefitting", "Pipefitting", "47-2152"), ("millwright", "Millwright", "49-9044"), ("instrumentation", "Instrumentation", "49-2094"), ("heavy-equipment", "Heavy Equipment Operations", "47-2073"), ("masonry", "Masonry", "47-2021"), ("ironworking", "Ironworking", "47-2221"), ("scaffolding", "Scaffolding", "47-2221"), ("rigging", "Rigging", "49-9096"), ("insulating", "Insulating", "47-2132"), ("sheet-metal", "Sheet Metal", "47-2211"), ("boilermaking", "Boilermaking", "47-2011"), ("industrial-maintenance", "Industrial Maintenance Mechanic", "49-9041"), ("construction-site-safety", "Construction Site Safety Technician", "47-4011"), ("concrete-finishing", "Concrete Finishing", "47-2051")]:
    R("nccer-" + slug, "certification", V, "isced-4", "NCCER " + name, "NCCER", "https://www.nccer.org/", socs=soc, br="02-physics")

for st, name, body, url in [
    ("tx", "Texas", "Texas Department of Licensing and Regulation", "https://www.tdlr.texas.gov/electricians/elec.htm"),
    ("wa", "Washington", "Washington Department of Labor and Industries", "https://lni.wa.gov/licensing-permits/electrical/"),
    ("ca", "California", "California Department of Industrial Relations", "https://www.dir.ca.gov/dlse/ecu/"),
    ("or", "Oregon", "Oregon Building Codes Division", "https://www.oregon.gov/bcd/"),
    ("mn", "Minnesota", "Minnesota Department of Labor and Industry", "https://www.dli.mn.gov/"),
    ("co", "Colorado", "Colorado State Electrical Board", "https://dpo.colorado.gov/Electrical"),
    ("ma", "Massachusetts", "Massachusetts Board of State Examiners of Electricians", "https://www.mass.gov/orgs/board-of-state-examiners-of-electricians"),
    ("nc", "North Carolina", "North Carolina State Board of Examiners of Electrical Contractors", "https://www.ncbeec.org/"),
]:
    R(f"{st}-journeyman-electrician", "license", V, "isced-4", f"Journeyman Electrician License, {name}", body, url, socs="47-2111", br="02-physics")
for st, name, body, url in [
    ("tx", "Texas", "Texas State Board of Plumbing Examiners", "https://tsbpe.texas.gov/"),
    ("wa", "Washington", "Washington Department of Labor and Industries", "https://lni.wa.gov/licensing-permits/plumbing/"),
    ("mn", "Minnesota", "Minnesota Department of Labor and Industry", "https://www.dli.mn.gov/"),
    ("co", "Colorado", "Colorado Examining Board of Plumbers", "https://dpo.colorado.gov/Plumbing"),
    ("ma", "Massachusetts", "Massachusetts Board of State Examiners of Plumbers and Gas Fitters", "https://www.mass.gov/orgs/board-of-state-examiners-of-plumbers-and-gas-fitters"),
    ("nj", "New Jersey", "New Jersey State Board of Examiners of Master Plumbers", "https://www.njconsumeraffairs.gov/pl/"),
]:
    R(f"{st}-journeyman-plumber", "license", V, "isced-4", f"Journeyman Plumber License, {name}", body, url, socs="47-2152", br="02-physics")
for slug, name, soc in [("residential-building-inspector", "Residential Building Inspector", "47-4011"), ("commercial-building-inspector", "Commercial Building Inspector", "47-4011"), ("commercial-electrical-inspector", "Commercial Electrical Inspector", "47-4011"), ("plumbing-inspector", "Plumbing Inspector", "47-4011"), ("mechanical-inspector", "Mechanical Inspector", "47-4011"), ("fire-inspector-i", "Fire Inspector I", "33-2021"), ("building-plans-examiner", "Building Plans Examiner", "47-4011"), ("certified-building-official", "Certified Building Official", "11-9021")]:
    R("icc-" + slug, "certification", V, "isced-4", "ICC " + name, "International Code Council", "https://www.iccsafe.org/professional-development/certification/", socs=soc, br="02-physics")
for t, name in [("type-i", "Type I"), ("type-ii", "Type II"), ("type-iii", "Type III"), ("universal", "Universal")]:
    R("epa-608-" + t, "certification", V, "isced-4", f"EPA Section 608 Technician Certification, {name}", "U.S. Environmental Protection Agency", "https://www.epa.gov/section608/section-608-technician-certification-requirements", socs="49-9021", br="03-chemistry")

for id, kind, lvl, name, body, url, soc, br in [
    ("epa-609-mvac", "certification", "isced-4", "EPA Section 609 Motor Vehicle Air Conditioning", "U.S. Environmental Protection Agency", "https://www.epa.gov/mvac/section-609-technician-training-and-certification-programs", "49-3023", "03-chemistry"),
    ("nate-core", "certification", "isced-4", "NATE Core and Specialty Certification", "North American Technician Excellence", "https://natex.org/", "49-9021", "02-physics"),
    ("hvac-excellence", "certification", "isced-4", "HVAC Excellence Professional Technician", "HVAC Excellence", "https://www.hvacexcellence.org/", "49-9021", "02-physics"),
    ("ua-star", "certification", "isced-4", "UA STAR Plumbing and Pipefitting Certification", "United Association", "https://ua.org/", "47-2152", "02-physics"),
    ("cdl-a", "license", "isced-3", "Commercial Driver's License, Class A", "Federal Motor Carrier Safety Administration", "https://www.fmcsa.dot.gov/registration/commercial-drivers-license", "53-3032", ""),
    ("cdl-b", "license", "isced-3", "Commercial Driver's License, Class B", "Federal Motor Carrier Safety Administration", "https://www.fmcsa.dot.gov/registration/commercial-drivers-license", "53-3032", ""),
    ("cdl-c", "license", "isced-3", "Commercial Driver's License, Class C", "Federal Motor Carrier Safety Administration", "https://www.fmcsa.dot.gov/registration/commercial-drivers-license", "53-3052", ""),
    ("tsa-hme", "license", "isced-3", "Hazardous Materials Endorsement", "Transportation Security Administration", "https://www.tsa.gov/for-industry/hazmat-endorsement", "53-3032", "03-chemistry"),
    ("osha-10", "certification", "isced-3", "OSHA Outreach 10-Hour Construction", "Occupational Safety and Health Administration", "https://www.osha.gov/training/outreach", "47-2061", ""),
    ("osha-30", "certification", "isced-4", "OSHA Outreach 30-Hour Construction", "Occupational Safety and Health Administration", "https://www.osha.gov/training/outreach", "47-1011", ""),
    ("nccco-mobile-crane-operator", "certification", "isced-4", "NCCCO Mobile Crane Operator", "National Commission for the Certification of Crane Operators", "https://www.nccco.org/", "53-7021", "02-physics"),
    ("nccco-tower-crane-operator", "certification", "isced-4", "NCCCO Tower Crane Operator", "National Commission for the Certification of Crane Operators", "https://www.nccco.org/", "53-7021", "02-physics"),
    ("nccco-rigger-level-i", "certification", "isced-4", "NCCCO Rigger Level I", "National Commission for the Certification of Crane Operators", "https://www.nccco.org/", "49-9096", "02-physics"),
    ("nccco-signalperson", "certification", "isced-4", "NCCCO Signalperson", "National Commission for the Certification of Crane Operators", "https://www.nccco.org/", "53-7021", "02-physics"),
    ("nccco-digger-derrick-operator", "certification", "isced-4", "NCCCO Digger Derrick Operator", "National Commission for the Certification of Crane Operators", "https://www.nccco.org/", "49-9051", "02-physics"),
    ("fcc-grol", "license", "isced-4", "FCC General Radiotelephone Operator License", "Federal Communications Commission", "https://www.fcc.gov/wireless/bureau-divisions/mobility-division/commercial-radio-operator-license-program", "49-2021", "02-physics"),
    ("fcc-amateur-radio", "license", "isced-3", "Amateur Radio License, Technician to Extra", "Federal Communications Commission", "https://www.fcc.gov/wireless/bureau-divisions/mobility-division/amateur-radio-service", "", "02-physics"),
    ("eta-cet", "certification", "isced-4", "ETA Certified Electronics Technician", "ETA International", "https://www.etai.org/", "49-2094", "02-physics"),
    ("nic-barber", "license", "isced-4", "NIC Barbering Examination", "National-Interstate Council of State Boards of Cosmetology", "https://nictesting.org/", "39-5011", ""),
    ("nic-esthetics", "license", "isced-4", "NIC Esthetics Examination", "National-Interstate Council of State Boards of Cosmetology", "https://nictesting.org/", "39-5094", ""),
    ("nic-nail-technology", "license", "isced-4", "NIC Nail Technology Examination", "National-Interstate Council of State Boards of Cosmetology", "https://nictesting.org/", "39-5092", ""),
    ("nic-electrology", "license", "isced-4", "NIC Electrology Examination", "National-Interstate Council of State Boards of Cosmetology", "https://nictesting.org/", "39-5094", ""),
    ("mblex", "license", "isced-4", "Massage and Bodywork Licensing Examination", "Federation of State Massage Therapy Boards", "https://www.fsmtb.org/mblex/", "31-9011", H),
    ("naec-cet", "certification", "isced-4", "Certified Elevator Technician", "National Association of Elevator Contractors", "https://www.naec.org/", "47-4021", "02-physics"),
    ("qei", "certification", "isced-4", "Qualified Elevator Inspector", "NAESA International", "https://www.naesai.org/", "47-4011", "02-physics"),
    ("abc-water-treatment", "certification", "isced-4", "ABC Water Treatment Operator", "Association of Boards of Certification", "https://www.abccert.org/", "51-8031", "03-chemistry"),
    ("abc-wastewater-treatment", "certification", "isced-4", "ABC Wastewater Treatment Operator", "Association of Boards of Certification", "https://www.abccert.org/", "51-8031", "03-chemistry"),
    ("abc-water-distribution", "certification", "isced-4", "ABC Water Distribution Operator", "Association of Boards of Certification", "https://www.abccert.org/", "51-8031", "03-chemistry"),
    ("abc-wastewater-collection", "certification", "isced-4", "ABC Wastewater Collection Operator", "Association of Boards of Certification", "https://www.abccert.org/", "51-8031", "03-chemistry"),
    ("nabcep-pvip", "certification", "isced-4", "NABCEP PV Installation Professional", "North American Board of Certified Energy Practitioners", "https://www.nabcep.org/", "47-2231", "02-physics"),
    ("nabcep-pva", "certification", "isced-4", "NABCEP PV Associate", "North American Board of Certified Energy Practitioners", "https://www.nabcep.org/", "47-2231", "02-physics"),
    ("bpi-building-analyst", "certification", "isced-4", "BPI Building Analyst Professional", "Building Performance Institute", "https://www.bpi.org/", "47-4011", "02-physics"),
    ("nims-machining-1", "certification", "isced-4", "NIMS Machining Level I", "National Institute for Metalworking Skills", "https://www.nims-skills.org/", "51-4041", "02-physics"),
    ("nims-cnc", "certification", "isced-4", "NIMS CNC Operator", "National Institute for Metalworking Skills", "https://www.nims-skills.org/", "51-9161", "02-physics"),
    ("mssc-cpt", "certification", "isced-4", "MSSC Certified Production Technician", "Manufacturing Skill Standards Council", "https://www.msscusa.org/", "51-1011", "02-physics"),
    ("mssc-clt", "certification", "isced-4", "MSSC Certified Logistics Technician", "Manufacturing Skill Standards Council", "https://www.msscusa.org/", "53-7062", ""),
    ("foa-cfot", "certification", "isced-4", "FOA Certified Fiber Optic Technician", "The Fiber Optic Association", "https://www.thefoa.org/", "49-2022", "02-physics"),
    ("bicsi-installer-1", "certification", "isced-4", "BICSI Installer 1", "BICSI", "https://www.bicsi.org/", "49-2022", "04-information"),
    ("bicsi-technician", "certification", "isced-4", "BICSI Technician", "BICSI", "https://www.bicsi.org/", "49-2022", "04-information"),
    ("bicsi-rcdd", "certification", "isced-5", "BICSI Registered Communications Distribution Designer", "BICSI", "https://www.bicsi.org/", "49-2022", "04-information"),
    ("nhie", "license", "isced-4", "National Home Inspector Examination", "Examination Board of Professional Home Inspectors", "https://www.homeinspectionexam.org/", "47-4011", ""),
    ("servsafe-manager", "certification", "isced-3", "ServSafe Food Protection Manager", "National Restaurant Association", "https://www.servsafe.com/", "35-1012", H),
    ("acf-cc", "certification", "isced-4", "ACF Certified Culinarian", "American Culinary Federation", "https://www.acfchefs.org/", "35-2014", "03-chemistry"),
    ("acf-cec", "certification", "isced-5", "ACF Certified Executive Chef", "American Culinary Federation", "https://www.acfchefs.org/", "35-1011", "03-chemistry"),
    ("cms-certified-sommelier", "certification", "isced-4", "Certified Sommelier", "Court of Master Sommeliers Americas", "https://www.mastersommeliers.org/", "", "03-chemistry"),
    ("epa-pesticide-applicator", "license", "isced-4", "Pesticide Applicator Certification", "U.S. Environmental Protection Agency", "https://www.epa.gov/pesticide-worker-safety/certification-standards-pesticide-applicators", "37-3012", "03-chemistry"),
    ("aloa-crl", "certification", "isced-4", "ALOA Certified Registered Locksmith", "Associated Locksmiths of America", "https://www.aloa.org/", "49-9094", ""),
    ("nalp-lict", "certification", "isced-4", "Landscape Industry Certified Technician", "National Association of Landscape Professionals", "https://www.landscapeprofessionals.org/", "37-3011", H),
    ("sme-cmfgt", "certification", "isced-5", "Certified Manufacturing Technologist", "SME", "https://www.sme.org/", "17-3029", "02-physics"),
    ("isa-ccst", "certification", "isced-5", "ISA Certified Control Systems Technician", "International Society of Automation", "https://www.isa.org/", "49-2094", "02-physics"),
    ("pmmi-mechatronics", "certification", "isced-4", "PMMI Mechatronics Certification", "PMMI", "https://www.pmmi.org/", "49-2094", "02-physics"),
    ("asnt-ndt-level-iii", "certification", "isced-5", "ASNT NDT Level III", "American Society for Nondestructive Testing", "https://www.asnt.org/", "51-9061", "02-physics"),
    ("api-510", "certification", "isced-5", "API 510 Pressure Vessel Inspector", "American Petroleum Institute", "https://www.api.org/products-and-services/individual-certification-programs", "51-9061", "02-physics"),
    ("api-570", "certification", "isced-5", "API 570 Piping Inspector", "American Petroleum Institute", "https://www.api.org/products-and-services/individual-certification-programs", "51-9061", "02-physics"),
    ("api-653", "certification", "isced-5", "API 653 Aboveground Storage Tank Inspector", "American Petroleum Institute", "https://www.api.org/products-and-services/individual-certification-programs", "51-9061", "02-physics"),
]:
    R(id, kind, V, lvl, name, body, url, socs=soc, br=br)

for code, name, soc in [("a1", "Engine Repair", "49-3023"), ("a2", "Automatic Transmission and Transaxle", "49-3023"), ("a3", "Manual Drive Train and Axles", "49-3023"), ("a4", "Suspension and Steering", "49-3023"), ("a5", "Brakes", "49-3023"), ("a6", "Electrical and Electronic Systems", "49-3023"), ("a7", "Heating and Air Conditioning", "49-3023"), ("a8", "Engine Performance", "49-3023"), ("a9", "Light Vehicle Diesel Engines", "49-3031"), ("g1", "Auto Maintenance and Light Repair", "49-3023"), ("l1", "Advanced Engine Performance Specialist", "49-3023"), ("t2", "Medium-Heavy Truck Diesel Engines", "49-3031"), ("b2", "Collision Painting and Refinishing", "49-3021"), ("x1", "Exhaust Systems", "49-3023")]:
    R("ase-" + code, "certification", V, "isced-4", f"ASE {code.upper()} {name}", "National Institute for Automotive Service Excellence", "https://www.ase.com/", socs=soc, br="02-physics")
for slug, name, lvl, soc in [("certified-welder", "Certified Welder", "isced-3", "51-4121"), ("senior-certified-welding-inspector", "Senior Certified Welding Inspector", "isced-5", "51-9061"), ("certified-welding-engineer", "Certified Welding Engineer", "isced-6", "17-2141"), ("certified-welding-educator", "Certified Welding Educator", "isced-5", "25-1194"), ("certified-robotic-arc-welding", "Certified Robotic Arc Welding", "isced-4", "51-4122"), ("certified-welding-supervisor", "Certified Welding Supervisor", "isced-4", "51-1011"), ("certified-radiographic-interpreter", "Certified Radiographic Interpreter", "isced-4", "51-9061")]:
    R("aws-" + slug, "certification", tier(lvl), lvl, "AWS " + name, "American Welding Society", "https://www.aws.org/certification/", socs=soc, br="03-chemistry 02-physics")

LICENSES = {"nnaap-cna", "nabp-mpje", "nbome-comlex", "navle", "nbce", "apmle", "adex-dental", "gmc-plab", "mcc-mccqe", "amc-cat", "nmc-cbt", "amftrb", "aswb-bachelors", "aswb-clinical"}
for id, name, body, url, lvl, socs, br in [
    ("ptcb-cpht", "Certified Pharmacy Technician", "Pharmacy Technician Certification Board", "https://www.ptcb.org/", "isced-4", "29-2052", "03-chemistry " + H),
    ("nha-excpt", "Certified Pharmacy Technician, ExCPT", "National Healthcareer Association", "https://www.nhanow.com/", "isced-4", "29-2052", "03-chemistry"),
    ("aama-cma", "Certified Medical Assistant", "American Association of Medical Assistants", "https://www.aama-ntl.org/", "isced-4", "31-9092", H),
    ("amt-rma", "Registered Medical Assistant", "American Medical Technologists", "https://americanmedtech.org/", "isced-4", "31-9092", H),
    ("nha-ccma", "Certified Clinical Medical Assistant", "National Healthcareer Association", "https://www.nhanow.com/", "isced-4", "31-9092", H),
    ("nha-cpt", "Certified Phlebotomy Technician", "National Healthcareer Association", "https://www.nhanow.com/", "isced-4", "31-9097", H),
    ("ascp-pbt", "Phlebotomy Technician PBT", "ASCP Board of Certification", "https://www.ascp.org/content/board-of-certification", "isced-4", "31-9097", H),
    ("nha-cet", "Certified EKG Technician", "National Healthcareer Association", "https://www.nhanow.com/", "isced-4", "29-2031", H),
    ("nnaap-cna", "Nurse Aide Certification, NNAAP", "National Council of State Boards of Nursing", "https://www.ncsbn.org/", "isced-3", "31-1131", H),
    ("danb-cda", "Certified Dental Assistant", "Dental Assisting National Board", "https://www.danb.org/", "isced-4", "31-9091", H),
    ("nbstsa-cst", "Certified Surgical Technologist", "National Board of Surgical Technology and Surgical Assisting", "https://www.nbstsa.org/", "isced-5", "29-2055", H),
    ("hspa-crcst", "Certified Registered Central Service Technician", "Healthcare Sterile Processing Association", "https://myhspa.org/", "isced-4", "31-9093", H),
    ("abo-cert", "ABO Basic Certification, Opticianry", "American Board of Opticianry and National Contact Lens Examiners", "https://abo-ncle.org/", "isced-4", "29-2081", "02-physics"),
    ("aapc-cpc", "Certified Professional Coder", "AAPC", "https://www.aapc.com/", "isced-4", "29-9021", H),
    ("ahima-rhit", "Registered Health Information Technician", "AHIMA", "https://www.ahima.org/", "isced-5", "29-9021", "04-information"),
    ("ahima-rhia", "Registered Health Information Administrator", "AHIMA", "https://www.ahima.org/", "isced-6", "11-9111", "04-information"),
    ("ahima-ccs", "Certified Coding Specialist", "AHIMA", "https://www.ahima.org/", "isced-4", "29-9021", H),
    ("nremt-emr", "Emergency Medical Responder", "National Registry of Emergency Medical Technicians", "https://www.nremt.org/", "isced-3", "29-2042", H),
    ("nremt-aemt", "Advanced EMT", "National Registry of Emergency Medical Technicians", "https://www.nremt.org/", "isced-4", "29-2042", H),
    ("nremt-paramedic", "Nationally Registered Paramedic", "National Registry of Emergency Medical Technicians", "https://www.nremt.org/", "isced-5", "29-2043", H),
    ("nbrc-crt", "Certified Respiratory Therapist", "National Board for Respiratory Care", "https://www.nbrc.org/", "isced-5", "29-1126", H),
    ("nbrc-rrt", "Registered Respiratory Therapist", "National Board for Respiratory Care", "https://www.nbrc.org/", "isced-5", "29-1126", H),
    ("arrt-ct", "ARRT Computed Tomography", "American Registry of Radiologic Technologists", "https://www.arrt.org/", "isced-5", "29-2034", "02-physics " + H),
    ("arrt-mr", "ARRT Magnetic Resonance Imaging", "American Registry of Radiologic Technologists", "https://www.arrt.org/", "isced-5", "29-2035", "02-physics " + H),
    ("arrt-mammography", "ARRT Mammography", "American Registry of Radiologic Technologists", "https://www.arrt.org/", "isced-5", "29-2034", "02-physics " + H),
    ("arrt-radiation-therapy", "ARRT Radiation Therapy", "American Registry of Radiologic Technologists", "https://www.arrt.org/", "isced-5", "29-1124", "02-physics " + H),
    ("ardms-rdms", "Registered Diagnostic Medical Sonographer", "ARDMS", "https://www.ardms.org/", "isced-5", "29-2032", "02-physics " + H),
    ("ardms-rdcs", "Registered Diagnostic Cardiac Sonographer", "ARDMS", "https://www.ardms.org/", "isced-5", "29-2032", "02-physics " + H),
    ("ardms-rvt", "Registered Vascular Technologist", "ARDMS", "https://www.ardms.org/", "isced-5", "29-2031", "02-physics " + H),
    ("nmtcb-cnmt", "Certified Nuclear Medicine Technologist", "Nuclear Medicine Technology Certification Board", "https://www.nmtcb.org/", "isced-5", "29-2033", "02-physics " + H),
    ("ascp-mlt", "Medical Laboratory Technician MLT", "ASCP Board of Certification", "https://www.ascp.org/content/board-of-certification", "isced-5", "29-2012", "03-chemistry " + H),
    ("ascp-mls", "Medical Laboratory Scientist MLS", "ASCP Board of Certification", "https://www.ascp.org/content/board-of-certification", "isced-6", "29-2011", "03-chemistry " + H),
    ("nbcot-otr", "Occupational Therapist Registered", "National Board for Certification in Occupational Therapy", "https://www.nbcot.org/", "isced-7", "29-1122", H),
    ("nbcot-cota", "Certified Occupational Therapy Assistant", "National Board for Certification in Occupational Therapy", "https://www.nbcot.org/", "isced-5", "31-2011", H),
    ("npte-pta", "NPTE for Physical Therapist Assistants", "Federation of State Boards of Physical Therapy", "https://www.fsbpt.org/", "isced-5", "31-2021", H),
    ("cdr-rdn", "Registered Dietitian Nutritionist", "Commission on Dietetic Registration", "https://www.cdrnet.org/", "isced-7", "29-1031", "03-chemistry " + H),
    ("cdr-ndtr", "Nutrition and Dietetics Technician, Registered", "Commission on Dietetic Registration", "https://www.cdrnet.org/", "isced-5", "29-2051", H),
    ("asha-ccc-slp", "Certificate of Clinical Competence in Speech-Language Pathology", "American Speech-Language-Hearing Association", "https://www.asha.org/certification/", "isced-7", "29-1127", "07-mind"),
    ("asha-ccc-a", "Certificate of Clinical Competence in Audiology", "American Speech-Language-Hearing Association", "https://www.asha.org/certification/", "isced-8", "29-1181", "02-physics " + H),
    ("boc-at", "Certified Athletic Trainer", "Board of Certification for the Athletic Trainer", "https://bocatc.org/", "isced-7", "29-9091", H),
    ("nccpa-panre", "Physician Assistant Recertification, PANRE-LA", "NCCPA", "https://www.nccpa.net/", "isced-7", "29-1071", H),
    ("ancc-fnp", "Family Nurse Practitioner Certification, FNP-BC", "American Nurses Credentialing Center", "https://www.nursingworld.org/certification/", "isced-7", "29-1171", H),
    ("ancc-pmhnp", "Psychiatric-Mental Health Nurse Practitioner, PMHNP-BC", "American Nurses Credentialing Center", "https://www.nursingworld.org/certification/", "isced-7", "29-1171", "07-mind " + H),
    ("ancc-agpcnp", "Adult-Gerontology Primary Care NP, AGPCNP-BC", "American Nurses Credentialing Center", "https://www.nursingworld.org/certification/", "isced-7", "29-1171", H),
    ("ancc-ne-bc", "Nurse Executive, NE-BC", "American Nurses Credentialing Center", "https://www.nursingworld.org/certification/", "isced-7", "11-9111", H),
    ("ancc-medsurg", "Medical-Surgical Nursing, MEDSURG-BC", "American Nurses Credentialing Center", "https://www.nursingworld.org/certification/", "isced-6", "29-1141", H),
    ("aanpcb-fnp", "Family Nurse Practitioner, FNP-C", "American Academy of Nurse Practitioners Certification Board", "https://www.aanpcert.org/", "isced-7", "29-1171", H),
    ("aacn-ccrn", "CCRN Critical Care Nursing", "American Association of Critical-Care Nurses", "https://www.aacn.org/certification", "isced-6", "29-1141", H),
    ("bcen-cen", "Certified Emergency Nurse", "Board of Certification for Emergency Nursing", "https://bcen.org/", "isced-6", "29-1141", H),
    ("oncc-ocn", "Oncology Certified Nurse", "Oncology Nursing Certification Corporation", "https://www.oncc.org/", "isced-6", "29-1141", H),
    ("ncc-rnc-ob", "Inpatient Obstetric Nursing, RNC-OB", "National Certification Corporation", "https://www.nccwebsite.org/", "isced-6", "29-1141", H),
    ("pncb-cpn", "Certified Pediatric Nurse", "Pediatric Nursing Certification Board", "https://www.pncb.org/", "isced-6", "29-1141", H),
    ("cci-cnor", "CNOR Perioperative Nursing", "Competency and Credentialing Institute", "https://www.cc-institute.org/", "isced-6", "29-1141", H),
    ("nbcrna-nce", "National Certification Examination for Nurse Anesthetists", "NBCRNA", "https://www.nbcrna.com/", "isced-8", "29-1151", "03-chemistry " + H),
    ("amcb-cnm", "Certified Nurse-Midwife", "American Midwifery Certification Board", "https://www.amcbmidwife.org/", "isced-7", "29-1161", H),
    ("cbdce-cdces", "Certified Diabetes Care and Education Specialist", "Certification Board for Diabetes Care and Education", "https://www.cbdce.org/", "isced-6", "29-1141", H),
    ("iblce-ibclc", "International Board Certified Lactation Consultant", "IBLCE", "https://iblce.org/", "isced-5", "29-9099", H),
    ("wocncb-cwocn", "Certified Wound Ostomy Continence Nurse", "WOCN Certification Board", "https://www.wocncb.org/", "isced-6", "29-1141", H),
    ("nabp-mpje", "Multistate Pharmacy Jurisprudence Examination", "National Association of Boards of Pharmacy", "https://nabp.pharmacy/programs/examinations/mpje/", "isced-7", "29-1051", ""),
    ("bps-bcps", "Board Certified Pharmacotherapy Specialist", "Board of Pharmacy Specialties", "https://bpsweb.org/", "isced-8", "29-1051", "03-chemistry " + H),
    ("bps-bcop", "Board Certified Oncology Pharmacist", "Board of Pharmacy Specialties", "https://bpsweb.org/", "isced-8", "29-1051", "03-chemistry " + H),
    ("nbome-comlex", "COMLEX-USA", "National Board of Osteopathic Medical Examiners", "https://www.nbome.org/", "isced-7", "29-1215 29-1216", "03-chemistry " + H),
    ("abim", "Internal Medicine Board Certification", "American Board of Internal Medicine", "https://www.abim.org/", "isced-8", "29-1216", H),
    ("abfm", "Family Medicine Board Certification", "American Board of Family Medicine", "https://www.theabfm.org/", "isced-8", "29-1215", H),
    ("abp", "Pediatrics Board Certification", "American Board of Pediatrics", "https://www.abp.org/", "isced-8", "29-1221", H),
    ("abs", "General Surgery Board Certification", "American Board of Surgery", "https://www.absurgery.org/", "isced-8", "29-1249", H),
    ("abem", "Emergency Medicine Board Certification", "American Board of Emergency Medicine", "https://www.abem.org/", "isced-8", "29-1214", H),
    ("abpn", "Psychiatry Board Certification", "American Board of Psychiatry and Neurology", "https://www.abpn.org/", "isced-8", "29-1223", "07-mind " + H),
    ("abr", "Diagnostic Radiology Board Certification", "American Board of Radiology", "https://www.theabr.org/", "isced-8", "29-1224", "02-physics " + H),
    ("aba-anesthesiology", "Anesthesiology Board Certification", "American Board of Anesthesiology", "https://www.theaba.org/", "isced-8", "29-1211", "03-chemistry " + H),
    ("abog", "Obstetrics and Gynecology Board Certification", "American Board of Obstetrics and Gynecology", "https://www.abog.org/", "isced-8", "29-1218", H),
    ("abpath", "Pathology Board Certification", "American Board of Pathology", "https://www.abpath.org/", "isced-8", "29-1222", H),
    ("abd", "Dermatology Board Certification", "American Board of Dermatology", "https://www.abderm.org/", "isced-8", "29-1213", H),
    ("abop", "Ophthalmology Board Certification", "American Board of Ophthalmology", "https://abop.org/", "isced-8", "29-1241", "02-physics " + H),
    ("abos", "Orthopaedic Surgery Board Certification", "American Board of Orthopaedic Surgery", "https://www.abos.org/", "isced-8", "29-1242", H),
    ("abu", "Urology Board Certification", "American Board of Urology", "https://www.abu.org/", "isced-8", "29-1229", H),
    ("abpmr", "Physical Medicine and Rehabilitation Board Certification", "American Board of Physical Medicine and Rehabilitation", "https://www.abpmr.org/", "isced-8", "29-1229", H),
    ("nbeo", "National Board of Examiners in Optometry Exams", "NBEO", "https://www.optometry.org/", "isced-7", "29-1041", "02-physics " + H),
    ("navle", "North American Veterinary Licensing Examination", "International Council for Veterinary Assessment", "https://www.icva.net/", "isced-7", "29-1131", H),
    ("vtne", "Veterinary Technician National Examination", "American Association of Veterinary State Boards", "https://www.aavsb.org/", "isced-5", "29-2056", H),
    ("nbce", "NBCE Chiropractic Examinations", "National Board of Chiropractic Examiners", "https://www.nbce.org/", "isced-7", "29-1011", H),
    ("apmle", "American Podiatric Medical Licensing Examination", "National Board of Podiatric Medical Examiners", "https://www.apmle.org/", "isced-7", "29-1081", H),
    ("adex-dental", "ADEX Dental Licensure Examination", "American Board of Dental Examiners", "https://adexexams.org/", "isced-7", "29-1021", H),
    ("nbdhe", "National Board Dental Hygiene Examination", "Joint Commission on National Dental Examinations", "https://jcnde.ada.org/", "isced-5", "29-1292", H),
    ("gmc-plab", "PLAB Professional and Linguistic Assessments Board", "General Medical Council", "https://www.gmc-uk.org/registration-and-licensing/join-the-register/plab", "isced-7", "29-1216", H),
    ("mcc-mccqe", "MCCQE Part I", "Medical Council of Canada", "https://mcc.ca/", "isced-7", "29-1216", H),
    ("amc-cat", "AMC CAT MCQ Examination", "Australian Medical Council", "https://www.amc.org.au/", "isced-7", "29-1216", H),
    ("nmc-cbt", "NMC Test of Competence", "Nursing and Midwifery Council", "https://www.nmc.org.uk/", "isced-6", "29-1141", H),
    ("nbcc-nce", "National Counselor Examination", "National Board for Certified Counselors", "https://www.nbcc.org/", "isced-7", "21-1014", "07-mind"),
    ("nbcc-ncmhce", "National Clinical Mental Health Counseling Examination", "National Board for Certified Counselors", "https://www.nbcc.org/", "isced-7", "21-1014", "07-mind"),
    ("bacb-bcba", "Board Certified Behavior Analyst", "Behavior Analyst Certification Board", "https://www.bacb.com/", "isced-7", "21-1014", "07-mind"),
    ("bacb-rbt", "Registered Behavior Technician", "Behavior Analyst Certification Board", "https://www.bacb.com/", "isced-3", "31-1122", "07-mind"),
    ("icrc-adc", "IC&RC Alcohol and Drug Counselor", "International Certification and Reciprocity Consortium", "https://internationalcredentialing.org/", "isced-6", "21-1011", "07-mind"),
    ("amftrb", "AMFTRB Marital and Family Therapy National Examination", "Association of Marital and Family Therapy Regulatory Boards", "https://amftrb.org/", "isced-7", "21-1013", "07-mind"),
    ("aswb-bachelors", "ASWB Bachelors Examination", "Association of Social Work Boards", "https://www.aswb.org/", "isced-6", "21-1021", "07-mind"),
    ("aswb-clinical", "ASWB Clinical Examination", "Association of Social Work Boards", "https://www.aswb.org/", "isced-7", "21-1029", "07-mind"),
    ("aha-bls", "Basic Life Support Provider", "American Heart Association", "https://cpr.heart.org/", "isced-3", "", H),
    ("aha-acls", "Advanced Cardiovascular Life Support", "American Heart Association", "https://cpr.heart.org/", "isced-5", "", H),
    ("aha-pals", "Pediatric Advanced Life Support", "American Heart Association", "https://cpr.heart.org/", "isced-5", "", H),
    ("htcc-cht", "Certified Hand Therapist", "Hand Therapy Certification Commission", "https://www.htcc.org/", "isced-7", "29-1122", H),
    ("nsca-cscs", "Certified Strength and Conditioning Specialist", "National Strength and Conditioning Association", "https://www.nsca.com/", "isced-6", "39-9031", H),
    ("ace-cpt", "ACE Certified Personal Trainer", "American Council on Exercise", "https://www.acefitness.org/", "isced-4", "39-9031", H),
    ("nasm-cpt", "NASM Certified Personal Trainer", "National Academy of Sports Medicine", "https://www.nasm.org/", "isced-4", "39-9031", H),
    ("acsm-cep", "ACSM Certified Clinical Exercise Physiologist", "American College of Sports Medicine", "https://www.acsm.org/", "isced-7", "29-1128", H),
    ("ncra-rpr", "Registered Professional Reporter", "National Court Reporters Association", "https://www.ncra.org/", "isced-5", "27-3092", "lang-en"),
    ("cchi-chi", "Certified Healthcare Interpreter", "Certification Commission for Healthcare Interpreters", "https://cchicertification.org/", "isced-5", "27-3091", "lang-foreign"),
    ("nbcmi-cmi", "Certified Medical Interpreter", "National Board of Certification for Medical Interpreters", "https://www.certifiedmedicalinterpreters.org/", "isced-5", "27-3091", "lang-foreign"),
]:
    R(id, "license" if id in LICENSES else "certification", tier(lvl), lvl, name, body, url, socs=socs, br=br)
for id, name, body, url in [
    ("mcat", "MCAT", "Association of American Medical Colleges", "https://students-residents.aamc.org/taking-mcat-exam/taking-mcat-exam"),
    ("dat", "Dental Admission Test", "American Dental Association", "https://www.ada.org/"),
    ("oat", "Optometry Admission Test", "Association of Schools and Colleges of Optometry", "https://optometriceducation.org/"),
]:
    R(id, "exam", G, "isced-7", name, body, url, br="03-chemistry 02-physics " + H)

for slug, name, lvl, soc in [("tech", "Tech+", "isced-3", "15-1232"), ("network", "Network+", "isced-4", "15-1231"), ("linux", "Linux+", "isced-4", "15-1244"), ("cloud", "Cloud+", "isced-4", "15-1244"), ("server", "Server+", "isced-4", "15-1244"), ("cybersecurity-analyst", "CySA+", "isced-5", "15-1212"), ("pentest", "PenTest+", "isced-5", "15-1299"), ("securityx", "SecurityX", "isced-6", "15-1212"), ("data", "Data+", "isced-4", "15-2051"), ("project", "Project+", "isced-4", "13-1082"), ("datasys", "DataSys+", "isced-4", "15-1242"), ("cloud-essentials", "Cloud Essentials+", "isced-3", "15-1232"), ("datax", "DataX", "isced-6", "15-2051")]:
    R("comptia-" + slug.replace("-analyst", ""), "certification", tier(lvl), lvl, "CompTIA " + name, "CompTIA", "https://www.comptia.org/certifications/" + slug, socs=soc, br="04-information")
CISCO = "https://www.cisco.com/site/us/en/learn/training-certifications/certifications/"
for id, name, lvl, soc, path in [
    ("cisco-ccst-networking", "Cisco Certified Support Technician Networking", "isced-3", "15-1232", "support/ccst-networking/index.html"),
    ("cisco-ccst-cybersecurity", "Cisco Certified Support Technician Cybersecurity", "isced-3", "15-1212", "support/ccst-cybersecurity/index.html"),
    ("cisco-ccna", "Cisco CCNA", "isced-5", "15-1241", "enterprise/ccna/index.html"),
    ("cisco-ccnp-enterprise", "Cisco CCNP Enterprise", "isced-6", "15-1241", "enterprise/ccnp-enterprise/index.html"),
    ("cisco-ccnp-security", "Cisco CCNP Security", "isced-6", "15-1212", "security/ccnp-security/index.html"),
    ("cisco-ccie-enterprise", "Cisco CCIE Enterprise Infrastructure", "isced-7", "15-1241", "enterprise/ccie-enterprise-infrastructure/index.html"),
    ("cisco-cyberops-associate", "Cisco CyberOps Associate", "isced-5", "15-1212", "cyberops/cyberops-associate/index.html"),
    ("cisco-ccna-automation", "Cisco CCNA Automation", "isced-5", "15-1252", "index.html"),
    ("cisco-ccnp-data-center", "Cisco CCNP Data Center", "isced-6", "15-1241", "data-center/ccnp-data-center/index.html"),
]:
    R(id, "certification", tier(lvl), lvl, name, "Cisco", CISCO + path, socs=soc, br="04-information")
for slug, name, lvl, soc in [("cloud-practitioner", "Cloud Practitioner", "isced-4", "15-1232"), ("ai-practitioner", "AI Practitioner", "isced-4", "15-2051"), ("solutions-architect-associate", "Solutions Architect Associate", "isced-5", "15-1241"), ("developer-associate", "Developer Associate", "isced-5", "15-1252"), ("sysops-admin-associate", "CloudOps Engineer Associate", "isced-5", "15-1244"), ("data-engineer-associate", "Data Engineer Associate", "isced-5", "15-1243"), ("machine-learning-engineer-associate", "Machine Learning Engineer Associate", "isced-5", "15-2051"), ("solutions-architect-professional", "Solutions Architect Professional", "isced-6", "15-1241"), ("devops-engineer-professional", "DevOps Engineer Professional", "isced-6", "15-1252"), ("security-specialty", "Security Specialty", "isced-6", "15-1212"), ("advanced-networking-specialty", "Advanced Networking Specialty", "isced-6", "15-1241"), ("generative-ai-developer-professional", "Generative AI Developer Professional", "isced-6", "15-2051")]:
    R("aws-" + slug, "certification", tier(lvl), lvl, "AWS Certified " + name, "Amazon Web Services", "https://aws.amazon.com/certification/certified-" + slug + "/", socs=soc, br="04-information")
for code, slug, name, lvl, soc in [("az-900", "azure-fundamentals", "Azure Fundamentals", "isced-4", "15-1232"), ("az-104", "azure-administrator", "Azure Administrator Associate", "isced-5", "15-1244"), ("az-204", "azure-developer", "Azure Developer Associate", "isced-5", "15-1252"), ("az-305", "azure-solutions-architect", "Azure Solutions Architect Expert", "isced-6", "15-1241"), ("az-400", "devops-engineer", "DevOps Engineer Expert", "isced-6", "15-1252"), ("az-500", "azure-security-engineer", "Azure Security Engineer Associate", "isced-5", "15-1212"), ("ai-900", "azure-ai-fundamentals", "Azure AI Fundamentals", "isced-4", "15-2051"), ("ai-102", "azure-ai-engineer", "Azure AI Engineer Associate", "isced-5", "15-2051"), ("dp-900", "azure-data-fundamentals", "Azure Data Fundamentals", "isced-4", "15-1242"), ("dp-700", "fabric-data-engineer-associate", "Fabric Data Engineer Associate", "isced-5", "15-1243"), ("sc-900", "security-compliance-and-identity-fundamentals", "Security, Compliance, and Identity Fundamentals", "isced-4", "15-1212"), ("sc-200", "security-operations-analyst", "Security Operations Analyst Associate", "isced-5", "15-1212"), ("pl-900", "power-platform-fundamentals", "Power Platform Fundamentals", "isced-4", "15-1211"), ("pl-300", "data-analyst-associate", "Power BI Data Analyst Associate", "isced-5", "15-2051")]:
    R("ms-" + code, "certification", tier(lvl), lvl, "Microsoft Certified: " + name, "Microsoft", "https://learn.microsoft.com/en-us/credentials/certifications/" + slug + "/", socs=soc, br="04-information")
for slug, name, lvl, soc in [("cloud-digital-leader", "Cloud Digital Leader", "isced-4", "15-1232"), ("cloud-engineer", "Associate Cloud Engineer", "isced-5", "15-1244"), ("cloud-architect", "Professional Cloud Architect", "isced-6", "15-1241"), ("data-engineer", "Professional Data Engineer", "isced-6", "15-1243"), ("cloud-developer", "Professional Cloud Developer", "isced-6", "15-1252"), ("cloud-security-engineer", "Professional Cloud Security Engineer", "isced-6", "15-1212"), ("cloud-network-engineer", "Professional Cloud Network Engineer", "isced-6", "15-1241"), ("machine-learning-engineer", "Professional Machine Learning Engineer", "isced-6", "15-2051"), ("cloud-devops-engineer", "Professional Cloud DevOps Engineer", "isced-6", "15-1252"), ("cloud-database-engineer", "Professional Cloud Database Engineer", "isced-6", "15-1242")]:
    R("gcp-" + slug, "certification", tier(lvl), lvl, "Google Cloud " + name, "Google Cloud", "https://cloud.google.com/learn/certification/" + slug, socs=soc, br="04-information")
LF = "https://training.linuxfoundation.org/certification/"
for id, name, body, url, lvl, soc in [
    ("lpi-linux-essentials", "Linux Essentials", "Linux Professional Institute", "https://www.lpi.org/our-certifications/linux-essentials-overview/", "isced-3", "15-1232"),
    ("lpic-1", "LPIC-1 Linux Administrator", "Linux Professional Institute", "https://www.lpi.org/our-certifications/lpic-1-overview/", "isced-4", "15-1244"),
    ("lpic-2", "LPIC-2 Linux Engineer", "Linux Professional Institute", "https://www.lpi.org/our-certifications/lpic-2-overview/", "isced-5", "15-1244"),
    ("lpic-3", "LPIC-3 Enterprise Professional", "Linux Professional Institute", "https://www.lpi.org/our-certifications/lpic-3-overview/", "isced-6", "15-1244"),
    ("rhcsa", "Red Hat Certified System Administrator", "Red Hat", "https://www.redhat.com/en/services/certification/rhcsa", "isced-5", "15-1244"),
    ("rhce", "Red Hat Certified Engineer", "Red Hat", "https://www.redhat.com/en/services/certification/rhce", "isced-6", "15-1244"),
    ("lfcs", "Linux Foundation Certified System Administrator", "The Linux Foundation", LF + "linux-foundation-certified-sysadmin-lfcs/", "isced-5", "15-1244"),
    ("cka", "Certified Kubernetes Administrator", "Cloud Native Computing Foundation", LF + "certified-kubernetes-administrator-cka/", "isced-6", "15-1244"),
    ("ckad", "Certified Kubernetes Application Developer", "Cloud Native Computing Foundation", LF + "certified-kubernetes-application-developer-ckad/", "isced-6", "15-1252"),
    ("cks", "Certified Kubernetes Security Specialist", "Cloud Native Computing Foundation", LF + "certified-kubernetes-security-specialist/", "isced-6", "15-1212"),
    ("kcna", "Kubernetes and Cloud Native Associate", "Cloud Native Computing Foundation", LF + "kubernetes-cloud-native-associate/", "isced-4", "15-1244"),
    ("cncf-pca", "Prometheus Certified Associate", "Cloud Native Computing Foundation", LF + "prometheus-certified-associate/", "isced-5", "15-1244"),
    ("isc2-cissp", "CISSP", "ISC2", "https://www.isc2.org/certifications/cissp", "isced-7", "15-1212"),
    ("isc2-sscp", "SSCP", "ISC2", "https://www.isc2.org/certifications/sscp", "isced-5", "15-1212"),
    ("isc2-ccsp", "CCSP", "ISC2", "https://www.isc2.org/certifications/ccsp", "isced-7", "15-1212"),
    ("isc2-cc", "Certified in Cybersecurity", "ISC2", "https://www.isc2.org/certifications/cc", "isced-4", "15-1212"),
    ("isc2-csslp", "CSSLP", "ISC2", "https://www.isc2.org/certifications/csslp", "isced-7", "15-1252"),
    ("isaca-cism", "CISM", "ISACA", "https://www.isaca.org/credentialing/cism", "isced-7", "11-3021"),
    ("isaca-cisa", "CISA", "ISACA", "https://www.isaca.org/credentialing/cisa", "isced-6", "13-2011"),
    ("isaca-crisc", "CRISC", "ISACA", "https://www.isaca.org/credentialing/crisc", "isced-7", "15-1212"),
    ("isaca-cgeit", "CGEIT", "ISACA", "https://www.isaca.org/credentialing/cgeit", "isced-7", "11-3021"),
    ("ec-council-ceh", "Certified Ethical Hacker", "EC-Council", "https://www.eccouncil.org/train-certify/certified-ethical-hacker-ceh/", "isced-5", "15-1212"),
    ("offsec-oscp", "OffSec Certified Professional", "OffSec", "https://www.offsec.com/courses/pen-200/", "isced-6", "15-1212"),
    ("giac-gsec", "GIAC Security Essentials", "GIAC", "https://www.giac.org/certifications/security-essentials-gsec/", "isced-5", "15-1212"),
    ("giac-gcih", "GIAC Certified Incident Handler", "GIAC", "https://www.giac.org/certifications/certified-incident-handler-gcih/", "isced-6", "15-1212"),
    ("giac-gpen", "GIAC Penetration Tester", "GIAC", "https://www.giac.org/certifications/penetration-tester-gpen/", "isced-6", "15-1212"),
    ("itil-4-foundation", "ITIL 4 Foundation", "PeopleCert", "https://www.peoplecert.org/", "isced-4", "15-1299"),
    ("prince2-foundation", "PRINCE2 Foundation", "PeopleCert", "https://www.peoplecert.org/", "isced-4", "13-1082"),
    ("pmi-capm", "Certified Associate in Project Management", "Project Management Institute", "https://www.pmi.org/certifications/certified-associate-capm", "isced-5", "13-1082"),
    ("pmi-acp", "PMI Agile Certified Practitioner", "Project Management Institute", "https://www.pmi.org/certifications/agile-acp", "isced-6", "13-1082"),
    ("pmi-pgmp", "Program Management Professional", "Project Management Institute", "https://www.pmi.org/certifications/program-management-pgmp", "isced-7", "11-9199"),
    ("scrum-psm-i", "Professional Scrum Master I", "Scrum.org", "https://www.scrum.org/assessments/professional-scrum-master-i-certification", "isced-5", "13-1082"),
    ("csm", "Certified ScrumMaster", "Scrum Alliance", "https://www.scrumalliance.org/", "isced-5", "13-1082"),
    ("salesforce-admin", "Salesforce Certified Platform Administrator", "Salesforce", "https://trailhead.salesforce.com/credentials/administrator", "isced-5", "15-1211"),
    ("salesforce-pd1", "Salesforce Certified Platform Developer", "Salesforce", "https://trailhead.salesforce.com/credentials/platformdeveloperi", "isced-5", "15-1252"),
    ("oracle-java-ocp", "Oracle Certified Professional, Java SE Developer", "Oracle", "https://education.oracle.com/", "isced-5", "15-1252"),
    ("hashicorp-terraform", "HashiCorp Certified Terraform Associate", "HashiCorp", "https://developer.hashicorp.com/certifications/infrastructure-automation", "isced-5", "15-1244"),
    ("vmware-vcp-dcv", "VMware Certified Professional, Data Center Virtualization", "Broadcom", "https://www.broadcom.com/support/education/vmware/certification", "isced-5", "15-1244"),
    ("juniper-jncia", "Juniper JNCIA-Junos", "Juniper Networks", "https://www.juniper.net/us/en/training/certification.html", "isced-4", "15-1241"),
    ("paloalto-pcnse", "Palo Alto Networks Certified Network Security Engineer", "Palo Alto Networks", "https://www.paloaltonetworks.com/services/education/certification", "isced-6", "15-1212"),
    ("fortinet-fcp", "Fortinet Certified Professional, Network Security", "Fortinet", "https://training.fortinet.com/", "isced-5", "15-1212"),
    ("tableau-data-analyst", "Tableau Certified Data Analyst", "Salesforce", "https://www.tableau.com/learn/certification", "isced-5", "15-2051"),
    ("certiport-mos", "Microsoft Office Specialist", "Certiport", "https://certiport.pearsonvue.com/", "isced-3", "43-9061"),
    ("certiport-its-python", "IT Specialist Python", "Certiport", "https://certiport.pearsonvue.com/", "isced-3", "15-1252"),
    ("apple-app-dev-swift", "App Development with Swift Certified User", "Apple", "https://certiport.pearsonvue.com/", "isced-3", "15-1252"),
    ("unity-certified-user", "Unity Certified User Programmer", "Unity Technologies", "https://unity.com/products/unity-certifications", "isced-3", "15-1252"),
    ("databricks-de-associate", "Databricks Certified Data Engineer Associate", "Databricks", "https://www.databricks.com/learn/certification", "isced-5", "15-1243"),
    ("snowflake-snowpro-core", "SnowPro Core Certification", "Snowflake", "https://learn.snowflake.com/en/certifications/", "isced-5", "15-1242"),
    ("mongodb-associate-dev", "MongoDB Associate Developer", "MongoDB", "https://www.mongodb.com/", "isced-5", "15-1252"),
    ("google-it-support", "Google IT Support Professional Certificate", "Google", "https://grow.google/certificates/it-support/", "isced-4", "15-1232"),
    ("google-data-analytics", "Google Data Analytics Professional Certificate", "Google", "https://grow.google/certificates/data-analytics/", "isced-4", "15-2051"),
    ("cwnp-cwna", "Certified Wireless Network Administrator", "CWNP", "https://www.cwnp.com/", "isced-5", "15-1241"),
    ("nvidia-nca-genl", "NVIDIA Certified Associate, Generative AI LLMs", "NVIDIA", "https://www.nvidia.com/en-us/learn/certification/", "isced-5", "15-2051"),
]:
    R(id, "certification", tier(lvl), lvl, name, body, url, socs=soc, br="04-information")

for lv in ("i", "ii", "iii"):
    R("cfa-level-" + lv, "exam", P, "isced-7", f"CFA Program Level {lv.upper()}", "CFA Institute", "https://www.cfainstitute.org/programs/cfa-program", socs="13-2051", br=F)
FIN_LIC = {"irs-ea", "nmls-safe-mlo", "arello-real-estate", "naic-insurance-producer", "aqb-certified-residential"}
for id, name, body, url, lvl, soc in [
    ("caia", "Chartered Alternative Investment Analyst", "CAIA Association", "https://caia.org/", "isced-7", "13-2051"),
    ("garp-frm", "Financial Risk Manager", "GARP", "https://www.garp.org/frm", "isced-7", "13-2054"),
    ("cfp", "CERTIFIED FINANCIAL PLANNER", "CFP Board", "https://www.cfp.net/", "isced-6", "13-2052"),
    ("ima-cma", "Certified Management Accountant", "Institute of Management Accountants", "https://www.imanet.org/", "isced-6", "13-2011"),
    ("iia-cia", "Certified Internal Auditor", "The Institute of Internal Auditors", "https://www.theiia.org/en/certifications/cia/", "isced-6", "13-2011"),
    ("acfe-cfe", "Certified Fraud Examiner", "Association of Certified Fraud Examiners", "https://www.acfe.com/", "isced-6", "13-2061"),
    ("irs-ea", "Enrolled Agent, Special Enrollment Examination", "Internal Revenue Service", "https://www.irs.gov/tax-professionals/enrolled-agents", "isced-6", "13-2082"),
    ("chfc", "Chartered Financial Consultant", "The American College of Financial Services", "https://www.theamericancollege.edu/", "isced-6", "13-2052"),
    ("clu", "Chartered Life Underwriter", "The American College of Financial Services", "https://www.theamericancollege.edu/", "isced-6", "13-2053"),
    ("acca", "ACCA Qualification", "Association of Chartered Certified Accountants", "https://www.accaglobal.com/", "isced-6", "13-2011"),
    ("cima-cgma", "CIMA Professional Qualification", "Chartered Institute of Management Accountants", "https://www.aicpa-cima.com/", "isced-6", "13-2011"),
    ("icaew-aca", "ICAEW ACA", "ICAEW", "https://www.icaew.com/", "isced-7", "13-2011"),
    ("cpa-canada", "CPA Canada Common Final Examination", "CPA Canada", "https://www.cpacanada.ca/", "isced-7", "13-2011"),
    ("ca-anz", "Chartered Accountant, CA ANZ", "Chartered Accountants Australia and New Zealand", "https://www.charteredaccountantsanz.com/", "isced-7", "13-2011"),
    ("icai-ca", "Chartered Accountant, India", "Institute of Chartered Accountants of India", "https://www.icai.org/", "isced-7", "13-2011"),
    ("cpa-australia", "CPA Program, Australia", "CPA Australia", "https://www.cpaaustralia.com.au/", "isced-7", "13-2011"),
    ("acams-cams", "Certified Anti-Money Laundering Specialist", "ACAMS", "https://www.acams.org/", "isced-6", "13-2099"),
    ("aba-crcm", "Certified Regulatory Compliance Manager", "American Bankers Association", "https://www.aba.com/", "isced-6", "13-1041"),
    ("cpcu", "Chartered Property Casualty Underwriter", "The Institutes", "https://www.theinstitutes.org/", "isced-6", "13-2053"),
    ("aqb-certified-residential", "Certified Residential Real Property Appraiser", "Appraiser Qualifications Board", "https://www.appraisalfoundation.org/", "isced-6", "13-2023"),
    ("nmls-safe-mlo", "SAFE Mortgage Loan Originator Test", "Nationwide Multistate Licensing System", "https://mortgage.nationwidelicensingsystem.org/", "isced-4", "13-2072"),
    ("arello-real-estate", "Real Estate Salesperson License", "ARELLO", "https://www.arello.org/", "isced-4", "41-9022"),
    ("naic-insurance-producer", "Insurance Producer License", "National Association of Insurance Commissioners", "https://content.naic.org/", "isced-4", "41-3021"),
    ("cmt", "Chartered Market Technician", "CMT Association", "https://cmtassociation.org/", "isced-7", "13-2051"),
    ("cfa-esg", "CFA Institute Certificate in ESG Investing", "CFA Institute", "https://www.cfainstitute.org/", "isced-6", "13-2051"),
    ("afp-ctp", "Certified Treasury Professional", "Association for Financial Professionals", "https://www.afponline.org/", "isced-6", "11-3031"),
    ("payrollorg-cpp", "Certified Payroll Professional", "PayrollOrg", "https://payroll.org/", "isced-5", "43-3051"),
    ("aipb-cb", "Certified Bookkeeper", "AIPB", "https://www.aipb.org/", "isced-4", "43-3031"),
    ("shrm-cp", "SHRM Certified Professional", "SHRM", "https://www.shrm.org/credentials", "isced-6", "13-1071"),
    ("hrci-phr", "Professional in Human Resources", "HR Certification Institute", "https://www.hrci.org/", "isced-6", "13-1071"),
    ("ascm-cscp", "ASCM Certified Supply Chain Professional", "Association for Supply Chain Management", "https://www.ascm.org/", "isced-6", "13-1081"),
    ("ism-cpsm", "Certified Professional in Supply Management", "Institute for Supply Management", "https://www.ismworld.org/", "isced-6", "13-1023"),
]:
    R(id, "license" if id in FIN_LIC else "certification", tier(lvl), lvl, name, body, url, socs=soc, br=F)
FQ = "https://www.finra.org/registration-exams-ce/qualification-exams/"
for id, name, body, url, soc in [
    ("finra-sie", "Securities Industry Essentials", "FINRA", FQ + "securities-industry-essentials-exam", "41-3031"),
    ("finra-series-6", "Series 6 Investment Company and Variable Contracts Products Representative", "FINRA", FQ + "series6", "41-3031"),
    ("finra-series-24", "Series 24 General Securities Principal", "FINRA", FQ + "series24", "11-3031"),
    ("finra-series-79", "Series 79 Investment Banking Representative", "FINRA", FQ + "series79", "13-2051"),
    ("finra-series-82", "Series 82 Private Securities Offerings Representative", "FINRA", FQ + "series82", "41-3031"),
    ("finra-series-99", "Series 99 Operations Professional", "FINRA", FQ + "series99", "43-4011"),
    ("finra-series-57", "Series 57 Securities Trader", "FINRA", FQ + "series57", "41-3031"),
    ("finra-series-27", "Series 27 Financial and Operations Principal", "FINRA", FQ + "series27", "11-3031"),
    ("finra-series-4", "Series 4 Registered Options Principal", "FINRA", FQ + "series4", "11-3031"),
    ("finra-series-9-10", "Series 9 and 10 General Securities Sales Supervisor", "FINRA", FQ + "series9-10", "41-1012"),
    ("nasaa-series-63", "Series 63 Uniform Securities Agent State Law", "NASAA", "https://www.nasaa.org/exams/", "41-3031"),
    ("nasaa-series-65", "Series 65 Uniform Investment Adviser Law", "NASAA", "https://www.nasaa.org/exams/", "13-2052"),
    ("nasaa-series-66", "Series 66 Uniform Combined State Law", "NASAA", "https://www.nasaa.org/exams/", "13-2052"),
    ("nfa-series-3", "Series 3 National Commodity Futures", "National Futures Association", "https://www.nfa.futures.org/", "41-3031"),
]:
    R(id, "license", P, "isced-6", name, body, url, socs=soc, br=F)
for code, name, lvl in [("fm", "Exam FM Financial Mathematics", "isced-6"), ("fam", "Exam FAM Fundamentals of Actuarial Mathematics", "isced-6"), ("altam", "Exam ALTAM Advanced Long-Term Actuarial Mathematics", "isced-7"), ("astam", "Exam ASTAM Advanced Short-Term Actuarial Mathematics", "isced-7"), ("srm", "Exam SRM Statistics for Risk Modeling", "isced-6"), ("pa", "Exam PA Predictive Analytics", "isced-7"), ("atpa", "ATPA Advanced Topics in Predictive Analytics", "isced-7")]:
    R("soa-" + code + "-exam", "exam", P, lvl, "SOA " + name, "Society of Actuaries", "https://www.soa.org/", socs="15-2011", br=F)
R("soa-asa", "certification", P, "isced-7", "Associate of the Society of Actuaries", "Society of Actuaries", "https://www.soa.org/", socs="15-2011", br=F)
R("soa-fsa", "certification", P, "isced-8", "Fellow of the Society of Actuaries", "Society of Actuaries", "https://www.soa.org/", socs="15-2011", br=F)
for code, name, lvl in [("mas-i", "MAS-I Modern Actuarial Statistics I", "isced-6"), ("mas-ii", "MAS-II Modern Actuarial Statistics II", "isced-7"), ("exam-5", "Exam 5 Basic Techniques for Ratemaking and Estimating Claim Liabilities", "isced-7"), ("exam-6", "Exam 6 Regulation and Financial Reporting", "isced-7"), ("exam-7", "Exam 7 Estimation of Policy Liabilities", "isced-7"), ("exam-8", "Exam 8 Advanced Ratemaking", "isced-8"), ("exam-9", "Exam 9 Financial Risk and Rate of Return", "isced-8"), ("acas", "Associate of the Casualty Actuarial Society", "isced-7"), ("fcas", "Fellow of the Casualty Actuarial Society", "isced-8")]:
    R("cas-" + code, "certification" if code in ("acas", "fcas") else "exam", P, lvl, ("" if code in ("acas", "fcas") else "CAS ") + name, "Casualty Actuarial Society", "https://www.casact.org/", socs="15-2011", br=F)

for slug, name, socs, extra in [("chemical", "Chemical", "17-2041", "03-chemistry"), ("civil", "Civil", "17-2051", ""), ("electrical-and-computer", "Electrical and Computer", "17-2071 17-2061", ""), ("environmental", "Environmental", "17-2081", "03-chemistry"), ("industrial-and-systems", "Industrial and Systems", "17-2112", ""), ("mechanical", "Mechanical", "17-2141", ""), ("other-disciplines", "Other Disciplines", "17-2199", "")]:
    R("ncees-fe-" + slug, "license", P, "isced-6", f"FE {name} Exam", "NCEES", "https://ncees.org/exams/fe-exam/", socs=socs, br=(E + " " + extra).strip())
for slug, name, socs, extra in [("agricultural-biological", "Agricultural and Biological Engineering", "17-2021", H), ("architectural", "Architectural Engineering", "17-2051", ""), ("chemical", "Chemical", "17-2041", "03-chemistry"), ("civil-construction", "Civil: Construction", "17-2051", ""), ("civil-geotechnical", "Civil: Geotechnical", "17-2051", ""), ("civil-structural", "Civil: Structural", "17-2051", ""), ("civil-transportation", "Civil: Transportation", "17-2051", ""), ("civil-water-resources", "Civil: Water Resources and Environmental", "17-2051", ""), ("control-systems", "Control Systems", "17-2199", ""), ("electrical-computer", "Electrical and Computer: Computer Engineering", "17-2061", "04-information"), ("electrical-electronics", "Electrical and Computer: Electronics, Controls, and Communications", "17-2072", ""), ("electrical-power", "Electrical and Computer: Power", "17-2071", ""), ("environmental", "Environmental", "17-2081", "03-chemistry"), ("fire-protection", "Fire Protection", "17-2111", "03-chemistry"), ("industrial-systems", "Industrial and Systems", "17-2112", ""), ("mechanical-hvac", "Mechanical: HVAC and Refrigeration", "17-2141", ""), ("mechanical-machine-design", "Mechanical: Machine Design and Materials", "17-2141", ""), ("mechanical-thermal-fluids", "Mechanical: Thermal and Fluid Systems", "17-2141", ""), ("metallurgical", "Metallurgical and Materials", "17-2131", "03-chemistry"), ("mining", "Mining and Mineral Processing", "17-2151", ""), ("naval-architecture", "Naval Architecture and Marine", "17-2121", ""), ("structural-se", "Structural SE", "17-2051", "")]:
    R("ncees-pe-" + slug, "license", P, "isced-7", f"PE {name} Exam", "NCEES", "https://ncees.org/exams/pe-exam/", socs=socs, br=(E + " " + extra).strip())
R("ncees-fs", "license", P, "isced-6", "Fundamentals of Surveying Exam", "NCEES", "https://ncees.org/exams/fs-exam/", socs="17-1022", br=E)
R("ncees-ps", "license", P, "isced-7", "Principles and Practice of Surveying Exam", "NCEES", "https://ncees.org/exams/ps-exam/", socs="17-1022", br=E)
ENG_LIC = {"engc-ceng", "engc-ieng", "engc-engtech", "engineers-canada-peng", "ea-cpeng", "clarb-lare"}
for id, name, body, url, lvl, soc, br in [
    ("engc-ceng", "Chartered Engineer", "Engineering Council", "https://www.engc.org.uk/", "isced-7", "17-2199", E),
    ("engc-ieng", "Incorporated Engineer", "Engineering Council", "https://www.engc.org.uk/", "isced-6", "17-2199", E),
    ("engc-engtech", "Engineering Technician", "Engineering Council", "https://www.engc.org.uk/", "isced-5", "17-3029", E),
    ("engineers-canada-peng", "Professional Engineer, Canada", "Engineers Canada", "https://engineerscanada.ca/", "isced-7", "17-2199", E),
    ("ea-cpeng", "Chartered Professional Engineer, Australia", "Engineers Australia", "https://www.engineersaustralia.org.au/", "isced-7", "17-2199", E),
    ("feani-eur-ing", "EUR ING", "FEANI", "https://www.feani.org/", "isced-7", "17-2199", E),
    ("asq-cqe", "ASQ Certified Quality Engineer", "ASQ", "https://asq.org/cert/quality-engineer", "isced-6", "17-2112", F),
    ("asq-cqa", "ASQ Certified Quality Auditor", "ASQ", "https://asq.org/cert/quality-auditor", "isced-6", "13-1041", F),
    ("asq-cssgb", "ASQ Certified Six Sigma Green Belt", "ASQ", "https://asq.org/cert/six-sigma-green-belt", "isced-5", "17-2112", F),
    ("asq-cssbb", "ASQ Certified Six Sigma Black Belt", "ASQ", "https://asq.org/cert/six-sigma-black-belt", "isced-6", "17-2112", F),
    ("asq-cqt", "ASQ Certified Quality Technician", "ASQ", "https://asq.org/cert/quality-technician", "isced-5", "17-3026", F),
    ("usgbc-leed-ga", "LEED Green Associate", "Green Business Certification Inc.", "https://www.usgbc.org/credentials", "isced-5", "13-1199", "02-physics"),
    ("usgbc-leed-ap", "LEED AP Building Design and Construction", "Green Business Certification Inc.", "https://www.usgbc.org/credentials", "isced-6", "17-1011", "02-physics"),
    ("aee-cem", "Certified Energy Manager", "Association of Energy Engineers", "https://www.aeecenter.org/", "isced-6", "11-9199", "02-physics"),
    ("bcsp-csp", "Certified Safety Professional", "Board of Certified Safety Professionals", "https://www.bcsp.org/", "isced-6", "19-5011", "03-chemistry"),
    ("bcsp-asp", "Associate Safety Professional", "Board of Certified Safety Professionals", "https://www.bcsp.org/", "isced-6", "19-5011", "03-chemistry"),
    ("bcsp-chst", "Construction Health and Safety Technician", "Board of Certified Safety Professionals", "https://www.bcsp.org/", "isced-4", "19-5012", "03-chemistry"),
    ("abih-cih", "Certified Industrial Hygienist", "Board for Global EHS Credentialing", "https://www.abih.org/", "isced-7", "19-5011", "03-chemistry"),
    ("ihmm-chmm", "Certified Hazardous Materials Manager", "Institute of Hazardous Materials Management", "https://ihmm.org/", "isced-6", "19-5011", "03-chemistry"),
    ("solidworks-cswp", "Certified SOLIDWORKS Professional", "Dassault Systemes", "https://www.solidworks.com/solidworks-certification-program", "isced-5", "17-3013", E),
    ("autodesk-acp-autocad", "Autodesk Certified Professional in AutoCAD", "Autodesk", "https://www.autodesk.com/certification/", "isced-5", "17-3011", "02-physics"),
    ("nicet-fire-alarm", "NICET Fire Alarm Systems", "NICET", "https://www.nicet.org/", "isced-5", "17-3023", "02-physics"),
    ("nicet-transportation", "NICET Transportation Construction Inspection", "NICET", "https://www.nicet.org/", "isced-5", "17-3022", "02-physics"),
    ("agp-dge", "Diplomate, Geotechnical Engineering", "Academy of Geo-Professionals", "https://www.geoprofessionals.org/", "isced-8", "17-2051", E),
    ("ampp-coating-inspector", "AMPP Coating Inspector", "Association for Materials Protection and Performance", "https://www.ampp.org/", "isced-5", "51-9061", "03-chemistry"),
    ("aiche-ccpsc", "CCPS Certified Process Safety Professional", "AIChE", "https://www.aiche.org/", "isced-7", "17-2041", "03-chemistry"),
    ("incose-csep", "INCOSE Certified Systems Engineering Professional", "INCOSE", "https://www.incose.org/", "isced-7", "17-2199", E),
    ("ncarb-certificate", "NCARB Certificate", "NCARB", "https://www.ncarb.org/", "isced-7", "17-1011", "02-physics"),
    ("clarb-lare", "Landscape Architect Registration Examination", "CLARB", "https://www.clarb.org/", "isced-7", "17-1012", H),
    ("aicp", "American Institute of Certified Planners", "American Planning Association", "https://www.planning.org/aicp/", "isced-7", "19-3051", ""),
    ("gisci-gisp", "GIS Professional", "GIS Certification Institute", "https://www.gisci.org/", "isced-6", "15-1299", "04-information"),
    ("asprs-cp", "ASPRS Certified Photogrammetrist", "ASPRS", "https://www.asprs.org/", "isced-6", "17-1021", "02-physics"),
]:
    R(id, "license" if id in ENG_LIC else "certification", tier(lvl), lvl, name, body, url, socs=soc, br=br)

LAW = "lang-en 07-mind"
for id, name, body, url, lvl, soc, kind in [
    ("ncbex-mpre", "Multistate Professional Responsibility Examination", "NCBE", "https://www.ncbex.org/exams/mpre", "isced-7", "23-1011", "license"),
    ("ncbex-mbe", "Multistate Bar Examination", "NCBE", "https://www.ncbex.org/exams/mbe", "isced-7", "23-1011", "license"),
    ("ncbex-mee", "Multistate Essay Examination", "NCBE", "https://www.ncbex.org/exams/mee", "isced-7", "23-1011", "license"),
    ("ncbex-mpt", "Multistate Performance Test", "NCBE", "https://www.ncbex.org/exams/mpt", "isced-7", "23-1011", "license"),
    ("ncbex-nextgen", "NextGen Bar Exam", "NCBE", "https://www.ncbex.org/exams/nextgen", "isced-7", "23-1011", "license"),
    ("ca-bar", "California Bar Examination", "State Bar of California", "https://www.calbar.ca.gov/Admissions/Examinations", "isced-7", "23-1011", "license"),
    ("ny-bar", "New York Bar Examination", "New York State Board of Law Examiners", "https://www.nybarexam.org/", "isced-7", "23-1011", "license"),
    ("sra-sqe1", "Solicitors Qualifying Examination 1", "Solicitors Regulation Authority", "https://sqe.sra.org.uk/", "isced-7", "23-1011", "license"),
    ("sra-sqe2", "Solicitors Qualifying Examination 2", "Solicitors Regulation Authority", "https://sqe.sra.org.uk/", "isced-7", "23-1011", "license"),
    ("flsc-nca", "NCA Assessments", "Federation of Law Societies of Canada", "https://flsc.ca/national-committee-on-accreditation-nca/", "isced-7", "23-1011", "exam"),
    ("in-aibe", "All India Bar Examination", "Bar Council of India", "https://www.barcouncilofindia.org/", "isced-7", "23-1011", "license"),
    ("jp-bar", "Japan National Bar Examination", "Ministry of Justice, Japan", "https://www.moj.go.jp/", "isced-7", "23-1011", "license"),
    ("uspto-patent-bar", "Registration Examination for Patent Practitioners", "United States Patent and Trademark Office", "https://www.uspto.gov/learning-and-resources/patent-and-trademark-practitioners/becoming-patent-practitioner", "isced-6", "23-1011", "license"),
    ("nala-cp", "Certified Paralegal", "NALA, The Paralegal Association", "https://nala.org/", "isced-5", "23-2011", "certification"),
    ("nfpa-pace", "Paralegal Advanced Competency Exam", "National Federation of Paralegal Associations", "https://www.paralegals.org/", "isced-6", "23-2011", "certification"),
    ("ncsc-court-interpreter", "Court Interpreter Certification Examination", "National Center for State Courts", "https://www.ncsc.org/", "isced-6", "27-3091", "certification"),
    ("fcice", "Federal Court Interpreter Certification Examination", "Administrative Office of the U.S. Courts", "https://www.uscourts.gov/services-forms/federal-court-interpreters", "isced-6", "27-3091", "certification"),
    ("ata-certified-translator", "ATA Certified Translator", "American Translators Association", "https://www.atanet.org/certification/", "isced-6", "27-3091", "certification"),
    ("nna-notary-signing-agent", "Notary Signing Agent Certification", "National Notary Association", "https://www.nationalnotary.org/", "isced-3", "43-4199", "certification"),
    ("iapp-cipp-us", "Certified Information Privacy Professional", "IAPP", "https://iapp.org/certify/cipp/", "isced-6", "23-1011", "certification"),
]:
    R(id, kind, tier(lvl), lvl, name, body, url, socs=soc, br=LAW)
R("lsat", "exam", G, "isced-7", "LSAT", "Law School Admission Council", "https://www.lsac.org/lsat", br=LAW)

ED = "00-learning-to-learn"
ED_LIC = {"tx-texes", "ca-cbest", "ca-cset", "ny-nystce", "fl-ftce", "ma-mtel", "uk-qts", "in-ctet", "praxis-core", "praxis-plt", "praxis-slla", "edtpa"}
for id, name, body, url, lvl, soc in [
    ("praxis-core", "Praxis Core Academic Skills for Educators", "ETS", "https://praxis.ets.org/", "isced-6", "25-2021"),
    ("praxis-plt", "Praxis Principles of Learning and Teaching", "ETS", "https://praxis.ets.org/", "isced-6", "25-2021"),
    ("praxis-slla", "School Leaders Licensure Assessment", "ETS", "https://praxis.ets.org/", "isced-7", "11-9032"),
    ("praxis-tech-ed", "Praxis Technology and Engineering Education", "ETS", "https://praxis.ets.org/", "isced-6", "25-2032"),
    ("edtpa", "edTPA", "Pearson", "https://www.edtpa.com/", "isced-6", "25-2021"),
    ("nbpts", "National Board Certification", "National Board for Professional Teaching Standards", "https://www.nbpts.org/", "isced-7", "25-2031"),
    ("tx-texes", "TExES Texas Educator Certification Examinations", "Texas Education Agency", "https://www.tx.nesinc.com/", "isced-6", "25-2021"),
    ("ca-cbest", "California Basic Educational Skills Test", "Commission on Teacher Credentialing", "https://www.ctcexams.nesinc.com/", "isced-6", "25-2021"),
    ("ca-cset", "California Subject Examinations for Teachers", "Commission on Teacher Credentialing", "https://www.ctcexams.nesinc.com/", "isced-6", "25-2031"),
    ("ca-ctel", "CTEL Certificate of Teaching English Learners", "Commission on Teacher Credentialing", "https://www.ctcexams.nesinc.com/", "isced-6", "25-2031"),
    ("ny-nystce", "New York State Teacher Certification Examinations", "New York State Education Department", "https://www.nystce.nesinc.com/", "isced-6", "25-2021"),
    ("fl-ftce", "Florida Teacher Certification Examinations", "Florida Department of Education", "https://www.fl.nesinc.com/", "isced-6", "25-2021"),
    ("ma-mtel", "Massachusetts Tests for Educator Licensure", "Massachusetts Department of Elementary and Secondary Education", "https://www.mtel.nesinc.com/", "isced-6", "25-2021"),
    ("cambridge-celta", "CELTA", "Cambridge English", "https://www.cambridgeenglish.org/teaching-english/teaching-qualifications/celta/", "isced-5", "25-3011"),
    ("cambridge-delta", "DELTA", "Cambridge English", "https://www.cambridgeenglish.org/teaching-english/teaching-qualifications/delta/", "isced-7", "25-3011"),
    ("cambridge-tkt", "Teaching Knowledge Test", "Cambridge English", "https://www.cambridgeenglish.org/teaching-english/teaching-qualifications/tkt/", "isced-4", "25-3011"),
    ("trinity-certtesol", "Trinity CertTESOL", "Trinity College London", "https://www.trinitycollege.com/", "isced-5", "25-3011"),
    ("cda-credential", "Child Development Associate Credential", "Council for Professional Recognition", "https://www.cdacouncil.org/", "isced-4", "25-2011"),
    ("uk-qts", "Qualified Teacher Status", "Department for Education, England", "https://www.gov.uk/guidance/qualified-teacher-status-qts", "isced-6", "25-2021"),
    ("in-ctet", "Central Teacher Eligibility Test", "Central Board of Secondary Education", "https://ctet.nic.in/", "isced-6", "25-2021"),
    ("ams-montessori", "AMS Montessori Teacher Credential", "American Montessori Society", "https://amshq.org/", "isced-6", "25-2012"),
    ("ami-montessori", "AMI Montessori Diploma", "Association Montessori Internationale", "https://montessori-ami.org/", "isced-6", "25-2012"),
    ("rid-nic", "National Interpreter Certification", "Registry of Interpreters for the Deaf", "https://rid.org/", "isced-6", "27-3091"),
    ("ala-apa-cpla", "Certified Public Library Administrator", "ALA-Allied Professional Association", "https://www.ala.org/", "isced-7", "25-4022"),
    ("nbcc-ncsc", "National Certified School Counselor", "National Board for Certified Counselors", "https://www.nbcc.org/", "isced-7", "21-1012"),
]:
    R(id, "license" if id in ED_LIC else "certification", tier(lvl), lvl, name, body, url, socs=soc, br=ED)
for id, name, body, url, br, lang in [
    ("in-ugc-net", "UGC NET", "National Testing Agency, India", "https://ugcnet.nta.nic.in/", ED, None),
    ("in-ugc-net-sanskrit", "UGC NET Sanskrit", "National Testing Agency, India", "https://ugcnet.nta.nic.in/", "lang-foreign", "sa"),
    ("in-csir-net", "CSIR NET Junior Research Fellowship", "National Testing Agency, India", "https://csirnet.nta.nic.in/", "01-mathematics 02-physics", None),
]:
    R(id, "exam", G, "isced-7", name, body, url, socs="" if lang else "25-1199", br=br, language=lang, levels=[] if lang else None)
for id, name, body, url in [
    ("de-habilitation", "Habilitation", "Kultusministerkonferenz", "https://www.kmk.org/"),
    ("fr-hdr", "Habilitation a diriger des recherches", "Ministere de l'Enseignement superieur et de la Recherche", "https://www.enseignementsup-recherche.gouv.fr/"),
    ("fr-qualification-cnu", "Qualification aux fonctions de maitre de conferences", "Conseil national des universites", "https://www.galaxie.enseignementsup-recherche.gouv.fr/"),
]:
    R(id, "certification", G, "isced-8", name, body, url, socs="25-1199", br=ED)
for id, name, body, url, lvl in [
    ("clep", "CLEP College-Level Examination Program", "College Board", "https://clep.collegeboard.org/", "isced-5"),
    ("dsst", "DSST Credit-by-Exam", "Prometric", "https://getcollegecredit.com/", "isced-5"),
    ("putnam", "William Lowell Putnam Mathematical Competition", "Mathematical Association of America", "https://maa.org/putnam/", "isced-6"),
]:
    R(id, "exam", U, lvl, name, body, url, br="01-mathematics 00-learning-to-learn")
for id, name, body, url, lvl in [
    ("gre", "GRE General Test", "ETS", "https://www.ets.org/gre.html", "isced-6"),
    ("gre-math-subject", "GRE Mathematics Subject Test", "ETS", "https://www.ets.org/gre.html", "isced-6"),
    ("gre-physics-subject", "GRE Physics Subject Test", "ETS", "https://www.ets.org/gre.html", "isced-6"),
    ("gre-psychology-subject", "GRE Psychology Subject Test", "ETS", "https://www.ets.org/gre.html", "isced-6"),
    ("gmat", "GMAT Focus Edition", "GMAC", "https://www.mba.com/exams/gmat-exam", "isced-6"),
    ("in-gate", "Graduate Aptitude Test in Engineering", "Indian Institutes of Technology and Indian Institute of Science", "https://gate2026.iitg.ac.in/", "isced-6"),
    ("in-cat", "Common Admission Test", "Indian Institutes of Management", "https://iimcat.ac.in/", "isced-6"),
    ("cn-kaoyan", "National Postgraduate Entrance Examination", "National Education Examinations Authority", "https://www.neea.edu.cn/", "isced-6"),
]:
    R(id, "exam", G, "isced-7", name, body, url, br="01-mathematics 00-learning-to-learn")

SAFE_LIC = {"tx-tcole", "fl-cjstc", "ca-post-basic", "nrc-reactor-operator", "nrc-senior-reactor-operator", "atf-ffl", "cbp-customs-broker"}
for id, name, body, url, lvl, soc, br in [
    ("ifsac-firefighter-i", "Firefighter I", "International Fire Service Accreditation Congress", "https://ifsac.org/", "isced-3", "33-2011", "03-chemistry"),
    ("ifsac-firefighter-ii", "Firefighter II", "International Fire Service Accreditation Congress", "https://ifsac.org/", "isced-4", "33-2011", "03-chemistry"),
    ("proboard-fire-officer-i", "Fire Officer I", "National Board on Fire Service Professional Qualifications", "https://www.theproboard.org/", "isced-4", "33-1021", "03-chemistry"),
    ("proboard-fire-instructor-i", "Fire Instructor I", "National Board on Fire Service Professional Qualifications", "https://www.theproboard.org/", "isced-4", "33-1021", ED),
    ("proboard-hazmat-technician", "Hazardous Materials Technician", "National Board on Fire Service Professional Qualifications", "https://www.theproboard.org/", "isced-4", "33-2011", "03-chemistry"),
    ("nfpa-cfps", "Certified Fire Protection Specialist", "NFPA", "https://www.nfpa.org/", "isced-6", "33-2021", "03-chemistry"),
    ("ca-post-basic", "POST Basic Certificate", "California Commission on Peace Officer Standards and Training", "https://post.ca.gov/", "isced-4", "33-3051", "07-mind"),
    ("tx-tcole", "Texas Peace Officer License", "Texas Commission on Law Enforcement", "https://www.tcole.texas.gov/", "isced-4", "33-3051", "07-mind"),
    ("fl-cjstc", "Florida Law Enforcement Officer Certification", "Florida Department of Law Enforcement", "https://www.fdle.state.fl.us/", "isced-4", "33-3051", "07-mind"),
    ("apco-tc", "APCO Public Safety Telecommunicator", "APCO International", "https://www.apcointl.org/", "isced-3", "43-5031", ""),
    ("aca-cco", "Certified Corrections Officer", "American Correctional Association", "https://www.aca.org/", "isced-4", "33-3012", "07-mind"),
    ("asis-cpp", "Certified Protection Professional", "ASIS International", "https://www.asisonline.org/certification/", "isced-6", "33-9032", ""),
    ("asis-psp", "Physical Security Professional", "ASIS International", "https://www.asisonline.org/certification/", "isced-6", "33-9032", ""),
    ("iaem-cem", "Certified Emergency Manager", "International Association of Emergency Managers", "https://www.iaem.org/", "isced-6", "11-9161", ""),
    ("fema-ics-100", "IS-100 Introduction to the Incident Command System", "FEMA Emergency Management Institute", "https://training.fema.gov/is/", "isced-3", "11-9161", ""),
    ("redcross-lifeguard", "Lifeguarding Certification", "American Red Cross", "https://www.redcross.org/take-a-class/lifeguarding", "isced-3", "33-9092", H),
    ("nols-wfr", "Wilderness First Responder", "NOLS", "https://nols.edu/en/coursefinder/wilderness-medicine/", "isced-4", "29-2042", H),
    ("ibsc-flight-paramedic", "Certified Flight Paramedic", "International Board of Specialty Certification", "https://www.ibscertifications.org/", "isced-5", "29-2043", H),
    ("iaai-cfi", "IAAI Certified Fire Investigator", "International Association of Arson Investigators", "https://www.firearson.com/", "isced-6", "33-2021", "03-chemistry"),
    ("abc-criminalistics", "Diplomate, American Board of Criminalistics", "American Board of Criminalistics", "https://www.criminalistics.com/", "isced-6", "19-4092", "03-chemistry"),
    ("iai-latent-print", "IAI Certified Latent Print Examiner", "International Association for Identification", "https://www.theiai.org/", "isced-6", "19-4092", ""),
    ("nrc-reactor-operator", "NRC Reactor Operator License", "U.S. Nuclear Regulatory Commission", "https://www.nrc.gov/reactors/operator-licensing.html", "isced-5", "51-8011", "02-physics"),
    ("nrc-senior-reactor-operator", "NRC Senior Reactor Operator License", "U.S. Nuclear Regulatory Commission", "https://www.nrc.gov/reactors/operator-licensing.html", "isced-6", "51-8011", "02-physics"),
    ("abhp-chp", "Certified Health Physicist", "American Board of Health Physics", "https://hps1.org/aahp/", "isced-7", "19-5011", "02-physics"),
    ("atf-ffl", "Federal Firearms License", "Bureau of Alcohol, Tobacco, Firearms and Explosives", "https://www.atf.gov/firearms/federal-firearms-licenses", "isced-3", "", ""),
    ("cbp-customs-broker", "Customs Broker License Exam", "U.S. Customs and Border Protection", "https://www.cbp.gov/trade/programs-administration/customs-brokers/license-examination-notice-examination", "isced-6", "13-1041", ""),
]:
    R(id, "license" if id in SAFE_LIC else "certification", tier(lvl), lvl, name, body, url, socs=soc, br=br)

AG = "05-biophysics 03-chemistry"
for id, name, body, url, lvl, soc in [
    ("asa-cca", "Certified Crop Adviser", "American Society of Agronomy", "https://www.certifiedcropadviser.org/", "isced-6", "13-1199"),
    ("asa-cpag", "Certified Professional Agronomist", "American Society of Agronomy", "https://www.agronomy.org/certifications", "isced-6", "19-1013"),
    ("sssa-cpss", "Certified Professional Soil Scientist", "Soil Science Society of America", "https://www.soils.org/certifications", "isced-6", "19-1013"),
    ("saf-cf", "SAF Certified Forester", "Society of American Foresters", "https://www.eforester.org/", "isced-6", "19-1032"),
    ("isa-certified-arborist", "ISA Certified Arborist", "International Society of Arboriculture", "https://www.isa-arbor.com/Credentials", "isced-4", "37-3013"),
    ("isa-bcma", "ISA Board Certified Master Arborist", "International Society of Arboriculture", "https://www.isa-arbor.com/Credentials", "isced-6", "37-3013"),
    ("asfmra-afm", "Accredited Farm Manager", "American Society of Farm Managers and Rural Appraisers", "https://www.asfmra.org/", "isced-6", "11-9013"),
    ("asfmra-ara", "Accredited Rural Appraiser", "American Society of Farm Managers and Rural Appraisers", "https://www.asfmra.org/", "isced-6", "13-2023"),
    ("arpas-pas", "Professional Animal Scientist", "American Registry of Professional Animal Scientists", "https://www.arpas.org/", "isced-6", "19-1011"),
    ("ioia-organic-inspector", "Organic Inspector Training", "International Organic Inspectors Association", "https://www.ioia.net/", "isced-4", "45-2011"),
    ("usda-grain-inspector", "Licensed Grain Inspector", "USDA Federal Grain Inspection Service", "https://www.ams.usda.gov/about-ams/programs-offices/federal-grain-inspection-service", "isced-4", "45-2011"),
    ("gcsaa-cgcs", "Certified Golf Course Superintendent", "Golf Course Superintendents Association of America", "https://www.gcsaa.org/", "isced-6", "37-1012"),
    ("tws-cwb", "Certified Wildlife Biologist", "The Wildlife Society", "https://wildlife.org/", "isced-6", "19-1023"),
    ("afs-cfp", "Certified Fisheries Professional", "American Fisheries Society", "https://fisheries.org/", "isced-6", "19-1023"),
    ("ia-cit", "Certified Irrigation Technician", "Irrigation Association", "https://www.irrigation.org/", "isced-4", "37-3011"),
    ("afa-cf", "AFA Certified Farrier", "American Farrier's Association", "https://americanfarriers.org/", "isced-4", "45-2093"),
    ("aphis-accredited-vet", "USDA Accredited Veterinarian", "USDA APHIS", "https://www.aphis.usda.gov/nvap", "isced-7", "29-1131"),
]:
    R(id, "license" if id in ("usda-grain-inspector", "aphis-accredited-vet") else "certification", tier(lvl), lvl, name, body, url, socs=soc, br=AG)

FAA = "https://www.faa.gov/licenses_certificates/airmen_certification"
for id, name, body, url, lvl, soc in [
    ("faa-sport-pilot", "Sport Pilot Certificate", "Federal Aviation Administration", "https://www.faa.gov/pilots/become", "isced-3", "53-2012"),
    ("faa-commercial-pilot", "Commercial Pilot Certificate", "Federal Aviation Administration", "https://www.faa.gov/pilots/become", "isced-5", "53-2012"),
    ("faa-instrument-rating", "Instrument Rating", "Federal Aviation Administration", "https://www.faa.gov/pilots/become", "isced-4", "53-2012"),
    ("faa-atp", "Airline Transport Pilot Certificate", "Federal Aviation Administration", "https://www.faa.gov/pilots/become", "isced-6", "53-2011"),
    ("faa-cfi", "Flight Instructor Certificate", "Federal Aviation Administration", "https://www.faa.gov/pilots/become", "isced-5", "53-2012"),
    ("faa-part-107", "Remote Pilot Certificate, Part 107", "Federal Aviation Administration", "https://www.faa.gov/uas/commercial_operators/become_a_drone_pilot", "isced-3", "53-2012"),
    ("faa-amt", "Aviation Mechanic Certificate, Airframe and Powerplant", "Federal Aviation Administration", "https://www.faa.gov/mechanics/become", "isced-5", "49-3011"),
    ("faa-ia", "Inspection Authorization", "Federal Aviation Administration", "https://www.faa.gov/mechanics/become", "isced-5", "49-3011"),
    ("faa-dispatcher", "Aircraft Dispatcher Certificate", "Federal Aviation Administration", FAA, "isced-4", "43-5032"),
    ("faa-parachute-rigger", "Parachute Rigger Certificate", "Federal Aviation Administration", FAA, "isced-4", "49-9099"),
    ("faa-flight-attendant", "Certificate of Demonstrated Proficiency, Flight Attendant", "Federal Aviation Administration", FAA, "isced-3", "53-2031"),
    ("faa-atcs", "Air Traffic Control Specialist Certification", "Federal Aviation Administration", "https://www.faa.gov/jobs/career_fields/aviation_careers", "isced-5", "53-2021"),
    ("easa-ppl", "EASA Private Pilot Licence", "European Union Aviation Safety Agency", "https://www.easa.europa.eu/", "isced-4", "53-2012"),
    ("easa-atpl", "EASA Airline Transport Pilot Licence", "European Union Aviation Safety Agency", "https://www.easa.europa.eu/", "isced-6", "53-2011"),
    ("easa-part-66", "EASA Part-66 Aircraft Maintenance Licence", "European Union Aviation Safety Agency", "https://www.easa.europa.eu/", "isced-5", "49-3011"),
    ("uk-caa-cpl", "UK CAA Commercial Pilot Licence", "UK Civil Aviation Authority", "https://www.caa.co.uk/", "isced-5", "53-2012"),
    ("tc-cpl", "Transport Canada Commercial Pilot Licence", "Transport Canada", "https://tc.canada.ca/", "isced-5", "53-2012"),
    ("icao-elp", "ICAO Language Proficiency Level 4", "International Civil Aviation Organization", "https://www.icao.int/", "isced-4", "53-2011"),
]:
    R(id, "certification" if id == "icao-elp" else "license", tier(lvl), lvl, name, body, url, socs=soc, br="02-physics")

NMC = "https://www.dco.uscg.mil/nmc/"
for id, name, body, url, lvl, soc in [
    ("uscg-mmc", "Merchant Mariner Credential", "U.S. Coast Guard National Maritime Center", NMC, "isced-3", "53-5011"),
    ("uscg-oupv", "Operator of Uninspected Passenger Vessels", "U.S. Coast Guard National Maritime Center", NMC, "isced-4", "53-5021"),
    ("uscg-master-100", "Master 100 Ton", "U.S. Coast Guard National Maritime Center", NMC, "isced-4", "53-5021"),
    ("uscg-able-seafarer", "Able Seafarer Deck", "U.S. Coast Guard National Maritime Center", NMC, "isced-3", "53-5011"),
    ("uscg-qmed", "Qualified Member of the Engine Department", "U.S. Coast Guard National Maritime Center", NMC, "isced-4", "53-5031"),
    ("uscg-third-mate", "Third Mate Unlimited", "U.S. Coast Guard National Maritime Center", NMC, "isced-6", "53-5021"),
    ("uscg-third-assistant-engineer", "Third Assistant Engineer Unlimited", "U.S. Coast Guard National Maritime Center", NMC, "isced-6", "53-5031"),
    ("uscg-dde", "Designated Duty Engineer", "U.S. Coast Guard National Maritime Center", NMC, "isced-5", "53-5031"),
    ("imo-stcw-basic", "STCW Basic Safety Training", "International Maritime Organization", "https://www.imo.org/en/OurWork/HumanElement/Pages/STCW-Conv-LINK.aspx", "isced-3", "53-5011"),
    ("tsa-twic", "Transportation Worker Identification Credential", "Transportation Security Administration", "https://www.tsa.gov/twic", "isced-3", "53-5011"),
    ("mca-oow", "Officer of the Watch, Unlimited", "Maritime and Coastguard Agency", "https://www.gov.uk/government/organisations/maritime-and-coastguard-agency", "isced-6", "53-5021"),
    ("rya-yachtmaster-offshore", "RYA Yachtmaster Offshore", "Royal Yachting Association", "https://www.rya.org.uk/", "isced-4", "53-5021"),
    ("ussailing-keelboat", "US Sailing Basic Keelboat", "US Sailing", "https://www.ussailing.org/", "isced-3", ""),
    ("asa-101", "ASA 101 Basic Keelboat Sailing", "American Sailing", "https://asa.com/", "isced-3", ""),
    ("padi-open-water", "PADI Open Water Diver", "PADI", "https://www.padi.com/", "isced-3", ""),
    ("padi-divemaster", "PADI Divemaster", "PADI", "https://www.padi.com/", "isced-4", "39-9032"),
    ("padi-instructor", "PADI Open Water Scuba Instructor", "PADI", "https://www.padi.com/", "isced-4", "39-9032"),
    ("adci-commercial-diver", "ADCI Entry Level Tender Diver", "Association of Diving Contractors International", "https://www.adc-int.org/", "isced-4", "49-9092"),
    ("naui-scuba-diver", "NAUI Scuba Diver", "NAUI Worldwide", "https://www.naui.org/", "isced-3", ""),
    ("sams-amsurveyor", "Accredited Marine Surveyor", "Society of Accredited Marine Surveyors", "https://www.marinesurvey.org/", "isced-5", "13-1032"),
]:
    R(id, "license" if id.startswith(("uscg", "mca", "tsa")) else "certification", tier(lvl), lvl, name, body, url, socs=soc, br="02-physics")


def LX(id, name, body, url, lang, lv, br="lang-foreign", mapping=None, editorial=None):
    R(id, "exam", L, lv[0] if lv else editorial, name, body, url, br=br, levels=lv, language=lang)
    rows[-1]["levelProvenance"] = "sourced" if lv else "editorial"
    rows[-1]["levelSource"] = mapping or url if lv else None
    if not lv:
        rows[-1]["levelNote"] = "The awarding body publishes no CEFR mapping; the level is an editorial estimate of its entry level."


CLEC = "Center for Language Education and Cooperation"
for args in [
    ("siele", "SIELE", "Instituto Cervantes", "https://siele.org/", "es", cefr("a1", "c1")),
    ("dele-escolar", "DELE A2/B1 Escolar", "Instituto Cervantes", "https://examenes.cervantes.es/en/dele/what-is-dele", "es", ["cefr-a2", "cefr-b1"]),
    ("tcf", "TCF Test de connaissance du francais", "France Education international", "https://www.france-education-international.fr/en/test/tcf-tout-public", "fr", cefr("a1", "c2")),
    ("tef", "TEF Test d'evaluation de francais", "CCI Paris Ile-de-France", "https://www.lefrancaisdesaffaires.fr/", "fr", cefr("a1", "c2")),
    ("delf-prim", "DELF Prim", "France Education international", "https://www.france-education-international.fr/en/diplome/delf-prim", "fr", cefr("a1", "a2")),
    ("osd", "OSD Osterreichisches Sprachdiplom Deutsch", "OSD", "https://www.osd.at/", "de", cefr("a1", "c2")),
    ("testdaf", "TestDaF", "g.a.s.t. TestDaF-Institut", "https://www.testdaf.de/", "de", ["cefr-b2", "cefr-c1"]),
    ("telc-deutsch", "telc Deutsch", "telc gGmbH", "https://www.telc.net/", "de", cefr("a1", "c2")),
    ("dsh", "DSH Deutsche Sprachprufung fur den Hochschulzugang", "Hochschulrektorenkonferenz", "https://www.hrk.de/", "de", ["cefr-b2", "cefr-c1", "cefr-c2"]),
    ("goethe-fit", "Goethe-Zertifikat Fit in Deutsch", "Goethe-Institut", "https://www.goethe.de/en/spr/prf.html", "de", ["cefr-a1", "cefr-a2"]),
    ("celi", "CELI", "Universita per Stranieri di Perugia", "https://www.unistrapg.it/", "it", cefr("a1", "c2")),
    ("plida", "PLIDA", "Societa Dante Alighieri", "https://plida.it/", "it", cefr("a1", "c2")),
    ("caple", "CAPLE Portuguese as a Foreign Language", "CAPLE, Universidade de Lisboa", "https://caple.letras.ulisboa.pt/", "pt", cefr("a1", "c2")),
    ("bjt", "BJT Business Japanese Proficiency Test", "Japan Kanji Aptitude Testing Foundation", "https://www.kanken.or.jp/bjt/english/", "ja", [], "lang-foreign", None, "cefr-b1"),
    ("nat-test", "NAT-TEST Japanese Language Test", "Senmon Kyouiku Publishing", "https://www.nat-test.com/", "ja", [], "lang-foreign", None, "cefr-a1"),
    ("j-test", "J.TEST Practical Japanese Test", "Japanese Language Testing Association", "https://j-test.jp/", "ja", [], "lang-foreign", None, "cefr-a2"),
    ("kanken", "Kanji Kentei", "Japan Kanji Aptitude Testing Foundation", "https://www.kanken.or.jp/", "ja", [], "lang-foreign", None, "cefr-b1"),
    ("eps-topik", "EPS-TOPIK", "Human Resources Development Service of Korea", "https://www.eps.go.kr/", "ko", [], "lang-foreign", None, "cefr-a2"),
    ("klat", "KLAT Korean Language Ability Test", "Korea Educational Testing Service", "https://www.klat.or.kr/", "ko", [], "lang-foreign", None, "cefr-a1"),
    ("hskk", "HSKK HSK Speaking Test", CLEC, "https://www.chinesetest.cn/", "zh", [], "lang-foreign", None, "cefr-a1"),
    ("yct", "YCT Youth Chinese Test", CLEC, "https://www.chinesetest.cn/", "zh", [], "lang-foreign", None, "cefr-a1"),
    ("bct", "BCT Business Chinese Test", CLEC, "https://www.chinesetest.cn/", "zh", [], "lang-foreign", None, "cefr-b1"),
    ("tocfl", "TOCFL Test of Chinese as a Foreign Language", "Steering Committee for the Test of Proficiency, Huayu", "https://tocfl.edu.tw/", "zh", cefr("a1", "c2")),
    ("nt2-staatsexamen", "Staatsexamen Nederlands als tweede taal", "College voor Toetsen en Examens", "https://www.staatsexamensnt2.nl/", "nl", ["cefr-b1", "cefr-b2"]),
    ("tisus", "TISUS Test in Swedish for University Studies", "Stockholm University", "https://www.su.se/", "sv", ["cefr-c1"]),
    ("yki-swedish", "YKI Swedish", "Finnish National Agency for Education", "https://www.oph.fi/en/national-certificates-language-proficiency-yki", "sv", cefr("a1", "c2")),
    ("fi-civil-service-language", "Finnish Civil Service Language Proficiency Certificates", "Finnish National Agency for Education", "https://www.oph.fi/", "fi", ["cefr-b1", "cefr-b2", "cefr-c1"]),
    ("cce-czech", "CCE Czech Language Certificate Exam", "Charles University, Institute for Language and Preparatory Studies", "https://ujop.cuni.cz/", "cs", cefr("a1", "c2")),
    ("czech-permanent-residence", "Czech Language Exam for Permanent Residence", "National Pedagogical Institute of the Czech Republic", "https://cestina-pro-cizince.cz/", "cs", ["cefr-a2"]),
    ("tys", "Turkish Proficiency Exam TYS", "Yunus Emre Institute", "https://tys.yee.org.tr/", "tr", cefr("a1", "c2")),
    ("tomer", "Ankara University TOMER Turkish Proficiency Exam", "Ankara University TOMER", "https://tomer.ankara.edu.tr/", "tr", cefr("a1", "c2")),
    ("yael", "YAEL Hebrew Proficiency Test", "National Institute for Testing and Evaluation", "https://www.nite.org.il/", "he", [], "lang-foreign", None, "cefr-b2"),
    ("samfa", "SAMFA Standard Persian Proficiency Test", "Saadi Foundation", "https://saadifoundation.ir/", "fa", [], "lang-foreign", None, "cefr-a1"),
    ("ukbi", "UKBI Indonesian Language Proficiency Test", "Badan Pengembangan dan Pembinaan Bahasa", "https://ukbi.kemendikdasmen.go.id/", "id", [], "lang-foreign", None, "cefr-b1"),
    ("cu-tfl", "CU-TFL Chulalongkorn Thai as a Foreign Language Test", "Chulalongkorn University", "https://www.chula.ac.th/", "th", [], "lang-foreign", None, "cefr-a1"),
    ("vn-vietnamese-proficiency", "Vietnamese Proficiency Framework Certificate", "Ministry of Education and Training, Vietnam", "https://moet.gov.vn/", "vi", cefr("a1", "c2")),
    ("tamilvu-certificate", "Tamil Virtual Academy Certificate Course", "Tamil Virtual Academy", "https://www.tamilvu.org/", "ta", [], "lang-foreign", None, "cefr-a1"),
    ("ellinomatheia-children", "Certificate of Attainment in Greek for Children", "Centre for the Greek Language", "https://www.greek-language.gr/certification/", "el", cefr("a1", "a2")),
    ("pl-certyfikat-a1-a2", "Certyfikat Polski A1 and A2", "Polish National Agency for Academic Exchange", "https://certyfikatpolski.pl/", "pl", ["cefr-a1", "cefr-a2"]),
    ("celpe-bras-advanced", "Celpe-Bras Avancado Superior", "INEP, Brazil", "https://www.gov.br/inep/pt-br/areas-de-atuacao/avaliacao-e-exames-educacionais/celpe-bras", "pt", ["cefr-c1", "cefr-c2"]),
    ("hsk-advanced", "HSK Advanced Levels 7 to 9", CLEC, "https://www.chinesetest.cn/", "zh", [], "lang-foreign", None, "cefr-c1"),
]:
    LX(*args)
for id, name, body, url, lv in [
    ("toeic", "TOEIC Listening and Reading", "ETS", "https://www.ets.org/toeic.html", cefr("a1", "c1")),
    ("pte-academic", "PTE Academic", "Pearson", "https://www.pearsonpte.com/", cefr("a2", "c2")),
    ("duolingo-english-test", "Duolingo English Test", "Duolingo", "https://englishtest.duolingo.com/", cefr("a2", "c2")),
    ("trinity-ise", "Trinity ISE Integrated Skills in English", "Trinity College London", "https://www.trinitycollege.com/", cefr("a2", "c2")),
    ("trinity-gese", "Trinity GESE Graded Examinations in Spoken English", "Trinity College London", "https://www.trinitycollege.com/", cefr("a1", "c2")),
    ("michigan-met", "Michigan English Test", "Michigan Language Assessment", "https://michiganassessment.org/", cefr("a2", "c1")),
    ("languagecert-esol", "LanguageCert International ESOL", "LanguageCert", "https://www.languagecert.org/", cefr("a1", "c2")),
    ("cambridge-yle-movers", "Cambridge English A1 Movers", "Cambridge English", "https://www.cambridgeenglish.org/exams-and-tests/movers/", ["cefr-a1"]),
    ("cambridge-yle-flyers", "Cambridge English A2 Flyers", "Cambridge English", "https://www.cambridgeenglish.org/exams-and-tests/flyers/", ["cefr-a2"]),
    ("cambridge-linguaskill", "Linguaskill", "Cambridge English", "https://www.cambridgeenglish.org/exams-and-tests/linguaskill/", cefr("a1", "c1")),
    ("celpip", "CELPIP General", "Paragon Testing Enterprises", "https://www.celpip.ca/", cefr("a2", "c1")),
    ("toefl-essentials", "TOEFL Essentials", "ETS", "https://www.ets.org/toefl.html", cefr("a1", "c2")),
]:
    LX(id, name, body, url, "en", lv, br="lang-en")
for lang, lname in [("ar", "Arabic"), ("hi", "Hindi"), ("fa", "Persian"), ("he", "Hebrew"), ("ta", "Tamil"), ("th", "Thai"), ("vi", "Vietnamese"), ("id", "Indonesian"), ("tr", "Turkish"), ("cs", "Czech")]:
    LX("actfl-opi-" + lang, f"ACTFL Oral Proficiency Interview, {lname}", "ACTFL", "https://www.actfl.org/assessments", lang, [], editorial="cefr-a1")
for lang, lname in [("ar", "Arabic"), ("fa", "Persian Farsi"), ("hi", "Hindi"), ("ru", "Russian"), ("zh", "Chinese Mandarin"), ("ko", "Korean"), ("he", "Hebrew"), ("tr", "Turkish")]:
    LX("dlpt-" + lang, f"Defense Language Proficiency Test, {lname}", "Defense Language Institute", "https://www.dliflc.edu/", lang, [], editorial="cefr-b1")

NO_EXAM = {
    "provenance": "editorial",
    "editorialNote": "No recognized proficiency exam exists for these Polingual languages. University courses teach them, but no awarding body certifies a reading or CEFR level.",
    "languages": ["akk", "ang", "cop", "egy", "got", "non", "sux"],
}

OUT.write_text(json.dumps({"languagesWithoutExam": NO_EXAM, "certs": rows}, ensure_ascii=False, indent=1) + "\n")
print(len(rows))
