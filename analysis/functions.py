import re

from wp_functions_aux import get_wp_page_sections, get_date_format
from wp_functions_aux import get_norefs_nolinks_content, get_justtext_content
from wp_functions_aux import get_wp_content_cached
from wp_functions_aux import get_wp_internal_links_flat, get_wp_internal_links_flat_reduced
from wp_functions_aux import get_nocites_nofilenames_content

from wp_functions_aux import normalize_link

from .definitions import ProblemPage

def check_wp_return_all(viet_pages):
    result = []
    for page in viet_pages:
        result.append(ProblemPage(title=page['title']))
    return result

# FIXME not a content!
def check_wp_pages_square_km(viet_pages_content):
    result = []
    for page in viet_pages_content:
        mc = re.findall(r"кв[.]? км", page['content'])
        mc += re.findall(r"кв км", page['content'])
        if mc:
            next_problem = ProblemPage(title=page['title'])
            result.append(next_problem)
    return result

def check_wp_pages_square_m_sup(viet_pages_content):
    result = []
    for page in viet_pages_content:
        mc = re.findall(r"[  ]м\<sup\>2\<\/sup\>", page['content'])
        if mc:
            next_problem = ProblemPage(title=page['title'])
            result.append(next_problem)
    return result

def check_wp_pages_square_km_sup(viet_pages_content):
    result = []
    for page in viet_pages_content:
        mc = re.findall(r"км\<sup\>2\<\/sup\>", page['content'])
        if mc:
            next_problem = ProblemPage(title=page['title'])
            result.append(next_problem)
    return result

def check_wp_pages_watts(viet_pages_content):
    result = []
    for page in viet_pages_content:
        mc = re.findall(r"кВт\/ч", page['content'])
        mc += re.findall(r"кВтч", page['content'])
        mc += re.findall(r"кВт\-ч", page['content'])
        mc += re.findall(r"кВт\.ч", page['content'])
        if mc:
            next_problem = ProblemPage(title=page['title'])
            result.append(next_problem)
    return result

def check_wp_pages_bot_titles(viet_pages_content):
    result = []
    for page in viet_pages_content:
        mc = re.findall(r"<!-- Заголовок добавлен ботом -->", page['content'])
        mc += re.findall(r"<!-- Bot generated title -->", page['content'])
        if mc:
            next_problem = ProblemPage(title=page['title'],counter=len(mc))
            result.append(next_problem)
    return result

def check_wp_pages_bot_archives(viet_pages_content):
    result = []
    for page in viet_pages_content:
        mc = re.findall(r"<!-- Bot retrieved archive -->", page['content'])
        if mc:
            #next_problem = ProblemPage(title=page['title'],counter=len(mc))
            #result.append(next_problem)
            result.append(ProblemPage(title=page['title'],counter=len(mc)))
    return result

def check_wp_centuries(viet_pages_content):
    result = []
    for page in viet_pages_content:
        # allowed in notes and source titles
        norefs_content = get_norefs_nolinks_content(page['content'])
        # "веков" ?..
        mc = re.findall(r"[0-9][  ](век|веком|веку|века|веке|веков|векам|веками|веках)[^а-я]", norefs_content)
        #mc = re.findall(r"[^\n\.]{0,20}[0-9][  ](век|веком|веку|века|веке|веков|векам|веками|веках)[^а-я]", norefs_content)
        if mc:
            result.append(ProblemPage(title=page['title'],counter=len(mc)))
            #result.append(ProblemPage(title=page['title'],counter=len(mc),samples=mc))
    return result

