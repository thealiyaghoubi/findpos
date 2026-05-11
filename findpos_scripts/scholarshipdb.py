import requests
from bs4 import BeautifulSoup
import urllib3
from functions import connect_to_db

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)


def get_text(element, tags):
    if element is None:
        return ""
    text = element.get_text(separator="\n")
    text = text.strip()
    if element.name in tags:
        text = " ".join(line.strip() for line in text.splitlines())
    else:
        text = "\n".join(line for line in text.splitlines() if line.strip())
    return text


def ret_doc(url, tags):
    response = requests.get(url, verify=False)
    response.encoding = 'utf-8'
    soup = BeautifulSoup(response.content, 'html.parser')
    div = soup.find('div', class_='position-details')
    ref = soup.find('a', class_="btn btn-primary")
    text = get_text(div, tags)
    ref_link = ref['href']
    return text, ref_link


tags = [
    "a", "abbr", "acronym", "b", "bdo", "big", "br", "button", "cite", "code", "dfn", "em", "i", "img", "input",
    "kbd", "label", "map", "object", "output", "q", "samp", "script", "select", "small", "span", "strong", "sub",
    "sup", "textarea", "time", "tt", "var"
]

conn = connect_to_db('raw_data')
cursor = conn.cursor()

select_query = '''SELECT `page_link` FROM scholarshipdb;'''
cursor.execute(select_query)
rows = cursor.fetchall()
pages = set()
for row in rows:
    pages.add(row[0])

file = open("scholarshipdb.txt", 'a', encoding='utf-8')
start_page = 1
for i in range(100):
    print("<<<--- page: " + str(i + start_page) + " --->>>")
    url = f"https://scholarshipdb.net/scholarships/Category-Scholarship?listed=Last-24-hours&page={i + start_page}"
    response = requests.get(url, verify=False)
    soup = BeautifulSoup(response.content, 'html.parser')
    div = soup.find('div', class_='col-xs-12 col-sm-9')
    try:
        h4_tags = div.find_all('h4')
    except AttributeError:
        print('allchecked')
        break
    for h4 in h4_tags:
        a_tags = h4.find_all('a')
        for a in a_tags:
            try:
                if a['href'].startswith("https://scholarshipdb.net"):
                    link = a['href']
                else:
                    link = "https://scholarshipdb.net" + a['href']
                if link not in pages:
                    post = ret_doc(link, tags)
                    text = post[0]
                    ref = post[1]
                    insert_query = "INSERT INTO scholarshipdb(data, page_link, reference_link) VALUES (%s, %s, %s)"
                    cursor.execute(insert_query, (text, link, ref))
                    conn.commit()
                    print('successful!')
                else:
                    print("post is already exist!")
            except Exception as e:
                print('error passed:', str(e))
