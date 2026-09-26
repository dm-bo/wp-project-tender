from config import get_redis_client, get_tender_config

from analysis.functions_aux import extract_raw_check_template, get_target_pages
from wp_functions_aux import get_wp_content_cached, parse_check_template,build_running_config

#def clear_project_pages_cache():
#    pass

def main():

    # Sorry, run option is here
    working_page = 'Проект:Вьетнам/Недостатки статей'

    # Script config
    script_config = get_tender_config()

    # Redis
    red_con = get_redis_client()

    raw_check_template = extract_raw_check_template(
        get_wp_content_cached([working_page],red_con)[0]['content'])
    # if not raw_check_template:
        # print("No bot template found! Exiting.")
        # exit(46)
    check_template = parse_check_template(raw_check_template)
    running_config = build_running_config(working_page, check_template, script_config)
    print("Running-config built as", running_config)

    viet_pages = get_target_pages(running_config,red_con)

    for page in viet_pages:
        print(page, red_con.unlink(f"page:content:{page}"))

if __name__ == "__main__":
    main()