def check_wp_centuries2(viet_pages_content):
    result = []
    for page in viet_pages_content:
        # allowed in notes and source titles
        norefs_content = get_norefs_nolinks_content(page['content'])
        norefs_content = get_nocites_nofilenames_content(norefs_content)
        mc = re.findall(r"[^\n\.]{0,100}[0-9][  ](?:век|веком|веку|века|веке|веков|векам|веками|веках)[^а-я][^\n\.]{0,100}", norefs_content)
        mc2 = []
        for m in mc:
            if not re.search(r"около [0-9]+ веков", m) and \
               not re.search(r"по истечении [0-9]+ веков", m) and \
               not re.search(r"в течение [0-9]+ веков", m) and \
               not re.search(r"по прошествии [0-9]+ веков", m):
                mc2.append(m)
        mc3 = []
        if mc2:
            for m2 in mc2:
                mc3.append(re.findall(r"[0-9][  ](?:век|веком|веку|века|веке|веков|векам|веками|веках)[^а-я]", m2))
            if mc3:
                #result.append(ProblemPage(title=page['title'],counter=len(mc2),samples=mc3))
                result.append(ProblemPage(title=page['title'],counter=len(mc2)))
            else:
                print(f"SMTH wrong with centuries finder! {page['title']}")
                exit(20)
    return result

def check_wp_communes(viet_pages_content):
    result = []
    for page in viet_pages_content:
        # OMG
        if page['title'] == "Пиньо де Беэн, Пьер":
            continue
        samples = []
        mc = re.findall(r"[^\n ]{0,8}коммун[^\n ]{0,5}", page['content'])
        for m in mc:
            if not re.search(r"коммуни", m) and \
              not re.search(r"коммунал", m) and \
              not re.search(r"общин[а-я]{0,2}-коммун", m):
                samples.append(m)
        if samples:
            result.append(ProblemPage(title=page['title'],counter=len(samples)))
    return result

def check_wp_pages_delimiters(viet_pages_content):
    result = []
    for page in viet_pages_content:
        samples = []
        # [ \n]
        mc = re.findall(r".{4}[^№][\| \n][0-9]{1,3}\.[0-9]{3}\.[0-9]{3}[^0-9]", page['content'])
        if mc:
            for m in mc:
                if not re.findall(r"номер", m):
                    m1 = re.findall(r"[0-9]{1,3}\.[0-9]{3}\.[0-9]{3}", m)
                    samples.append(m1[0])
        if samples:
            result.append(ProblemPage(title=page['title'],counter=len(samples),samples=samples))
    return result

def check_wp_pages_direct_googlebooks(viet_pages_content):
    result = []
    for page in viet_pages_content:
        mc = re.findall(r"\[http[s]*\:\/\/books\.google\.", page['content'])
        if mc:
            result.append(ProblemPage(title=page['title'],counter=len(mc)))
    return result

def check_wp_pages_direct_interwikis(viet_pages_content):
    result = []
    for page in viet_pages_content:
        mc = re.findall(r"\[\[\:[a-z]{2,3}\:[^\:]*\]\]", page['content'])
        if mc:
            result.append(ProblemPage(title=page['title'],counter=len(mc)))
    return result

def check_wp_pages_direct_webarchive(viet_pages_content):
    result = []
    for page in viet_pages_content:
        samples = []
        mc = re.findall(r"\[http[s]*://web.archive.org[^ \]\n]*", page['content'])
        if mc:
            for m in mc:
                m1 = re.sub(r'\[http[s]*://web.archive.org/web/[0-9]*/', "", m)
                samples.append(m1.replace('http://','').replace('https://',''))
            result.append(ProblemPage(title=page['title'],counter=len(samples),samples=samples))
    return result

def check_wp_pages_empty(viet_pages_content):
    result = []
    for page in viet_pages_content:
        mc = re.findall(r"{{rq\|[^\}]{0,30}empty[\|}]", page['content'])
        mc += re.findall(r"{{дописать[\|}]", page['content'])
        if mc:
            result.append(ProblemPage(title=page['title'],counter=len(mc)))
    return result

def check_wp_icon_template(viet_pages_content):
    result = []
    for page in viet_pages_content:
        mc = re.findall(r"{{[a-zA-Z]{2} icon}}", page['content'])
        if mc:
            result.append(ProblemPage(title=page['title'],counter=len(mc)))
    return result

def check_wp_isolated(viet_pages_content):
    result = []
    for page in viet_pages_content:
        mc = re.findall(r"{{изолированная статья\||{{изолированная статья}}", page['content'])
        if mc:
            result.append(ProblemPage(title=page['title']))
    return result

