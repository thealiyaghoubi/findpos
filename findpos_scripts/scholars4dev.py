import requests
import re
from datetime import datetime
from bs4 import BeautifulSoup
from functions import compare_time, connect_to_db
import pickle


def ref_link(text_):
    urls = re.findall(r'https?://\S+', text_)
    if urls:
        last_url = urls[-1]
        return last_url
    return None


def scrap(url):
    source = requests.get(url)
    soup = BeautifulSoup(source.text, 'html.parser')
    div = soup.find('div', class_='post clearfix')
    text = ""
    if div is not None:
        p_tags = div.find_all('p')

        for i in range(len(p_tags) - 1):
            current_p = p_tags[i]
            next_p = p_tags[i + 1]

            mylist = ["Deadline:",
                      "Brief description:",
                      "Host Institution(s):",
                      "Scholarship value/inclusions/duration:",
                      "Website:",
                      ]
            if current_p.get_text().strip() in mylist:
                text += current_p.get_text().strip() + "\n" + next_p.get_text().strip() + "\n\n"
    else:
        text = "Error!"

    return text


def get_time(input_string):
    date_pattern = r'\b(\d{1,2} \w{3} \d{4})\b'
    match = re.search(date_pattern, input_string)

    if match:
        date_string = match.group(1)
        date_obj = datetime.strptime(date_string, '%d %b %Y').date()
        return str(date_obj)
    return None


conn = connect_to_db('raw_data')
cursor = conn.cursor()

select_query = '''SELECT `page_link` FROM scholars4dev;'''
cursor.execute(select_query)
rows = cursor.fetchall()
pages = set()
for row in rows:
    pages.add(row[0])

with open('scholars4dev_last_date.pkl', 'rb') as f:
    last = pickle.load(f)
max = last
for i in range(100):
    flag = 1
    print(f'page: {i + 1}')
    url = f'https://www.scholars4dev.com/page/{i + 1}/'
    source = requests.get(url)
    soup = BeautifulSoup(source.text, 'html.parser')
    main_div = soup.find('div', id='content')
    if main_div is not None:
        post_divs = main_div.find_all('div', class_='post clearfix')
        for post_div in post_divs:
            try:
                time = post_div.find('div', class_='left')
                new = (get_time(time.text))
                if compare_time(new, last):
                    if compare_time(new, max):
                        max = new
                    h2_tag = post_div.find('h2')

                    if h2_tag is not None:
                        link = h2_tag.find('a')
                        if link is not None:
                            url = link['href']
                            text = scrap(url)
                            text = re.sub(r'\n\n+', '\n', text)
                            ref = (ref_link(text))
                            if url not in pages:
                                insert_query = "INSERT INTO scholarshipdb(data, page_link, reference_link) VALUES (%s, %s, %s)"
                                cursor.execute(insert_query, (text, url, ref))
                                conn.commit()
                                print('successful!\n')
                            else:
                                print('post already exist!')
                else:
                    print("all checked!")
                    flag = 0
                    break
            except Exception as e:
                print("Error passed:", str(e))
    if not flag:
        break
    else:
        print("The main div with class 'content' was not found.")

with open('scholars4dev_last_date.pkl', 'wb') as f:
    pickle.dump(max, f)