def check_wp_links_unavailable(viet_pages_content):
    result = []
    for page in viet_pages_content:
        mc = re.findall(r"{{[Нн]едоступная ссылка", page['content'])
        if mc:
            rx = r"(http[s]?://[^ \|]*)(?:(?!http[s]?://).)*{{Недоступная ссылка"
            # TODO rework hack
            nc = []
            for m in re.findall(rx, page['content']):
                nc.append(m.replace('http://','').replace('https://',''))
            # was
            #  samples=re.findall(rx, page['content'])))
            result.append(ProblemPage(title=page['title'],counter=len(mc),
              samples=nc))
    return result

def check_wp_naked_links(viet_pages_content):
    result = []
    print("we are inside naked links")
    for page in viet_pages_content:
        mc = re.findall(r"\[http[^ ]*\]", page['content'])
        mc += re.findall(r"[^=][^/\?\=\[\|\:]{1}http[s]{0,1}://[^\) \|\<\n]+", page['content'])
        if mc:
            # TODO rework hack
            nc = []
            for m in mc:
                nc.append(m.replace('http://','').replace('https://',''))
            result.append(ProblemPage(title=page['title'],samples=nc))
    return result

def check_wp_links_in_text(viet_pages_content):
    result = []
    print("we are inside check_wp_links_in_text")
    i = 0
    for page in viet_pages_content:
        i = i + 1
        print(str(i) + " / " + str(len(viet_pages_content)) + " " + page['title'])
        just_text = get_justtext_content(page['content'])
        mc = re.findall(r"http[s]*\:\/\/[^ ]*", just_text)
        if mc:
            result.append(ProblemPage(title=page['title'],samples=mc))
    return result

def check_wp_no_cats(viet_pages_content,r):
    result = []
    exclude_templates_raw = get_wp_content_cached(['Участник:KlientosBot/project-tender/Категоризирующие шаблоны'],r)
    # searches for [[:Шаблон: or [[Шаблон: on the page
    exclude_templates = re.findall(r"\[\[[\:]*Шаблон\:([^\|\]\:]*)[\|\]]", exclude_templates_raw[0]['content'])
    for page in viet_pages_content:
        has_cats = False
        for t in exclude_templates:
            t_pattern = re.compile(r"{{{{[ \n]*{0}[ \n]*[\|}}]*".format(t), re.IGNORECASE)
            # print('checking template', t_pattern)
            if re.search(t_pattern, page['content']):
                has_cats = True
                # print(page['title'], "okay by template", t)
        if not re.search(r"\[\[Категория\:", page['content']) and not has_cats:
            result.append(ProblemPage(title=page['title']))
    return result

def check_wp_no_links_in_links(viet_pages_content,r):
    result = []
    # TODO make global non-iterable
    exclude_templates_raw = get_wp_content_cached(['Участник:KlientosBot/project-tender/Шаблоны-ссылки'],r)
    exclude_templates = re.findall(r"\[\[Шаблон\:([^\|\]\:]*)[\|\]]", exclude_templates_raw[0]['content'])
    for page in viet_pages_content:
        # nothing to do if there is no "Ссылки" section
        if not re.search(r"==[ ]*Ссылки[ ]*==", page['content']):
            continue
        # page has links
        if re.search(r"http[s]{0,1}://", page['content']):
            continue
        has_links = False
        for t in exclude_templates:
            t_pattern = re.compile(r"{{{{[ \n]*{0}[ \n]*[\|}}]*".format(t), re.IGNORECASE)
            if re.search(t_pattern, page['content']):
                has_links = True
                # print(page['title'], "okay by template", t)
        if not has_links:
            result.append(ProblemPage(title=page['title']))
    return result

def check_wp_no_refs(viet_pages_content):
    print("viet_pages_content new-style engaged")
    result = []
    for page in viet_pages_content:
        if re.search(r"==[ ]*Примечания[ ]*==", page['content']) and \
          not re.search(r"<ref", page['content'], re.IGNORECASE) and \
          not re.search(r"{{source-ref", page['content'], re.IGNORECASE) and \
          not re.search(r"{{sfn", page['content'], re.IGNORECASE) and \
          not re.search(r"{{[ \n]*Население[ \n]*\|", page['content'], re.IGNORECASE):
            result.append(ProblemPage(title=page['title']))
    return result

def check_wp_no_sources(viet_pages_content):
    result = []
    for page in viet_pages_content:
        if not re.search(r"<ref[ >]", page['content']) and \
          not re.search(r"{{sfn\|", page['content']) and \
          not re.search(r"==[ ]*Ссылки[ ]*==", page['content']) and \
          not re.search(r"==[ ]*Литература[ ]*==", page['content']) and \
          not re.search(r"==[ ]*Источники[ ]*==", page['content']) and \
          not re.search(r"{{IMDb name\|", page['content']):
            result.append(ProblemPage(title=page['title']))
    return result

def check_wp_poor_dates(viet_pages_content):
    result = []
    for page in viet_pages_content:
        bad_dates = []
        mc = re.findall(r"{{[cC]ite web[^{}]+(?:{{[^}]+}})*[^{}]+}}", page['content'])
        for m in mc:
            # TODO write common template parser
            cite_dates = re.findall("\|[ ]*archive[-]?date[ ]*=[ ]*([^\|\n}]*)", m)
            cite_dates += re.findall("\|[ ]*date[ ]*=[ ]*([^\|\n}]*)", m)
            cite_dates += re.findall("\|[ ]*datepublished[ ]*=[ ]*([^\|\n}]*)", m)
            # TODO to activate in feature release
            cite_dates += re.findall("\|[ ]*access[-]?date[ ]*=[ ]*([^\|\n}]*)", m)
            for cite_date in cite_dates:
                if not get_date_format(cite_date.strip()):
                    bad_dates.append(cite_date.strip())
        if bad_dates:
            result.append(ProblemPage(title=page['title'], note=f"({'; '.join(bad_dates)})"))
    return result

def check_wp_ref_templates(viet_pages_content):
    result = []
    for page in viet_pages_content:
        mc = re.findall(r"{{ref-[a-zA-Z]{2}[\|} ]", page['content'])
        if mc:
            result.append(ProblemPage(title=page['title'],counter=len(mc)))
    return result

def check_wp_semicolon_sections(viet_pages_content):
    result = []
    for page in viet_pages_content:
        has_semi = False
        sections = get_wp_page_sections(page['content'])
        for section in sections:
            if re.search(r"\n;", section['content']) and \
              not re.search(r"Литература|Примечания|Источники", section['name']):
                has_semi = True
        if has_semi:
            result.append(ProblemPage(title=page['title']))
    return result

# TODO also need check colons etc.
def check_wp_snprep(viet_pages_content):
    result = []
    for page in viet_pages_content:
        mc = re.findall(r".{6}[\.\,][ ]*(?:<ref[ >]|{{sfn\|)", page['content'])
        samples = []
        for m in mc:
            # FIXME has duplicates
            if re.search(r"[  ]г.(<|{)", m) or \
              re.search(r"[  ]с.(<|{)", m) or \
              re.search(r"[  ](гг|лл|др|пр|вв|руб|экз|чел|л\. с|н\. э|т\.[  ]д|т\.[  ]п)\.(<|{)", m) or \
              re.search(r"[  ](тыс|млн|долл|проч)\.(<|{)", m) or \
              re.search(r"[  ]([а-яА-Я]{1}\.[  ]{0,1}[а-яА-Я]{1})\.(<|{)", m) or \
              re.search(r"[  ](ж\.д|Inc|M\.E\.P)\.(<|{)", m):
                pass
            else:
                samples.append(m)
        if len(samples):
            result.append(ProblemPage(title=page['title'],counter=len(samples)))
    return result

def check_wp_source_request(viet_pages_content):
    result = []
    # 2nd run - minor performance issue
    no_sources_pages = check_wp_no_sources(viet_pages_content)
    excludings = [p.title for p in no_sources_pages]
    for page in viet_pages_content:
        # TODO rq|source as well
        mc = re.findall(r"{{rq\|[^\}]{0,20}sources[\|}]", page['content'], re.IGNORECASE)
        mc += re.findall(r"{{Нет источников\|", page['content'], re.IGNORECASE)
        mc += re.findall(r"{{Нет ссылок\|", page['content'], re.IGNORECASE)
        if mc and not page['title'] in excludings:
            result.append(ProblemPage(title=page['title']))
    return result

def check_wp_template_regexp(viet_pages_content, template):
    result = []
    for page in viet_pages_content:
        my_regex = r"{{" + template + r"[ \n]*\||{{" + template + r"[ \n]*}}"
        mc = re.findall(my_regex, page['content'], re.IGNORECASE)
        if mc:
            result.append(ProblemPage(title=page['title'],counter=len(mc)))
    return result

def check_wp_too_few_wikilinks(viet_pages_content):
    result = []
    TOO_LOW = 0.9
    TOO_HIGH = 20
    for page in viet_pages_content:
        if len(page['content'].encode('utf-8')) > 20480:
            mc = re.findall(r"\[\[[^\]:]*\]\]", page['content'])
            linksPerKB = 1024 * len(mc) / len(page['content'].encode('utf-8'))
            # linksPerKB_str = "{linksPerKB:0.2f}"
            if linksPerKB > TOO_HIGH:
                result.append(ProblemPage(title=page['title'], note=f"{linksPerKB:0.2f}, " + \
                    f"({len(mc)}/{len(page['content'].encode('utf-8'))}) — а здесь наоборот, " + \
                    "слишком много"))
            if linksPerKB < TOO_LOW:
                result.append(ProblemPage(title=page['title'],
                    note=f"({linksPerKB:0.2f}, {len(mc)}/{len(page['content'].encode('utf-8'))})"))
    return result

###

def check_wp_wp_links(viet_pages_content):
    result = []
    for page in viet_pages_content:
        mc = re.findall(r"\[http[s]*://[a-z]+.wikipedia.org", page['content'])
        if mc:
            result.append(ProblemPage(title=page['title'],counter=len(mc)))
    return result

def check_wp_wkimedia_links(viet_pages_content):
    result = []
    for page in viet_pages_content:
        mc = re.findall(r"\[http[s]*://[a-z]+.wiktionary.org", page['content'])
        mc += re.findall(r"\[http[s]*://[a-z]+.wikiquote.org", page['content'])
        mc += re.findall(r"\[http[s]*://[a-z]+.wikibooks.org", page['content'])
        mc += re.findall(r"\[http[s]*://[a-z]+.wikisource.org", page['content'])
        mc += re.findall(r"\[http[s]*://[a-z]+.wikinews.org", page['content'])
        mc += re.findall(r"\[http[s]*://[a-z]+.wikiversity.org", page['content'])
        mc += re.findall(r"\[http[s]*://[a-z\.]*commons.wikimedia.org", page['content'])
        mc += re.findall(r"\[http[s]*://[a-z]+.wikivoyage.org", page['content'])
        mc += re.findall(r"\[http[s]*://[a-z]+.wikidata.org", page['content'])
        mc += re.findall(r"\[http[s]*://[a-z\.]*species.wikimedia.org", page['content'])
        mc += re.findall(r"\[http[s]*://[a-z\.]*meta.wikimedia.org", page['content'])
        mc += re.findall(r"\[http[s]*://[a-z]+.mediawiki.org", page['content'])
        if mc:
            result.append(ProblemPage(title=page['title'],samples=mc))
        # per Lvova (12)
        # wiktionary, wikiquote, wikibooks, wikisource, wikinews, wikiversity, commons.wikimedia.org,
        #         wikivoyage, wikidata, species.wikimedia.org, meta.wikimedia.org, mediawiki.org
    return result

def check_wp_images(pages_content, exclude=None):
    if exclude is None:
        exclude = []
    result = []
    for page in pages_content:
        mc = re.findall(r"{{rq\|[^\}]{0,20}img[\|}]", page['content'], re.IGNORECASE)
        mc += re.findall(r"{{нет иллюстрации\|", page['content'], re.IGNORECASE)
        if mc and not page['title'] in exclude:
            result.append(ProblemPage(title=page['title']))
    return result
    # result = []
    # for page in pages_content:
        # for cat in page["categories"]:
            # # if page["title"] == "ST25":
            # if re.search(r"Википедия:Статьи без изображений", cat):
                # #result += page['title']
                # result.append(ProblemPage(title=page['title']))
    # # result_sorted = sorted(set(items))
    # result_unique = {item.title: item for item in result}.values()
    # # потом сортируем по name
    # result_sorted = sorted(result_unique, key=lambda x: x.title)
    # return result_sorted

def check_links_to_disambigs_fast(pages_content,r,script_config):
    """
    Checks if internal links in given content are links to disambiguation
    """

    result = []
    i = 0
    for page in pages_content:
        i = i + 1
        print(f"Checking disambigs on {page['title']} ( {i} / {len(pages_content)} )")
        page_disambigs = []
        internal_links = get_wp_internal_links_flat_reduced([page])
        redirects = []
        
        # Phase 1 — check if direct links point to disambig, save redirects to resolve later
        for i_l in internal_links:
            if r.sismember(script_config["REDIS_DISAMB_SET"], normalize_link(i_l)):
                print(f"{i_l} - DIS IS A DISAMBIG! ( F A S T ! . . )")
                page_disambigs.append(f"[[{i_l}]]")
            if r.sismember(script_config["REDIS_REDIR_SET"], normalize_link(i_l)):
                redirects.append(i_l)

        # Phase 2 — check if redirects point to disambig
        if redirects:
            resolved_redirects = get_wp_content_cached(redirects,r,verbose=False)
            for r_r in resolved_redirects:
                if r.sismember(script_config["REDIS_DISAMB_SET"], normalize_link(r_r['redirects_to'])):
                    print(f"{r_r['title']} - DIS IS A REDIRECTR To DISAMBIG {r_r['redirects_to']}! (Fast, but slow resolved)")
                    page_disambigs.append(f"[[{r_r['title']}]]")
        # NOTE: doesn't detect double redirects to disambigs
                    
        # Adding disambig links (if any) to the problem list
        page_disambigs_sorted = sorted(set(page_disambigs))
        # print(page_disambigs)
        if len(page_disambigs) > 0:   
            result.append(ProblemPage(title=page['title'],samples=page_disambigs_sorted))
            print(f"{page['title']} added with disambigs {page_disambigs_sorted}")

    result = sorted(result, key=lambda x: x.title, reverse=False)
    return result
    
def check_patrolling(pages_content):
    not_patrolled, old_patrolled, result = [], [], []
    for page in pages_content:
        # print(f"Working on ")
        if page["flagged"] == "never":
            #print(f"{page["title"]} never")
            not_patrolled.append(page['title'])
        elif page["flagged"] == "current":
            #print(f"{page["title"]} current, no do")
            pass
        else:
            #print(f"{page["title"]} old, numbah ten")
            old_patrolled.append({
                "title": page['title'],
                "date": page["flagged_date"]
            })
    not_patrolled = sorted(not_patrolled)
    old_patrolled = sorted(old_patrolled, key=lambda d: d['date'])
    for n_p in not_patrolled:
        result.append(ProblemPage(title=n_p,note="вообще не патрулировалась"))
    for o_p in old_patrolled:
        result.append(ProblemPage(title=o_p['title'],note=f"не патрулировалась с {o_p['date'].strftime('%Y-%m-%d')}"))
    return result

def check_wp_overdated(pages_content,running_config):
    overdated_threshold = running_config["overdated_threshold"]
    RX_DATE = (
        r"^[0-9]* "
        r"(?:января|февраля|марта|апреля|мая|июня|"
        r"июля|августа|сентября|октября|ноября|декабря)$"
    )
    RX_YEAR = r"^[0-9]* год$"
    I_LIMIT = 20
    final_dates = []
    for page in pages_content:
        page_date_links = []
        if re.search(r"^Хронология ", page['title']):
            continue
        page_internal_links = get_wp_internal_links_flat([page])
        for link in page_internal_links:
            #print(link)
            if re.search(RX_DATE, link) or re.search(RX_YEAR, link):
                page_date_links.append(link)
        #print(f"Found date links on {page['title']}: {len(page_date_links)} ({page_date_links})")
        if len(page_date_links) > overdated_threshold:
            final_dates.append(ProblemPage(title=page['title'],counter=len(page_date_links)))
    # TODO consider removing local sort
    final_dates_final = sorted(final_dates, key=lambda x: x.counter, reverse=True)
    return final_dates_final[:I_LIMIT]

### Single-Page Checks ###
